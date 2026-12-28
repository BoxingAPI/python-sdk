"""Every endpoint, grouped as resources. Each is written once and serves both clients: on
:class:`~boxingapi.Client` a call returns a :class:`~boxingapi.Response`, on :class:`~boxingapi.AsyncClient` an awaitable
:class:`~boxingapi.AsyncResponse`.

Each description ends with the smallest plan that opens it: https://boxingapi.net/pricing

Ids start with what they name: ``fi_`` a fighter, ``bt_`` a bout, ``fx_`` a fight to come, ``cd_`` a fight card, ``jd_`` a
judge, ``rf_`` a referee and ``ev_`` an event. ``kind`` is ``professional``, ``amateur``, ``olympic``, ``exhibition``,
``bare-knuckle`` or ``influencer``. ``women`` is ``True`` for women's bouts only and ``False`` for men's. A page holds up
to 50 rows.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Any, Generic, Mapping, Optional, Sequence, TypeVar, Union

R = TypeVar("R")

Day = Union[str, date]
"""``YYYY-MM-DD``, or a date."""


class _Resource(Generic[R]):
    def __init__(self, client: Any) -> None:
        self._c = client

    def _get(self, path: str, /, **params: Any) -> R:
        # "from" is a word Python keeps for itself, so the methods say date_from and date_to.
        named = {{"date_from": "from", "date_to": "to"}.get(k, k): v for k, v in params.items()}
        return self._c.get(path, named)  # type: ignore[no-any-return]


class Results(_Resource[R]):
    """Results as they land."""

    def yesterday(self, kind: Optional[str] = None, *, per_page: Optional[int] = None, page: Optional[int] = None,
                  cursor: Optional[str] = None) -> R:
        """``GET /v1/results/yesterday``: every bout decided yesterday, in UTC, professional first. Plan:
        Free."""
        return self._get("/v1/results/yesterday", kind=kind, per_page=per_page, page=page, cursor=cursor)

    def today(self, kind: Optional[str] = None, *, per_page: Optional[int] = None, page: Optional[int] = None,
              cursor: Optional[str] = None) -> R:
        """``GET /v1/results/today``: every bout decided so far today, in UTC. Plan: Free."""
        return self._get("/v1/results/today", kind=kind, per_page=per_page, page=page, cursor=cursor)

    def completeness(self, days: Optional[int] = None) -> R:
        """``GET /v1/results/completeness``: day by day, how many results are in and how soon they landed. Not
        counted as a call. Plan: Free."""
        return self._get("/v1/results/completeness", days=days)


class Bouts(_Resource[R]):
    """Bouts: results, title fights and judges' cards."""

    def list(self, date: Optional[Day] = None, *, date_from: Optional[Day] = None, date_to: Optional[Day] = None,
             kind: Optional[str] = None, fighter: Optional[str] = None, women: Optional[bool] = None,
             method: Optional[str] = None, disputed: Optional[bool] = None, promoter: Optional[str] = None,
             division: Optional[str] = None, title_body: Optional[str] = None, title_level: Optional[str] = None,
             per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/bouts``: bouts, newest first, by day, dates, kind, fighter, method or promoter. The plan
        sets how far back it reads. Plan: Free."""
        return self._get("/v1/bouts", date=date, date_from=date_from, date_to=date_to, kind=kind, fighter=fighter,
                         women=women, method=method, disputed=disputed, promoter=promoter, division=division,
                         title_body=title_body, title_level=title_level, per_page=per_page, page=page, cursor=cursor)

    def get(self, bout_id: str) -> R:  # noqa: A002
        """``GET /v1/bouts/{id}``: one bout in full: both records going in, method, round, venue, referee and
        cards. Plan: Free."""
        return self._get("/v1/bouts/{id}", id=bout_id)

    def cards(self, bout_id: str) -> R:  # noqa: A002
        """``GET /v1/bouts/{id}/cards``: each judge's card for a bout, with the judge named and the total in
        ``meta``. Plan: Live."""
        return self._get("/v1/bouts/{id}/cards", id=bout_id)

    def title_fights(self, q: Optional[str] = None, *, date_from: Optional[Day] = None, date_to: Optional[Day] = None,
                     fighter: Optional[str] = None, women: Optional[bool] = None, division: Optional[str] = None,
                     title_body: Optional[str] = None, title_level: Optional[str] = None, sort: Optional[str] = None,
                     per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/title-fights``: professional bouts with a title at stake, newest first. ``q`` matches the
        title, such as ``wbc heavyweight``. Plan: Live."""
        return self._get("/v1/title-fights", q=q, date_from=date_from, date_to=date_to, fighter=fighter, women=women,
                         division=division, title_body=title_body, title_level=title_level, sort=sort,
                         per_page=per_page, page=page, cursor=cursor)


class Fights(_Resource[R]):
    """Fights to come."""

    def upcoming(self, days: Optional[int] = None, *, per_page: Optional[int] = None, page: Optional[int] = None,
                 cursor: Optional[str] = None) -> R:
        """``GET /v1/fights/upcoming``: scheduled fights, soonest first, with both records. Prices need the
        Live plan. Plan: Free."""
        return self._get("/v1/fights/upcoming", days=days, per_page=per_page, page=page, cursor=cursor)

    def get(self, fight_id: str) -> R:  # noqa: A002
        """``GET /v1/fights/{id}``: one fight before and after it is boxed: its status, and the id of its
        result. Plan: Free."""
        return self._get("/v1/fights/{id}", id=fight_id)


class Cards(_Resource[R]):
    """Fight cards as whole events."""

    def list(self, *, date_from: Optional[Day] = None, date_to: Optional[Day] = None, country: Optional[str] = None,
             venue: Optional[str] = None, promoter: Optional[str] = None, fighter: Optional[str] = None,
             per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/cards``: professional cards from today on, or between two days: hall, town, promoter and
        headliners. Plan: Free."""
        return self._get("/v1/cards", date_from=date_from, date_to=date_to, country=country, venue=venue,
                         promoter=promoter, fighter=fighter, per_page=per_page, page=page, cursor=cursor)

    def get(self, card_id: str) -> R:  # noqa: A002
        """``GET /v1/cards/{id}``: one card with every bout on it, the main event first. Plan: Free."""
        return self._get("/v1/cards/{id}", id=card_id)


class Fighters(_Resource[R]):
    """Fighters: records, bouts, rankings and head to head."""

    def list(self, q: Optional[str] = None, *, country: Optional[str] = None, division: Optional[str] = None,
             sex: Optional[str] = None, stance: Optional[str] = None, born_year: Optional[int] = None,
             active: Optional[bool] = None, per_page: Optional[int] = None, page: Optional[int] = None,
             cursor: Optional[str] = None) -> R:
        """``GET /v1/fighters``: fighters by name in any spelling, country, division, stance or year of birth.
        Plan: Live."""
        return self._get("/v1/fighters", q=q, country=country, division=division, sex=sex, stance=stance,
                         born_year=born_year, active=active, per_page=per_page, page=page, cursor=cursor)

    def get(self, fighter_id: str) -> R:  # noqa: A002
        """``GET /v1/fighters/{id}``: one fighter: profile, division, professional record, wins inside the
        distance, titles and rating. Plan: Live."""
        return self._get("/v1/fighters/{id}", id=fighter_id)

    def bouts(self, fighter_id: str, kind: Optional[str] = None, *, per_page: Optional[int] = None,  # noqa: A002
              page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/fighters/{id}/bouts``: every bout of a fighter, newest first. Plan: Live."""
        return self._get("/v1/fighters/{id}/bouts", id=fighter_id, kind=kind, per_page=per_page, page=page,
                         cursor=cursor)

    def next(self, fighter_id: str) -> R:  # noqa: A002
        """``GET /v1/fighters/{id}/next``: a fighter's fights to come, soonest first. Plan: Live."""
        return self._get("/v1/fighters/{id}/next", id=fighter_id)

    def rankings(self, fighter_id: str) -> R:  # noqa: A002
        """``GET /v1/fighters/{id}/rankings``: every current list a fighter is champion of or ranked in. Plan:
        Live."""
        return self._get("/v1/fighters/{id}/rankings", id=fighter_id)

    def ranking_history(self, fighter_id: str, body: Optional[str] = None, division: Optional[str] = None, *,
                        date_from: Optional[Day] = None, date_to: Optional[Day] = None,
                        per_page: Optional[int] = None, page: Optional[int] = None,
                        cursor: Optional[str] = None) -> R:
        """``GET /v1/fighters/{id}/rankings/history``: every monthly list a fighter was on, oldest first, with
        the rank and the change. ``meta`` holds the first month and best rank with each body. Plan:
        Archive."""
        return self._get("/v1/fighters/{id}/rankings/history", id=fighter_id, body=body, division=division,
                         date_from=date_from, date_to=date_to, per_page=per_page, page=page, cursor=cursor)

    def titles(self, fighter_id: str, *, body: Optional[str] = None, division: Optional[str] = None,  # noqa: A002
               level: Optional[str] = None, current: Optional[bool] = None, per_page: Optional[int] = None,
               page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/fighters/{id}/titles``: every title reign of a fighter: when it was won, the defences,
        and when and how it ended. ``current=True`` gives those held now. Plan: Live."""
        return self._get("/v1/fighters/{id}/titles", id=fighter_id, body=body, division=division, level=level,
                         current=current, per_page=per_page, page=page, cursor=cursor)

    def ratings(self, fighter_id: str, *, interval: Optional[str] = None, per_page: Optional[int] = None,
                page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/fighters/{id}/ratings``: a fighter's rating month by month since 1960, with the rank
        held. Plan: Archive."""
        return self._get("/v1/fighters/{id}/ratings", id=fighter_id, interval=interval, per_page=per_page, page=page,
                         cursor=cursor)

    def head_to_head(self, fighter_id: str, opponent_id: str) -> R:  # noqa: A002
        """``GET /v1/fighters/{id}/vs/{other}``: every meeting of two fighters, with the wins of each. Plan:
        Archive."""
        return self._get("/v1/fighters/{id}/vs/{other}", id=fighter_id, other=opponent_id)


class Rankings(_Resource[R]):
    """Ranking lists."""

    def list(self, body: Optional[str] = None, division: Optional[str] = None, *, women: Optional[bool] = None,
             month: Optional[str] = None, per_page: Optional[int] = None, page: Optional[int] = None,
             cursor: Optional[str] = None) -> R:
        """``GET /v1/rankings``: the latest lists of the WBC, WBA, IBF, WBO and others, with champions.
        ``month`` needs the Archive plan. Plan: Free."""
        return self._get("/v1/rankings", body=body, division=division, women=women, month=month, per_page=per_page,
                         page=page, cursor=cursor)

    def divisions(self) -> R:
        """``GET /v1/rankings/divisions``: every list held, with its latest month and how far back it goes.
        Plan: Free."""
        return self._get("/v1/rankings/divisions")

    def reigns(self, body: Optional[str] = None, division: Optional[str] = None, *, women: Optional[bool] = None,
               level: Optional[str] = None, date_from: Optional[Day] = None, date_to: Optional[Day] = None,
               per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/titles/reigns``: a title's champions in order, with the dates and defences of each reign.
        Plan: Live."""
        return self._get("/v1/titles/reigns", body=body, division=division, women=women, level=level,
                         date_from=date_from, date_to=date_to, per_page=per_page, page=page, cursor=cursor)

    def movers(self, *, falling: Optional[bool] = None, women: Optional[bool] = None, per_page: Optional[int] = None,
               page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/stats/movers``: who rose most in the API's own ratings this month, or fell most with
        ``falling=True``. Plan: Live."""
        return self._get("/v1/stats/movers", falling=falling, women=women, per_page=per_page, page=page,
                         cursor=cursor)


class Judges(_Resource[R]):
    """Judges and their cards."""

    def list(self, q: Optional[str] = None, *, active: Optional[bool] = None, min_cards: Optional[int] = None,
             per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/judges``: judges by cards held, with how often a card went against the winner. Plan:
        Archive."""
        return self._get("/v1/judges", q=q, active=active, min_cards=min_cards, per_page=per_page, page=page,
                         cursor=cursor)

    def get(self, judge_id: str) -> R:  # noqa: A002
        """``GET /v1/judges/{id}``: one judge's record. Plan: Archive."""
        return self._get("/v1/judges/{id}", id=judge_id)

    def cards(self, judge_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,  # noqa: A002
              cursor: Optional[str] = None) -> R:
        """``GET /v1/judges/{id}/cards``: every card a judge turned in, newest first. Plan: Archive."""
        return self._get("/v1/judges/{id}/cards", id=judge_id, per_page=per_page, page=page, cursor=cursor)

    def agreement(self, *, from_year: Optional[int] = None, to_year: Optional[int] = None) -> R:
        """``GET /v1/stats/judges/agreement``: by year, how often three judges scored for the same side. Plan:
        Archive."""
        return self._get("/v1/stats/judges/agreement", from_year=from_year, to_year=to_year)

    def margins(self, *, from_year: Optional[int] = None, to_year: Optional[int] = None) -> R:
        """``GET /v1/stats/judges/margins``: cards by the points between the two sides. Plan: Archive."""
        return self._get("/v1/stats/judges/margins", from_year=from_year, to_year=to_year)


class Referees(_Resource[R]):
    """Referees."""

    def list(self, q: Optional[str] = None, *, min_bouts: Optional[int] = None, per_page: Optional[int] = None,
             page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/referees``: referees by professional bouts handled, with the share stopped. Plan:
        Archive."""
        return self._get("/v1/referees", q=q, min_bouts=min_bouts, per_page=per_page, page=page, cursor=cursor)

    def get(self, referee_id: str) -> R:  # noqa: A002
        """``GET /v1/referees/{id}``: one referee's record. Plan: Archive."""
        return self._get("/v1/referees/{id}", id=referee_id)

    def bouts(self, referee_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,  # noqa: A002
              cursor: Optional[str] = None) -> R:
        """``GET /v1/referees/{id}/bouts``: every professional bout a referee handled, newest first. Plan:
        Archive."""
        return self._get("/v1/referees/{id}/bouts", id=referee_id, per_page=per_page, page=page, cursor=cursor)


class Stats(_Resource[R]):
    """Questions asked of the whole archive."""

    def methods(self, kind: Optional[str] = None, *, from_year: Optional[int] = None, to_year: Optional[int] = None,
                women: Optional[bool] = None) -> R:
        """``GET /v1/stats/methods``: by year, how fights end: knockouts, stoppages, decisions and draws.
        Plan: Archive."""
        return self._get("/v1/stats/methods", kind=kind, from_year=from_year, to_year=to_year, women=women)

    def rounds(self, *, from_year: Optional[int] = None, to_year: Optional[int] = None,
               scheduled: Optional[int] = None, title: Optional[bool] = None, women: Optional[bool] = None) -> R:
        """``GET /v1/stats/rounds``: the round stoppages come in, with each round's share. Plan: Archive."""
        return self._get("/v1/stats/rounds", from_year=from_year, to_year=to_year, scheduled=scheduled, title=title,
                         women=women)

    def kinds(self, kind: Optional[str] = None, *, from_year: Optional[int] = None,
              to_year: Optional[int] = None) -> R:
        """``GET /v1/stats/kinds``: bouts by year and kind, with women's bouts apart. Plan: Archive."""
        return self._get("/v1/stats/kinds", kind=kind, from_year=from_year, to_year=to_year)

    def countries(self, q: Optional[str] = None, *, min_fighters: Optional[int] = None, sort: Optional[str] = None,
                  per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/stats/countries``: fighters and combined record by country. Plan: Archive."""
        return self._get("/v1/stats/countries", q=q, min_fighters=min_fighters, sort=sort, per_page=per_page,
                         page=page, cursor=cursor)

    def unbeaten(self, *, min_wins: Optional[int] = None, active: Optional[bool] = None, women: Optional[bool] = None,
                 per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/stats/unbeaten``: professionals with no loss, the most wins first. Plan: Live."""
        return self._get("/v1/stats/unbeaten", min_wins=min_wins, active=active, women=women, per_page=per_page,
                         page=page, cursor=cursor)

    def streaks(self, *, min: Optional[int] = None, losing: Optional[bool] = None, active: Optional[bool] = None,
                women: Optional[bool] = None, per_page: Optional[int] = None, page: Optional[int] = None,
                cursor: Optional[str] = None) -> R:
        """``GET /v1/stats/streaks``: the longest current winning runs, or losing runs with ``losing=True``.
        Plan: Live."""
        return self._get("/v1/stats/streaks", min=min, losing=losing, active=active, women=women, per_page=per_page,
                         page=page, cursor=cursor)

    def finishers(self, *, min_wins: Optional[int] = None, active: Optional[bool] = None,
                  women: Optional[bool] = None, sort: Optional[str] = None, per_page: Optional[int] = None,
                  page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/stats/finishers``: professionals by the share of wins that came inside the distance.
        Plan: Live."""
        return self._get("/v1/stats/finishers", min_wins=min_wins, active=active, women=women, sort=sort,
                         per_page=per_page, page=page, cursor=cursor)

    def busiest(self, days: Optional[int] = None, *, kind: Optional[str] = None, min_bouts: Optional[int] = None,
                per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/stats/busiest``: who has boxed most in the last year, or the last ``days``. Plan:
        Live."""
        return self._get("/v1/stats/busiest", days=days, kind=kind, min_bouts=min_bouts, per_page=per_page, page=page,
                         cursor=cursor)

    def rematches(self, fighter: Optional[str] = None, *, min_meetings: Optional[int] = None,
                  per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/stats/rematches``: pairs who met most often, with the wins of each. Plan: Archive."""
        return self._get("/v1/stats/rematches", fighter=fighter, min_meetings=min_meetings, per_page=per_page,
                         page=page, cursor=cursor)

    def careers(self, *, min_bouts: Optional[int] = None, active: Optional[bool] = None,
                per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/stats/careers``: the longest careers, from first bout to last. Plan: Archive."""
        return self._get("/v1/stats/careers", min_bouts=min_bouts, active=active, per_page=per_page, page=page,
                         cursor=cursor)

    def debuts(self, *, from_year: Optional[int] = None, to_year: Optional[int] = None) -> R:
        """``GET /v1/stats/debuts``: first professional bouts by year. Plan: Archive."""
        return self._get("/v1/stats/debuts", from_year=from_year, to_year=to_year)

    def titles(self, *, from_year: Optional[int] = None, to_year: Optional[int] = None,
               women: Optional[bool] = None) -> R:
        """``GET /v1/stats/titles``: title fights by year, and how they ended. Plan: Archive."""
        return self._get("/v1/stats/titles", from_year=from_year, to_year=to_year, women=women)

    def champions(self, *, min_wins: Optional[int] = None, women: Optional[bool] = None,
                  active: Optional[bool] = None, per_page: Optional[int] = None, page: Optional[int] = None,
                  cursor: Optional[str] = None) -> R:
        """``GET /v1/stats/champions``: fighters by title fights won. Plan: Archive."""
        return self._get("/v1/stats/champions", min_wins=min_wins, women=women, active=active, per_page=per_page,
                         page=page, cursor=cursor)

    def venues(self, q: Optional[str] = None, *, from_year: Optional[int] = None, to_year: Optional[int] = None,
               min_bouts: Optional[int] = None, per_page: Optional[int] = None, page: Optional[int] = None,
               cursor: Optional[str] = None) -> R:
        """``GET /v1/stats/venues``: the places that held the most bouts. Plan: Archive."""
        return self._get("/v1/stats/venues", q=q, from_year=from_year, to_year=to_year, min_bouts=min_bouts,
                         per_page=per_page, page=page, cursor=cursor)

    def women(self, *, from_year: Optional[int] = None, to_year: Optional[int] = None) -> R:
        """``GET /v1/stats/women``: women's professional boxing by year. Plan: Archive."""
        return self._get("/v1/stats/women", from_year=from_year, to_year=to_year)

    def activity(self, *, from_year: Optional[int] = None, to_year: Optional[int] = None) -> R:
        """``GET /v1/stats/activity``: by year, how often professionals box. Plan: Archive."""
        return self._get("/v1/stats/activity", from_year=from_year, to_year=to_year)

    def ages(self) -> R:
        """``GET /v1/stats/ages``: how often the younger fighter won, by age gap. Plan: Archive."""
        return self._get("/v1/stats/ages")

    def heights(self) -> R:
        """``GET /v1/stats/heights``: how often the taller fighter won, by height gap. Plan: Archive."""
        return self._get("/v1/stats/heights")


class Events(_Resource[R]):
    """Amateur tournaments, the Olympic Games and other events outside the professional record."""

    def list(self, kind: Optional[str] = None, *, year: Optional[int] = None, q: Optional[str] = None,
             women: Optional[bool] = None, per_page: Optional[int] = None, page: Optional[int] = None,
             cursor: Optional[str] = None) -> R:
        """``GET /v1/events``: named events, newest first. Plan: Live."""
        return self._get("/v1/events", kind=kind, year=year, q=q, women=women, per_page=per_page, page=page,
                         cursor=cursor)

    def get(self, event_id: str) -> R:  # noqa: A002
        """``GET /v1/events/{id}``: one event: its kind, year, venue and dates. Plan: Live."""
        return self._get("/v1/events/{id}", id=event_id)

    def bouts(self, event_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,  # noqa: A002
              cursor: Optional[str] = None) -> R:
        """``GET /v1/events/{id}/bouts``: every bout of an event, in order. Plan: Live."""
        return self._get("/v1/events/{id}/bouts", id=event_id, per_page=per_page, page=page, cursor=cursor)

    def olympics(self, *, youth: Optional[bool] = None) -> R:
        """``GET /v1/olympics``: every Olympic Games with boxing, newest first. Plan: Live."""
        return self._get("/v1/olympics", youth=youth)

    def medals(self, year: int, *, women: Optional[bool] = None) -> R:
        """``GET /v1/olympics/{year}/medals``: the boxing medal table of one Games. Plan: Archive."""
        return self._get("/v1/olympics/{year}/medals", year=year, women=women)

    def podiums(self, year: int, *, women: Optional[bool] = None) -> R:
        """``GET /v1/olympics/{year}/podiums``: the medallists in each event of one Games. Plan: Archive."""
        return self._get("/v1/olympics/{year}/podiums", year=year, women=women)


class Odds(_Resource[R]):
    """Prices held for past bouts, and what they say."""

    def get(self, bout_id: str) -> R:  # noqa: A002
        """``GET /v1/odds/{id}``: a bout's opening and closing prices, and the closing chance of each side.
        Plan: Complete."""
        return self._get("/v1/odds/{id}", id=bout_id)

    def upsets(self, year: Optional[int] = None, *, min_odds: Optional[int] = None, title: Optional[bool] = None,
               women: Optional[bool] = None, sort: Optional[str] = None, per_page: Optional[int] = None,
               page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/upsets``: the wins the closing prices least expected. Plan: Complete."""
        return self._get("/v1/upsets", year=year, min_odds=min_odds, title=title, women=women, sort=sort,
                         per_page=per_page, page=page, cursor=cursor)

    def upset_years(self) -> R:
        """``GET /v1/upsets/years``: by year, how often the underdog won. Plan: Complete."""
        return self._get("/v1/upsets/years")

    def favourites(self) -> R:
        """``GET /v1/stats/favourites``: how often favourites won, by how strongly they were favoured. Plan:
        Complete."""
        return self._get("/v1/stats/favourites")


class Database(_Resource[R]):
    """What changed."""

    def changes(self, since: Optional[Union[str, datetime]] = None, *, type: Optional[str] = None,  # noqa: A002
                per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/changes``: everything added, corrected, removed or merged since a time, oldest first.
        Reaches back 30 days. Plan: Live."""
        return self._get("/v1/changes", since=since, type=type, per_page=per_page, page=page, cursor=cursor)


class Account(_Resource[R]):
    """Your key."""

    def usage(self) -> R:
        """``GET /v1/usage``: the plan, calls used and the limits. Not counted as a call. Plan: Free."""
        return self._get("/v1/usage")
