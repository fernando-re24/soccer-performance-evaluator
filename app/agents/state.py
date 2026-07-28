"""Shared state passed between LangGraph nodes.

Every node reads/writes a subset of these fields. Structured data
(`player`, `match`, `statistics`, `analytics`) and unstructured research
(`articles`, `evidence`) are kept as separate fields deliberately — the
verification agent (future work) needs to be able to tell which claims are
backed by hard numbers vs. web sources.
"""

from __future__ import annotations

from typing import TypedDict

from app.schemas.evidence import Evidence
from app.schemas.match import MatchSchema
from app.schemas.player import PlayerSchema
from app.schemas.statistics import PerformanceComparison, PlayerMatchStatsSchema


class AgentState(TypedDict, total=False):
    user_query: str
    player: PlayerSchema | None
    match: MatchSchema | None
    statistics: PlayerMatchStatsSchema | None
    analytics: PerformanceComparison | None
    articles: list[dict]
    evidence: list[Evidence]
    answer: str
