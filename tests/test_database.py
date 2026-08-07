import datetime

import pytest
from sqlalchemy.exc import IntegrityError

from app.database.models import Match, Player, PlayerMatchStats, Team

UTC = datetime.timezone.utc


def _make_team(db, name="FC Test") -> Team:
    team = Team(name=name, short_name=name[:3].upper(), country="Testland")
    db.add(team)
    db.flush()
    return team


def test_player_team_relationship(db_session):
    team = _make_team(db_session)
    player = Player(full_name="Test Player", position="Forward", team=team)
    db_session.add(player)
    db_session.commit()

    db_session.refresh(team)
    assert player in team.players
    assert player.team_id == team.id


def test_player_match_stats_unique_constraint(db_session):
    from app.database.models import Competition, Season

    team_a = _make_team(db_session, "Team A")
    team_b = _make_team(db_session, "Team B")
    player = Player(full_name="Duplicate Test", team=team_a)
    competition = Competition(name="Test Cup")
    db_session.add_all([player, competition])
    db_session.flush()

    season = Season(competition_id=competition.id, label="2025/2026")
    db_session.add(season)
    db_session.flush()

    match = Match(
        competition_id=competition.id,
        season_id=season.id,
        home_team_id=team_a.id,
        away_team_id=team_b.id,
        kickoff_at=datetime.datetime(2025, 9, 1, tzinfo=UTC),
    )
    db_session.add(match)
    db_session.flush()

    db_session.add(
        PlayerMatchStats(match_id=match.id, player_id=player.id, team_id=team_a.id, minutes_played=90)
    )
    db_session.commit()

    db_session.add(
        PlayerMatchStats(match_id=match.id, player_id=player.id, team_id=team_a.id, minutes_played=90)
    )
    with pytest.raises(IntegrityError):
        db_session.commit()
