import datetime

import pytest

from app.database.models import Competition, Match, Player, PlayerMatchStats, Season, Team
from app.tools import analytics as analytics_tools
from app.tools import database as db_tools

UTC = datetime.timezone.utc


@pytest.fixture
def seeded_player(db_session):
    team = Team(name="FC Tools", short_name="TLS")
    competition = Competition(name="Tools Cup")
    player = Player(full_name="Tool Tester", team=team)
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
                          minutes_played=90, goals=1, expected_goals=0.5)
    )
    db_session.commit()
    return player, match


def test_get_player_by_name(db_session, seeded_player):
    player, _ = seeded_player
    found = db_tools.get_player(db_session, "Tool Tester")
    assert found is not None
    assert found.id == player.id


def test_get_player_by_name_not_found(db_session):
    assert db_tools.get_player(db_session, "Nobody Here") is None


def test_get_last_match_tool(db_session, seeded_player):
    player, match = seeded_player
    result = db_tools.get_last_match(db_session, player.id)
    assert result is not None
    assert result.id == match.id


def test_get_match_stats_tool(db_session, seeded_player):
    player, match = seeded_player
    stats = db_tools.get_match_stats(db_session, player.id, match.id)
    assert stats is not None
    assert stats.goals == 1


def test_compare_player_performance_tool(db_session, seeded_player):
    player, match = seeded_player
    comparison = analytics_tools.compare_player_performance(db_session, player.id, match.id)
    assert comparison.player_id == player.id
    assert comparison.metrics["goals"].match == 1
    assert comparison.metrics["goals"].average == pytest.approx(1.0)
