#!/usr/bin/env python3
"""Seed the database with a small, fully synthetic dataset.

IMPORTANT: every team/player/match/stat below is fictional. This exists so
the analytics layer, tools, and agent workflow have something concrete to
query during local development. It will be replaced by real data pulled
from a sports statistics API (see `app/data/`) once that integration is
built (scripts/ingest_history.py).

Usage (run as a module so `app` resolves correctly from the repo root):
    python -m scripts.seed_database [--reset]

    --reset  delete existing rows in the seeded tables before inserting.
             Without it, seeding is skipped if teams already exist.
"""

from __future__ import annotations

import argparse
import datetime
import sys

from app.database.connection import session_scope
from app.database.models import Competition, Match, Player, PlayerMatchStats, Season, Team

UTC = datetime.UTC


def _reset(db) -> None:
    db.query(PlayerMatchStats).delete()
    db.query(Match).delete()
    db.query(Season).delete()
    db.query(Competition).delete()
    db.query(Player).delete()
    db.query(Team).delete()


def seed(db, *, reset: bool = False) -> None:
    if reset:
        _reset(db)
    elif db.query(Team).first() is not None:
        print("Database already seeded (teams exist). Use --reset to reseed.")
        return

    solaris = Team(name="FC Solaris", short_name="SOL", country="Spain")
    nordheim = Team(name="Nordheim United", short_name="NOR", country="Germany")
    db.add_all([solaris, nordheim])
    db.flush()

    players = [
        Player(full_name="Mateo Rojas", position="Forward", nationality="Spain",
               date_of_birth=datetime.date(2006, 3, 12), team=solaris),
        Player(full_name="Diego Ferreira", position="Forward", nationality="Portugal",
               date_of_birth=datetime.date(1999, 7, 22), team=solaris),
        Player(full_name="Luca Bianchi", position="Midfielder", nationality="Italy",
               date_of_birth=datetime.date(2001, 11, 5), team=solaris),
        Player(full_name="Kenji Sato", position="Forward", nationality="Japan",
               date_of_birth=datetime.date(2000, 1, 30), team=nordheim),
        Player(full_name="Omar El-Sayed", position="Defender", nationality="Egypt",
               date_of_birth=datetime.date(1998, 9, 14), team=nordheim),
    ]
    db.add_all(players)
    db.flush()
    rojas, ferreira, bianchi, sato, el_sayed = players

    competition = Competition(name="UEFA Champions League")
    db.add(competition)
    db.flush()

    season = Season(
        competition_id=competition.id,
        label="2025/2026",
        start_date=datetime.date(2025, 9, 1),
        end_date=datetime.date(2026, 6, 1),
    )
    db.add(season)
    db.flush()

    matches = [
        Match(
            competition_id=competition.id, season_id=season.id,
            home_team_id=solaris.id, away_team_id=nordheim.id,
            matchday=1, kickoff_at=datetime.datetime(2025, 9, 17, 20, 0, tzinfo=UTC),
            home_score=2, away_score=1,
        ),
        Match(
            competition_id=competition.id, season_id=season.id,
            home_team_id=nordheim.id, away_team_id=solaris.id,
            matchday=2, kickoff_at=datetime.datetime(2025, 10, 1, 20, 0, tzinfo=UTC),
            home_score=0, away_score=0,
        ),
        Match(
            competition_id=competition.id, season_id=season.id,
            home_team_id=solaris.id, away_team_id=nordheim.id,
            matchday=3, kickoff_at=datetime.datetime(2025, 10, 22, 20, 0, tzinfo=UTC),
            home_score=1, away_score=1,
        ),
        Match(
            competition_id=competition.id, season_id=season.id,
            home_team_id=nordheim.id, away_team_id=solaris.id,
            matchday=4, kickoff_at=datetime.datetime(2025, 11, 5, 20, 0, tzinfo=UTC),
            home_score=1, away_score=3,
        ),
    ]
    db.add_all(matches)
    db.flush()
    md1, md2, md3, md4 = matches

    # (match, player, team, minutes, goals, assists, shots, sot, xg, passes, pass_acc, tackles, rating)
    stat_rows = [
        (md1, rojas, solaris, 90, 1, 0, 3, 2, 0.6, 28, 84.5, 0, 7.4),
        (md1, ferreira, solaris, 90, 1, 1, 4, 3, 0.9, 22, 78.0, 1, 7.8),
        (md1, bianchi, solaris, 90, 0, 1, 1, 0, 0.1, 61, 91.2, 3, 7.1),
        (md1, sato, nordheim, 90, 1, 0, 2, 1, 0.4, 35, 82.0, 1, 6.9),
        (md1, el_sayed, nordheim, 90, 0, 0, 0, 0, 0.0, 44, 88.6, 5, 6.6),
        (md2, rojas, solaris, 90, 0, 0, 1, 0, 0.2, 19, 75.0, 0, 6.0),
        (md2, ferreira, solaris, 78, 0, 0, 2, 1, 0.3, 15, 70.5, 0, 6.2),
        (md2, bianchi, solaris, 90, 0, 0, 0, 0, 0.0, 55, 89.0, 2, 6.5),
        (md2, sato, nordheim, 90, 0, 0, 1, 1, 0.3, 30, 80.0, 2, 6.4),
        (md2, el_sayed, nordheim, 90, 0, 0, 0, 0, 0.0, 40, 90.1, 4, 6.8),
        (md3, rojas, solaris, 90, 0, 1, 2, 1, 0.3, 24, 80.0, 0, 6.6),
        (md3, ferreira, solaris, 90, 1, 0, 3, 2, 0.7, 18, 74.0, 0, 7.2),
        (md3, bianchi, solaris, 85, 0, 0, 1, 0, 0.1, 58, 90.0, 4, 6.9),
        (md3, sato, nordheim, 90, 1, 0, 3, 2, 0.6, 27, 79.5, 1, 7.3),
        (md3, el_sayed, nordheim, 90, 0, 1, 0, 0, 0.0, 46, 91.0, 6, 7.0),
        (md4, rojas, solaris, 90, 2, 1, 5, 4, 1.3, 26, 85.0, 0, 8.9),
        (md4, ferreira, solaris, 90, 1, 0, 4, 2, 0.8, 20, 76.0, 1, 7.6),
        (md4, bianchi, solaris, 90, 0, 2, 2, 1, 0.2, 64, 92.5, 2, 7.7),
        (md4, sato, nordheim, 90, 1, 0, 2, 1, 0.5, 25, 77.0, 1, 6.7),
        (md4, el_sayed, nordheim, 90, 0, 0, 0, 0, 0.0, 38, 87.0, 5, 6.3),
    ]

    for match, player, team, minutes, goals, assists, shots, sot, xg, passes, pass_acc, tackles, rating in stat_rows:
        db.add(
            PlayerMatchStats(
                match_id=match.id,
                player_id=player.id,
                team_id=team.id,
                minutes_played=minutes,
                goals=goals,
                assists=assists,
                shots=shots,
                shots_on_target=sot,
                expected_goals=xg,
                passes_completed=passes,
                pass_accuracy=pass_acc,
                tackles=tackles,
                rating=rating,
            )
        )

    print(
        f"Seeded {len(players)} players, {len(matches)} matches, "
        f"{len(stat_rows)} player-match-stat rows across 1 competition/season."
    )
    print("Try: \"How did Mateo Rojas perform in his last match compared to his average?\"")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reset", action="store_true", help="Delete existing seeded rows first.")
    args = parser.parse_args()

    with session_scope() as db:
        seed(db, reset=args.reset)
    return 0


if __name__ == "__main__":
    sys.exit(main())
