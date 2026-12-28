"""Today's results, printed as they land. Works on the free key, at one call every half hour.

Run: BOXING_API_KEY=... python examples/fight_night_async.py
"""

import asyncio

from boxingapi import AsyncClient


async def main() -> None:
    seen = set()
    async with AsyncClient() as boxing:
        while True:
            page = await boxing.results.today()
            async for bout in page.items():
                if bout["id"] not in seen:
                    seen.add(bout["id"])
                    winner = bout["winner"]["name"] if bout["winner"] else bout["outcome"]
                    print(f"{bout['a']['name']} v {bout['b']['name']}: {winner} {bout['method'] or ''} {bout['round'] or ''}")
            await asyncio.sleep(1800)


try:
    asyncio.run(main())
except KeyboardInterrupt:
    pass
