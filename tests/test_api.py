import datetime

import httpx
import pytest
from fastapi.testclient import TestClient

from app.database.models import Competition, Match, Player, PlayerMatchStats, Season, Team
from app.main import app

UTC = datetime.timezone.utc


class _FakeLLMClient:
    async def generate(self, prompt: str, *, system: str | None = None) -> str:
        return "Fake grounded answer based on the provided statistics."

    async def chat(self, messages, *, tools=None, response_format=None):
        raise NotImplementedError


class _UnreachableLLMClient:
    async def generate(self, prompt: str, *, system: str | None = None) -> str:
        raise httpx.ConnectError("connection refused")

    async def chat(self, messages, *, tools=None, response_format=None):
        raise NotImplementedError


@pytest.fixture
def client():
    return TestClient(app)


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_chat_unknown_player(client, db_session, monkeypatch):
    monkeypatch.setattr("app.agents.graph.get_llm_client", lambda: _FakeLLMClient())

    response = client.post("/chat", json={"message": "How did Nobody Real perform?"})

    assert response.status_code == 200
    body = response.json()
    assert "couldn't find that player" in body["answer"]
    assert body["evidence"] == []


def test_chat_with_seeded_player(client, db_session, monkeypatch):
    monkeypatch.setattr("app.agents.graph.get_llm_client", lambda: _FakeLLMClient())

    team = Team(name="FC API Test", short_name="API")
    competition = Competition(name="API Cup")
    player = Player(full_name="Api Playerson", team=team)
    db_session.add_all([team, competition, player])
    db_session.flush()

    season = Season(competition_id=competition.id, label="2025/2026")
    db_session.add(season)
    db_session.flush()

    match = Match(
        competition_id=competition.id, season_id=season.id,
        home_team_id=team.id, away_team_id=team.id,
        kickoff_at=datetime.datetime(2025, 9, 1, tzinfo=UTC),
    )
    db_session.add(match)
    db_session.flush()

    db_session.add(
        PlayerMatchStats(match_id=match.id, player_id=player.id, team_id=team.id,
                          minutes_played=90, goals=2, expected_goals=1.1)
    )
    db_session.commit()

    response = client.post(
        "/chat", json={"message": "How did Api Playerson perform in his last match?"}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["answer"] == "Fake grounded answer based on the provided statistics."
    assert len(body["evidence"]) == 1
    assert body["evidence"][0]["source_type"] == "statistics"


def test_chat_falls_back_gracefully_when_llm_unreachable(client, db_session, monkeypatch):
    monkeypatch.setattr("app.agents.graph.get_llm_client", lambda: _UnreachableLLMClient())

    team = Team(name="FC Fallback", short_name="FBK")
    competition = Competition(name="Fallback Cup")
    player = Player(full_name="Fallback Player", team=team)
    db_session.add_all([team, competition, player])
    db_session.flush()

    season = Season(competition_id=competition.id, label="2025/2026")
    db_session.add(season)
    db_session.flush()

    match = Match(
        competition_id=competition.id, season_id=season.id,
        home_team_id=team.id, away_team_id=team.id,
        kickoff_at=datetime.datetime(2025, 9, 1, tzinfo=UTC),
    )
    db_session.add(match)
    db_session.flush()

    db_session.add(
        PlayerMatchStats(match_id=match.id, player_id=player.id, team_id=team.id,
                          minutes_played=90, goals=1, expected_goals=0.4)
    )
    db_session.commit()

    response = client.post(
        "/chat", json={"message": "How did Fallback Player perform in his last match?"}
    )

    assert response.status_code == 200
    body = response.json()
    assert "isn't reachable" in body["answer"]
    assert "goals" in body["answer"]
