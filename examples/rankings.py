"""The champion and contenders of a division, body by body. Works on the free key.

Run: BOXING_API_KEY=... python examples/rankings.py heavyweight
"""

import sys

from boxingapi import Client

division = sys.argv[1] if len(sys.argv) > 1 else "heavyweight"
with Client() as boxing:
    for body in ("wbc", "wba", "ibf", "wbo"):
        for table in boxing.rankings.list(body, division, women=False):
            champion = table["champion"]["name"] if table["champion"] else "vacant"
            print(f"\n{body.upper()} {table['division']}, {table['month']}\n  C  {champion}")
            for row in table["entries"][:10]:
                print(f" {row['rank']:>2}  {row['name']}")
