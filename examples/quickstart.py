"""Yesterday's boxing results and the next cards. Works on the free key.

Run: BOXING_API_KEY=... python examples/quickstart.py
"""

from boxingapi import Client


def name(fighter: dict) -> str:
    return fighter["name_latin"] or fighter["name"]


with Client() as boxing:
    print("Yesterday")
    for bout in boxing.results.yesterday().items():
        if bout["winner"]:
            loser = bout["b"] if bout["winner"]["id"] == bout["a"]["id"] else bout["a"]
            how = f"{bout['method'] or ''} {bout['round'] or ''}".strip()
            print(f"  {name(bout['winner'])} beat {name(loser)}, {how or 'method not known'}")
        else:
            print(f"  {name(bout['a'])} and {name(bout['b'])}: {(bout['outcome'] or 'result not known').replace('_', ' ')}")
    print("\nComing up")
    for card in boxing.cards.list().items(max=10):
        print(f"  {card['date']}  {card['name']}, {card['venue'] or ''} {card['city'] or ''}")
