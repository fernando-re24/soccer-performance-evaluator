"""Analytics agent node.

Pulls the identified player's most recent match and compares it to their
season average, using the deterministic functions in
`app.analytics.performance` — this node never asks the LLM to compute a
statistic, only to (eventually, in `app.agents.graph`) narrate one.
"""

from __future__ import annotations

from app.agents.state import AgentState
from app.analytics import performance
from app.database import repositories
from app.database.connection import session_scope
from app.schemas.match import MatchSchema
from app.schemas.statistics import MetricComparison, PerformanceComparison, PlayerMatchStatsSchema


def analytics_node(state: AgentState) -> AgentState:
    player = state.get("player")
    if player is None:
        return state

    with session_scope() as db:
        last_match = performance.get_last_match(db, player.id)
        if last_match is None:
            return state
        state["match"] = MatchSchema.model_validate(last_match)

        stats = repositories.get_player_match_stats(db, player.id, last_match.id)
        if stats is not None:
            state["statistics"] = PlayerMatchStatsSchema.model_validate(stats)

        try:
            raw_comparison = performance.compare_to_average(db, player.id, last_match.id)
        except ValueError:
            return state

        state["analytics"] = PerformanceComparison(
            player_id=player.id,
            match_id=last_match.id,
            metrics={label: MetricComparison(**values) for label, values in raw_comparison.items()},
        )

    return state
