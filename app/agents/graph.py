"""Minimal LangGraph workflow.

    START -> orchestrator -> analytics -> response -> END

This establishes the graph architecture the eventual multi-agent system
(orchestrator -> [analytics, research] -> verification -> response) will
grow into (see README "Future Architecture"). The `response` node is the
only place the LLM is called — it narrates numbers the analytics node
already computed, it never invents them.
"""

from __future__ import annotations

import httpx
from langgraph.graph import END, START, StateGraph

from app.agents.analytics import analytics_node
from app.agents.orchestrator import orchestrator_node
from app.agents.state import AgentState
from app.llm import get_llm_client
from app.schemas.evidence import Evidence

_SYSTEM_PROMPT = (
    "You are a soccer performance analyst. Explain the player's statistics "
    "clearly and concisely in 2-4 sentences. Only use the numbers provided "
    "to you - never invent or estimate a statistic."
)


async def response_node(state: AgentState) -> AgentState:
    player = state.get("player")
    analytics = state.get("analytics")

    if player is None:
        state["answer"] = (
            "I couldn't find that player in the database yet. This starter "
            "project only knows about the small synthetic dataset seeded via "
            "scripts/seed_database.py - try one of those player names."
        )
        state["evidence"] = []
        return state

    if analytics is None or state.get("match") is None:
        state["answer"] = (
            f"I found {player.full_name}, but there isn't enough recorded "
            "match history yet to compare a match to their average."
        )
        state["evidence"] = []
        return state

    match = state["match"]
    metrics_lines = "\n".join(
        f"- {label}: {m.match} in this match vs. {m.average} average (delta {m.delta:+.2f})"
        for label, m in analytics.metrics.items()
    )
    prompt = (
        f"Player: {player.full_name}\n"
        f"Match date: {match.kickoff_at.date()}\n"
        f"Statistics vs. season average:\n{metrics_lines}\n\n"
        f"Question: {state['user_query']}\n\n"
        "Write a short, grounded answer using only the statistics above."
    )

    llm = get_llm_client()
    try:
        answer = await llm.generate(prompt, system=_SYSTEM_PROMPT)
    except httpx.HTTPError:
        state["answer"] = (
            "The local LLM isn't reachable. Make sure Ollama is running and "
            "that OLLAMA_MODEL has been pulled (see README) - the underlying "
            f"statistics were computed correctly:\n{metrics_lines}"
        )
        state["evidence"] = []
        return state

    state["answer"] = answer
    state["evidence"] = [
        Evidence(
            source_type="statistics",
            summary=f"{player.full_name} vs. season average, match on {match.kickoff_at.date()}",
            detail=analytics.model_dump(mode="json"),
        )
    ]
    return state


def build_graph():
    """Compile the LangGraph workflow. Cheap enough to call per-request."""
    graph = StateGraph(AgentState)
    graph.add_node("orchestrator", orchestrator_node)
    graph.add_node("analytics", analytics_node)
    graph.add_node("response", response_node)

    graph.add_edge(START, "orchestrator")
    graph.add_edge("orchestrator", "analytics")
    graph.add_edge("analytics", "response")
    graph.add_edge("response", END)

    return graph.compile()


async def run_agent_workflow(user_query: str) -> AgentState:
    """Entry point used by the API layer: run the full graph for one query."""
    compiled = build_graph()
    result = await compiled.ainvoke({"user_query": user_query})
    return result
