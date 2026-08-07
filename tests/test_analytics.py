import datetime

import pytest

from app.analytics import performance
from app.database.models import Competition, Match, Player, PlayerMatchStats, Season, Team

UTC = datetime.timezone.utc


@pytest.fixture
def player_with_history(db_session):
    team = Team(name="FC Analytics", short_name="ANA")
    opponent = Team(name="Rival FC", short_name="RIV")
    competition = Competition(name="Test Champions League")
    player = Player(full_name="Analytics Player", team=team)
    db_session.add_all([team, opponent, competition, player])
    db_session.flush()

    season = Season(competition_id=competition.id, label="2025/2026")
    db_session.add(season)
    db_session.flush()

    matches = [
        Match(
            competition_id=competition.id, season_id=season.id,
            home_team_id=team.id, away_team_id=opponent.id,
            kickoff_at=datetime.datetime(2025, 9, day, tzinfo=UTC),
        )
        for day in (1, 8, 15)
    ]
    db_session.add_all(matches)
    db_session.flush()

    # goals: 0, 1, 2 (avg 1.0) | xg: 0.2, 0.6, 1.3 (avg 0.7)
    for match, goals, xg in zip(matches, (0, 1, 2), (0.2, 0.6, 1.3)):
        db_session.add(
            PlayerMatchStats(
                match_id=match.id, player_id=player.id, team_id=team.id,
                minutes_played=90, goals=goals, expected_goals=xg,
            )
        )
    db_session.commit()

    return player, matches


def test_get_last_match_returns_most_recent(db_session, player_with_history):
    player, matches = player_with_history
    last_match = performance.get_last_match(db_session, player.id)
    assert last_match is not None
    assert last_match.id == matches[-1].id


def test_get_player_average(db_session, player_with_history):
    player, _ = player_with_history
    averages = performance.get_player_average(db_session, player.id)
    assert averages["goals"] == pytest.approx(1.0)
    assert averages["xg"] == pytest.approx(0.7, abs=0.01)


def test_get_player_average_raises_without_history(db_session):
    team = Team(name="Empty FC")
    player = Player(full_name="No History Player", team=team)
    db_session.add_all([team, player])
    db_session.commit()

    with pytest.raises(ValueError):
        performance.get_player_average(db_session, player.id)


def test_compare_to_average(db_session, player_with_history):
    player, matches = player_with_history
    last_match = matches[-1]

    comparison = performance.compare_to_average(db_session, player.id, last_match.id)

    assert comparison["goals"]["match"] == 2
    assert comparison["goals"]["average"] == pytest.approx(1.0)
    assert comparison["goals"]["delta"] == pytest.approx(1.0)
    assert comparison["xg"]["match"] == pytest.approx(1.3)
