# Boxing API: Python client

The official Python client for the [Boxing API](https://boxingapi.net): boxing results as they land, upcoming fights and fight cards, fighter records, world rankings back to 1960, title fights, judges' scorecards and referees, for more than 170,000 fighters, men and women.

[Website](https://boxingapi.net) · [Documentation](https://boxingapi.net/documentation) · [Get a free key](https://boxingapi.net/login) · [Plans](https://boxingapi.net/pricing) · [Support](https://boxingapi.net/support)

```python
from boxingapi import Client

boxing = Client("your key")

for bout in boxing.results.yesterday().items():
    winner = bout["winner"]["name"] if bout["winner"] else bout["outcome"]
    print(bout["a"]["name"], "v", bout["b"]["name"], "|", winner, bout["method"], bout["round"])
```

That runs on the free key.

## Contents

- [What the data covers](#what-the-data-covers)
- [Install](#install)
- [Quick start](#quick-start)
- [What the free key opens](#what-the-free-key-opens)
- [Recipes](#recipes): [fight cards](#upcoming-fight-cards) · [a fighter's record](#a-fighters-record) · [world rankings](#world-rankings) · [who held a title](#who-held-a-title) · [head to head](#head-to-head) · [title fights](#title-fights) · [judges' scorecards](#judges-scorecards) · [how fights end](#how-fights-end) · [unbeaten fighters](#unbeaten-fighters-and-winning-runs) · [the Olympics](#the-olympics) · [odds](#odds-and-upsets) · [keep a copy current](#keep-a-copy-current) · [pandas](#bouts-into-pandas)
- [Every endpoint](#every-endpoint)
- [Paging](#paging)
- [Async](#async)
- [Errors](#errors)
- [Limits and retries](#limits-and-retries)
- [Settings](#settings)
- [Questions](#questions)

## What the data covers

| | |
|---|---|
| **Bouts** | More than 365,000, professional and amateur, with method, round, venue and referee where known |
| **Fighters** | More than 172,000, with record, stance, height, reach, country and every spelling of the name held |
| **Title fights** | More than 29,000, from regional belts to world titles |
| **Fights to come** | Scheduled fights and whole cards, with both records |
| **Rankings** | WBC, WBA, IBF and WBO lists with champions, an independent board, and the API's own ratings, back to 1960 |
| **Judges and referees** | More than 50,000 scorecards from 3,500 judges, and 1,500 referees |
| **Olympics** | 27 Games, with medal tables and podiums |
| **Prices** | Opening and closing odds since 2016 |

## Install

```bash
pip install git+https://github.com/BoxingAPI/python-sdk
```

Python 3.9 or newer. The only dependency is [httpx](https://www.python-httpx.org).

## Quick start

1. Get a [free key](https://boxingapi.net/login). No card is needed.
2. Set it as `BOXING_API_KEY`, or pass it to `Client("your key")`.
3. Ask for something:

```python
from boxingapi import Client

with Client() as boxing:
    for fight in boxing.fights.upcoming(14).items():
        print(fight["date"], fight["a"]["name"], "v", fight["b"]["name"], "at", fight["venue"] or "a venue to be named")
```

An answer behaves like the data inside it, and also tells you about the call:

```python
bout = boxing.bouts.get("bt_tap9w66t")
bout["winner"]["name"]                      # "Yokasta Valle"
bout.data                                   # the plain dict
bout.meta                                   # paging, and notes on the answer
bout.rate_limit.quota_remaining             # calls left
```

There are more ready-to-run scripts in [`examples/`](examples).

## What the free key opens

The calls marked **Free** in [the table below](#every-endpoint), at 50 calls a day and 10 a minute: results from yesterday and today, fights to come, whole cards and the current rankings.

A call your plan does not reach raises `UpgradeRequiredError`, and `plan_needed` names the plan that opens it.

## Recipes

### Upcoming fight cards

```python
for card in boxing.cards.list(country="England").items():
    print(card["date"], card["name"], card["venue"], card["city"], card["bout_count"], "bouts")

for bout in boxing.cards.get("cd_d01nj35q")["bouts"]:
    print("main event" if bout["main_event"] else "", bout["a"]["name"], "v", bout["b"]["name"], bout["division"])
```

### A fighter's record

```python
fighter = boxing.fighters.list("naoya inoue")[0]
record = fighter["record"]
print(fighter["name"], record["wins"], record["losses"], record["draws"], fighter["stance"])

for bout in boxing.fighters.bouts(fighter["id"], "professional").items(max=10):
    print(bout["date"], bout["a"]["name"], "v", bout["b"]["name"], bout["method"], bout["round"])

print([(x["body"], x["division"]) for x in boxing.fighters.rankings(fighter["id"])])
boxing.fighters.next(fighter["id"])                             # what is booked
```

### World rankings

```python
for table in boxing.rankings.list("wbc", "heavyweight"):
    print(table["division"], table["month"], "champion:", table["champion"]["name"] if table["champion"] else "vacant")
    for row in table["entries"]:
        print(row["rank"], row["name"])

boxing.rankings.list("wba", "welterweight", month="2003-01")    # as it stood that month
```

### Who held a title

```python
for reign in boxing.rankings.reigns("wbc", "heavyweight", women=False, level="world", date_from="2018-01-01"):
    ended = "now" if reign["current"] else reign["end_date"] or "date not held"
    print(reign["champion"]["name"], reign["won_date"] or "date not held", "to", ended, reign["defences"], "defences")

for title in boxing.fighters.titles("fi_48gefx0g").items():     # one fighter's reigns, those held now first
    print(title["title"], title["division"], title["won_date"], title["how_ended"])

history = boxing.fighters.ranking_history("fi_48gefx0g", "wbc")
print([(x["division_code"], x["first_month"], x["best_rank"]) for x in history.meta["first_ranked"]])
```

A date can be empty, where the bout that won a title is not held or no end is known. An end date can be a month on its own.

### Head to head

```python
h = boxing.fighters.head_to_head("fi_dqsfb0c4", "fi_133vjf3f")
print(h["first"]["name"], h["first_wins"], h["second"]["name"], h["second_wins"], "in", h["meetings"])
for bout in h.items():
    print(bout["date"], bout["method"], bout["round"], bout["venue"])
```

### Title fights

```python
for bout in boxing.bouts.title_fights("wbc heavyweight").items(max=20):
    print(bout["date"], bout["a"]["name"], "v", bout["b"]["name"], bout["titles"])
```

### Judges' scorecards

```python
cards = boxing.bouts.cards("bt_71y55paj")
print(cards.meta["cards_state"], cards.meta["cards_held"], "cards,", cards.meta["cards_against_winner"], "against the winner")

for judge in boxing.judges.list(min_cards=300).items(max=10):
    print(judge["name"], judge["cards"], judge["against_winner_share"])
```

### How fights end

```python
for year in boxing.stats.methods(from_year=2015):
    print(year["year"], year["bouts"], year["ko"] + year["tko"], "stopped", year["stoppage_share"])

for r in boxing.stats.rounds(scheduled=12, from_year=2000):
    print("round", r["round"], r["share"])
```

### Unbeaten fighters and winning runs

```python
for fighter in boxing.stats.unbeaten(min_wins=25).items(max=10):
    print(fighter["name"], fighter["record"]["wins"])

for x in boxing.stats.streaks(min=20).items(max=10):
    print(x["fighter"]["name"], x["run"], "since", x["since"])
```

### The Olympics

```python
for games in boxing.events.olympics():
    print(games["year"], games["bouts"], "bouts from", games["nations"], "nations")

for row in boxing.events.medals(2024):
    print(row)
```

### Odds and upsets

```python
for upset in boxing.odds.upsets(2025, title=True).items(max=10):
    print(upset["date"], upset["winner"]["name"], "beat", upset["loser"]["name"], "with a chance of", upset["winner_chance"])

for band in boxing.odds.favourites():
    print(band["favourite_chance_from"], band["favourite_chance_to"], band["favourite_win_share"])
```

### Keep a copy current

```python
from datetime import datetime, timedelta, timezone

an_hour_ago = datetime.now(timezone.utc) - timedelta(hours=1)
for page in boxing.database.changes(an_hour_ago, per_page=100).pages():
    for change in page:
        print(change["changed_at"], change["type"], change["id"], change["action"])
since = page.meta["synced_to"]                                  # ask again from here
```

The time to ask from next is on the last page only, and `None` on the others. A busy day holds thousands of changes, a hundred a page, so ask often.

### Bouts into pandas

```python
import pandas as pd

df = pd.json_normalize(list(boxing.bouts.list(date_from="2026-11-01", date_to="2026-11-30", kind="professional").items()))
df["method"].value_counts()
```

## Every endpoint

The 62 endpoints here each link to their page in the documentation, with every parameter. The last column is the smallest plan that opens a call: each plan includes the ones before it, from Free to Live, Archive and Complete. The plan also sets how far back the dates reach.

### Results

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `results.yesterday()` | [`GET /v1/results/yesterday`](https://boxingapi.net/documentation/results-yesterday) | Every bout decided yesterday, in UTC, professional first | Free |
| `results.today()` | [`GET /v1/results/today`](https://boxingapi.net/documentation/results-today) | Every bout decided so far today, in UTC | Free |
| `results.completeness()` | [`GET /v1/results/completeness`](https://boxingapi.net/documentation/results-completeness) | Day by day, how many results are in and how soon they landed | Free |

### Bouts

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `bouts.list()` | [`GET /v1/bouts`](https://boxingapi.net/documentation/bouts) | Bouts, newest first, by day, dates, kind, fighter, method or promoter | Free |
| `bouts.get()` | [`GET /v1/bouts/{id}`](https://boxingapi.net/documentation/bout) | One bout in full: both records going in, method, round, venue, referee and cards | Free |
| `bouts.cards()` | [`GET /v1/bouts/{id}/cards`](https://boxingapi.net/documentation/bout-cards) | Each judge's card for a bout, with the judge named and the total in `meta` | Live |
| `bouts.title_fights()` | [`GET /v1/title-fights`](https://boxingapi.net/documentation/title-fights) | Professional bouts with a title at stake, newest first | Live |

### Fights to come

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `fights.upcoming()` | [`GET /v1/fights/upcoming`](https://boxingapi.net/documentation/fights-upcoming) | Scheduled fights, soonest first, with both records | Free |
| `fights.get()` | [`GET /v1/fights/{id}`](https://boxingapi.net/documentation/fight) | One fight before and after it is boxed: its status, and the id of its result | Free |

### Fight cards

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `cards.list()` | [`GET /v1/cards`](https://boxingapi.net/documentation/fights-guide) | Professional cards from today on, or between two days: hall, town, promoter and headliners | Free |
| `cards.get()` | [`GET /v1/cards/{id}`](https://boxingapi.net/documentation/fights-guide) | One card with every bout on it, the main event first | Free |

### Fighters

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `fighters.list()` | [`GET /v1/fighters`](https://boxingapi.net/documentation/fighters) | Fighters by name in any spelling, country, division, stance or year of birth | Live |
| `fighters.get()` | [`GET /v1/fighters/{id}`](https://boxingapi.net/documentation/fighter) | One fighter: profile, division, professional record, wins inside the distance, titles and rating | Live |
| `fighters.bouts()` | [`GET /v1/fighters/{id}/bouts`](https://boxingapi.net/documentation/fighter-bouts) | Every bout of a fighter, newest first | Live |
| `fighters.next()` | [`GET /v1/fighters/{id}/next`](https://boxingapi.net/documentation/fighter-next) | A fighter's fights to come, soonest first | Live |
| `fighters.rankings()` | [`GET /v1/fighters/{id}/rankings`](https://boxingapi.net/documentation/fighter-rankings) | Every current list a fighter is champion of or ranked in | Live |
| `fighters.ranking_history()` | [`GET /v1/fighters/{id}/rankings/history`](https://boxingapi.net/documentation/fighter-rankings) | Every monthly list a fighter was on, oldest first, with the rank and the change | Archive |
| `fighters.titles()` | [`GET /v1/fighters/{id}/titles`](https://boxingapi.net/documentation/fighter-titles) | Every title reign of a fighter: when it was won, the defences, and when and how it ended | Live |
| `fighters.ratings()` | [`GET /v1/fighters/{id}/ratings`](https://boxingapi.net/documentation/fighter-ratings) | A fighter's rating month by month since 1960, with the rank held | Archive |
| `fighters.head_to_head()` | [`GET /v1/fighters/{id}/vs/{other}`](https://boxingapi.net/documentation/head-to-head) | Every meeting of two fighters, with the wins of each | Archive |

### Rankings

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `rankings.list()` | [`GET /v1/rankings`](https://boxingapi.net/documentation/rankings) | The latest lists of the WBC, WBA, IBF, WBO and others, with champions | Free |
| `rankings.divisions()` | [`GET /v1/rankings/divisions`](https://boxingapi.net/documentation/rankings-divisions) | Every list held, with its latest month and how far back it goes | Free |
| `rankings.reigns()` | [`GET /v1/titles/reigns`](https://boxingapi.net/documentation/title-reigns) | A title's champions in order, with the dates and defences of each reign | Live |
| `rankings.movers()` | [`GET /v1/stats/movers`](https://boxingapi.net/documentation/stats-movers) | Who rose most in the API's own ratings this month, or fell most with `falling=True` | Live |

### Judges

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `judges.list()` | [`GET /v1/judges`](https://boxingapi.net/documentation/judges) | Judges by cards held, with how often a card went against the winner | Archive |
| `judges.get()` | [`GET /v1/judges/{id}`](https://boxingapi.net/documentation/judge) | One judge's record | Archive |
| `judges.cards()` | [`GET /v1/judges/{id}/cards`](https://boxingapi.net/documentation/judge-cards) | Every card a judge turned in, newest first | Archive |
| `judges.agreement()` | [`GET /v1/stats/judges/agreement`](https://boxingapi.net/documentation/stats-judges-agreement) | By year, how often three judges scored for the same side | Archive |
| `judges.margins()` | [`GET /v1/stats/judges/margins`](https://boxingapi.net/documentation/stats-judges-margins) | Cards by the points between the two sides | Archive |

### Referees

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `referees.list()` | [`GET /v1/referees`](https://boxingapi.net/documentation/referees) | Referees by professional bouts handled, with the share stopped | Archive |
| `referees.get()` | [`GET /v1/referees/{id}`](https://boxingapi.net/documentation/referee) | One referee's record | Archive |
| `referees.bouts()` | [`GET /v1/referees/{id}/bouts`](https://boxingapi.net/documentation/referee-bouts) | Every professional bout a referee handled, newest first | Archive |

### Statistics

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `stats.methods()` | [`GET /v1/stats/methods`](https://boxingapi.net/documentation/stats-methods) | By year, how fights end: knockouts, stoppages, decisions and draws | Archive |
| `stats.rounds()` | [`GET /v1/stats/rounds`](https://boxingapi.net/documentation/stats-rounds) | The round stoppages come in, with each round's share | Archive |
| `stats.kinds()` | [`GET /v1/stats/kinds`](https://boxingapi.net/documentation/stats-kinds) | Bouts by year and kind, with women's bouts apart | Archive |
| `stats.countries()` | [`GET /v1/stats/countries`](https://boxingapi.net/documentation/stats-countries) | Fighters and combined record by country | Archive |
| `stats.unbeaten()` | [`GET /v1/stats/unbeaten`](https://boxingapi.net/documentation/stats-unbeaten) | Professionals with no loss, the most wins first | Live |
| `stats.streaks()` | [`GET /v1/stats/streaks`](https://boxingapi.net/documentation/stats-streaks) | The longest current winning runs, or losing runs with `losing=True` | Live |
| `stats.finishers()` | [`GET /v1/stats/finishers`](https://boxingapi.net/documentation/stats-finishers) | Professionals by the share of wins that came inside the distance | Live |
| `stats.busiest()` | [`GET /v1/stats/busiest`](https://boxingapi.net/documentation/stats-busiest) | Who has boxed most in the last year, or the last `days` | Live |
| `stats.rematches()` | [`GET /v1/stats/rematches`](https://boxingapi.net/documentation/stats-rematches) | Pairs who met most often, with the wins of each | Archive |
| `stats.careers()` | [`GET /v1/stats/careers`](https://boxingapi.net/documentation/stats-careers) | The longest careers, from first bout to last | Archive |
| `stats.debuts()` | [`GET /v1/stats/debuts`](https://boxingapi.net/documentation/stats-debuts) | First professional bouts by year | Archive |
| `stats.titles()` | [`GET /v1/stats/titles`](https://boxingapi.net/documentation/stats-titles) | Title fights by year, and how they ended | Archive |
| `stats.champions()` | [`GET /v1/stats/champions`](https://boxingapi.net/documentation/stats-champions) | Fighters by title fights won | Archive |
| `stats.venues()` | [`GET /v1/stats/venues`](https://boxingapi.net/documentation/stats-venues) | The places that held the most bouts | Archive |
| `stats.women()` | [`GET /v1/stats/women`](https://boxingapi.net/documentation/stats-women) | Women's professional boxing by year | Archive |
| `stats.activity()` | [`GET /v1/stats/activity`](https://boxingapi.net/documentation/stats-activity) | By year, how often professionals box | Archive |
| `stats.ages()` | [`GET /v1/stats/ages`](https://boxingapi.net/documentation/stats-ages) | How often the younger fighter won, by age gap | Archive |
| `stats.heights()` | [`GET /v1/stats/heights`](https://boxingapi.net/documentation/stats-heights) | How often the taller fighter won, by height gap | Archive |

### Events and the Olympics

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `events.list()` | [`GET /v1/events`](https://boxingapi.net/documentation/events) | Named events, newest first | Live |
| `events.get()` | [`GET /v1/events/{id}`](https://boxingapi.net/documentation/event) | One event: its kind, year, venue and dates | Live |
| `events.bouts()` | [`GET /v1/events/{id}/bouts`](https://boxingapi.net/documentation/event-bouts) | Every bout of an event, in order | Live |
| `events.olympics()` | [`GET /v1/olympics`](https://boxingapi.net/documentation/olympics) | Every Olympic Games with boxing, newest first | Live |
| `events.medals()` | [`GET /v1/olympics/{year}/medals`](https://boxingapi.net/documentation/olympic-medals) | The boxing medal table of one Games | Archive |
| `events.podiums()` | [`GET /v1/olympics/{year}/podiums`](https://boxingapi.net/documentation/olympic-podiums) | The medallists in each event of one Games | Archive |

### Odds and upsets

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `odds.get()` | [`GET /v1/odds/{id}`](https://boxingapi.net/documentation/odds) | A bout's opening and closing prices, and the closing chance of each side | Complete |
| `odds.upsets()` | [`GET /v1/upsets`](https://boxingapi.net/documentation/upsets) | The wins the closing prices least expected | Complete |
| `odds.upset_years()` | [`GET /v1/upsets/years`](https://boxingapi.net/documentation/upsets-years) | By year, how often the underdog won | Complete |
| `odds.favourites()` | [`GET /v1/stats/favourites`](https://boxingapi.net/documentation/stats-favourites) | How often favourites won, by how strongly they were favoured | Complete |

### Changes

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `database.changes()` | [`GET /v1/changes`](https://boxingapi.net/documentation/results-guide) | Everything added, corrected, removed or merged since a time, oldest first | Live |

### Your key

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `account.usage()` | [`GET /v1/usage`](https://boxingapi.net/documentation/usage) | The plan, calls used and the limits | Free |

## Paging

Long lists come up to 50 rows a page. `items()` walks all of them, fetching as it goes:

```python
for bout in boxing.fighters.bouts("fi_bqwphsmn").items():          # every bout
    ...
for bout in boxing.fighters.bouts("fi_bqwphsmn").items(max=100):  # the last 100
    ...
for page in boxing.rankings.list().pages():
    print(page.meta["count"])
```

Each page is one call.

## Async

`AsyncClient` has the same resources and calls:

```python
import asyncio
from boxingapi import AsyncClient

async def main():
    async with AsyncClient() as boxing:
        a, b = await asyncio.gather(boxing.fighters.get("fi_xyeh3zj8"), boxing.fighters.get("fi_2mp6bfpz"))
        print(a["name"], b["name"])
        page = await boxing.results.yesterday()
        async for bout in page.items():
            print(bout["a"]["name"], "v", bout["b"]["name"], bout["method"])

asyncio.run(main())
```

## Errors

Every error extends `BoxingAPIError`. Those the API sends also carry `status`, `code` and `docs`, a link that explains it.

| Exception | When |
|---|---|
| `AuthenticationError` | No key, or one the API does not know |
| `UpgradeRequiredError` | The endpoint or the dates are on a bigger plan, which `plan_needed` names |
| `NotFoundError` | Nothing has that id |
| `ValidationError` | A parameter is missing, malformed or unknown; the message names it |
| `RateLimitError` | Too many calls this minute, and the retries ran out |
| `QuotaExceededError` | The day's calls are spent. They start again at 00:00 UTC |
| `ServerError` | Something went wrong on the API's side |
| `ConnectionError` | No answer came back |

```python
from boxingapi import NotFoundError, UpgradeRequiredError

try:
    bout = boxing.bouts.get("bt_tap9w66t")
except NotFoundError:
    print("No such bout")
except UpgradeRequiredError as e:
    print(e, e.plan_needed)
```

The API's own list is on the [errors page](https://boxingapi.net/documentation/errors).

## Limits and retries

- Over the minute's limit, the client waits as long as the API asks, then tries again.
- Server errors and lost connections are tried twice more, with a growing wait.
- A spent quota, a bad request or a missing plan is raised at once.
- `boxing.last_rate_limit` holds the limits from the last answer, and `boxing.account.usage()` reads them in full without counting as a call.

The limits for each plan are on the [plans page](https://boxingapi.net/pricing).

## Settings

```python
Client(
    api_key=None,          # or BOXING_API_KEY
    timeout=30.0,          # seconds for one call
    max_retries=2,
    max_retry_delay=60.0,  # a longer wait is raised instead
    http_client=None,      # your own httpx.Client, for a proxy
)
```

Any path can also be asked for directly: `boxing.get("/v1/fighters/{id}/bouts", {"id": "fi_xyeh3zj8"})`.

## Questions

**Is there a free boxing API?** Yes. A [free key](https://boxingapi.net/login) reads results from yesterday and today, fights to come, whole fight cards and the current rankings, with no card.

**Can I get a boxer's record?** Yes, from the Live plan. `boxing.fighters.list("canelo alvarez")` finds the fighter by any spelling, with wins, losses and draws.

**Which rankings does it have?** The WBC, WBA, IBF and WBO, with champions, an independent board, and the API's own ratings. `boxing.rankings.divisions()` lists them all.

**Does it cover women's boxing?** Yes. Pass `women=True`.

**Does it have amateur and Olympic boxing?** Yes, through `boxing.events` and with `kind="amateur"` or `kind="olympic"`.

**Can an AI assistant use it?** Yes. The API has its own [MCP server](https://boxingapi.net/mcp) for Claude and other assistants.

**Something is wrong or missing.** For the data or your account, use the [support page](https://boxingapi.net/support). For this client, open an [issue](https://github.com/BoxingAPI/python-sdk/issues).

## Licence

The code is MIT licensed, see [LICENSE](LICENSE). The data is under the [API's terms](https://boxingapi.net/terms).
