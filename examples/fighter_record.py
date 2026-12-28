"""A fighter's record and last ten bouts. Needs the Live plan.

Run: BOXING_API_KEY=... python examples/fighter_record.py "naoya inoue"
"""

import sys

from boxingapi import APIError, Client

wanted = sys.argv[1] if len(sys.argv) > 1 else "naoya inoue"
with Client() as boxing:
    try:
        found = boxing.fighters.list(wanted)
        if not len(found):
            sys.exit(f"No fighter found for {wanted}")
        fighter = boxing.fighters.get(found[0]["id"])
        bouts = list(boxing.fighters.bouts(fighter["id"], "professional").items(max=10))
    except APIError as e:
        sys.exit(str(e))
    r = fighter["record"]
    print(f"{fighter['name']}: {r['wins']} wins, {r['losses']} losses, {r['draws']} draws, {r['wins_inside_distance']} inside the distance\n")
    for bout in bouts:
        other = bout["b"] if bout["a"]["id"] == fighter["id"] else bout["a"]
        result = "drew with" if not bout["winner"] else "beat" if bout["winner"]["id"] == fighter["id"] else "lost to"
        if not bout["winner"] and bout["outcome"] != "draw":
            result = f"{(bout['outcome'] or 'not known').replace('_', ' ')} v"
        print(f"  {bout['date']}  {result} {other['name']}, {bout['method'] or ''} {bout['round'] or ''}")
