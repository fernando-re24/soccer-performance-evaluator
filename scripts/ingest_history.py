#!/usr/bin/env python3
"""Backfill the previous three Champions League seasons of history.

Future scope: call `app.data.ingest.ingest_matchday` in a loop over
seasons/matchdays once a real sports statistics provider is wired up in
`app.data.api.SportsStatsClient`.

For now this is a documented placeholder - the starter project uses
`scripts/seed_database.py` for a small synthetic dataset instead.

Usage: python -m scripts.ingest_history
"""

from __future__ import annotations

import sys


def main() -> int:
    print(
        "ingest_history.py is a placeholder for the future real-data backfill.\n"
        "It depends on app.data.api.SportsStatsClient, which has no provider "
        "wired up yet. For local development, run scripts/seed_database.py "
        "instead to populate a small synthetic dataset."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
