"""Research agent node (not yet wired into the graph).

Architecturally this is where web search + article retrieval will plug in
(`app.research.search`, `app.research.scraper`, `app.research.embeddings`),
feeding `state["articles"]` and, later, `state["evidence"]`. It exists now,
ahead of `app.agents.graph` calling it, so the eventual multi-agent graph
(orchestrator -> [analytics, research] -> verification -> response) is a
matter of adding edges, not restructuring the codebase.
"""

from __future__ import annotations

from app.agents.state import AgentState
from app.research.search import search_articles


def research_node(state: AgentState) -> AgentState:
    query = state["user_query"]
    results = search_articles(query)
    state["articles"] = [r.model_dump() for r in results]
    return state
