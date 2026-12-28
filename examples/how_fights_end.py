"""Knockouts, stoppages and decisions, year by year. Needs the Archive plan.

Run: BOXING_API_KEY=... python examples/how_fights_end.py 2010
"""

import sys

from boxingapi import APIError, Client

since = int(sys.argv[1]) if len(sys.argv) > 1 else 2010
with Client() as boxing:
    try:
        years = boxing.stats.methods(from_year=since)
        rounds = boxing.stats.rounds(from_year=since)
    except APIError as e:
        sys.exit(str(e))
    print("Year   Bouts  Stopped  Split decisions")
    for y in years:
        print(f"{y['year']} {y['bouts']:>7} {y['stoppage_share'] or 0:>8.1%} {y['sd']:>16}")
    print("\nThe round a stoppage comes in")
    for r in rounds:
        print(f"  {r['round']:>2}  {'#' * round((r['share'] or 0) * 100)} {r['share'] or 0:.1%}")
