from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

import httpx
import pytest

import boxingapi
from boxingapi import (
    APIError,
    AuthenticationError,
    ConnectionError,
    NotFoundError,
    QuotaExceededError,
    RateLimitError,
    ServerError,
    BoxingAPIError,
    UpgradeRequiredError,
    ValidationError,
)


def test_sends_the_key_as_a_bearer_token_and_never_in_the_address(boxing, q):
    q.page({})
    boxing.account.usage()
    r = q.requests[0]
    assert r.headers["Authorization"] == "Bearer key_test"
    assert str(r.url) == "https://api.boxingapi.net/v1/usage"
    assert "key_test" not in repr(boxing)


def test_a_missing_key_is_refused_before_any_call(monkeypatch):
    monkeypatch.delenv("BOXING_API_KEY", raising=False)
    for key in (None, "", "  "):
        with pytest.raises(BoxingAPIError, match="free key"):
            boxingapi.Client(key)


def test_the_key_can_come_from_the_environment(monkeypatch):
    monkeypatch.setenv("BOXING_API_KEY", " key_env ")
    assert boxingapi.Client()._headers["Authorization"] == "Bearer key_env"


def test_values_are_sent_as_the_api_reads_them(boxing, q):
    q.page([])
    late = datetime(2026, 12, 21, 1, 0, tzinfo=timezone(timedelta(hours=7)))
    boxing.bouts.list(date_from=date(2026, 12, 1), date_to=late, per_page=10)
    assert q.query() == {"from": "2026-12-01", "to": "2026-12-20", "per_page": "10"}
    q.page([])
    boxing.database.changes(datetime(2026, 12, 24, 16, 0, tzinfo=timezone(timedelta(hours=7))), type="bout")
    assert (q.path(), q.query()) == ("/v1/changes", {"since": "2026-12-24T09:00:00Z", "type": "bout"})
    q.page([])
    boxing.stats.unbeaten(min_wins=25, women=False)
    assert q.query() == {"min_wins": "25", "women": "false"}


def test_ids_are_escaped_and_required(boxing, q):
    q.page({})
    boxing.fighters.get("a/b c?")
    assert q.path() == "/v1/fighters/a%2Fb%20c%3F"
    with pytest.raises(ValueError, match="id is required"):
        boxing.fighters.get("")


def test_an_answer_behaves_like_its_data(boxing, q):
    q.json(200, {"data": {"name": "Terence Crawford", "record": None}, "meta": {"plan": "Free"}},
           {"x-ratelimit-limit": "10", "x-ratelimit-remaining": "9", "x-ratelimit-reset": "12", "x-quota-remaining": "49"})
    p = boxing.fighters.get("fi_xyeh3zj8")
    assert p["name"] == "Terence Crawford" and p.get("umpire", "-") == "-" and "name" in p
    assert p.rate_limit == boxingapi.RateLimit(10, 9, 12, 49) == boxing.last_rate_limit
    assert p.to_dict()["meta"] == {"plan": "Free"}
    assert list(p.items()) == []


def test_an_empty_meta_comes_as_a_list_and_is_read_as_nothing(boxing, q):
    q.json(200, {"data": {"id": "mt_1"}, "meta": []})
    m = boxing.bouts.get("mt_1")
    assert m.meta == {} and not m.has_more
    assert m.rate_limit == boxingapi.RateLimit(None, None, None, None)


def test_items_walk_every_page_with_the_same_filters(boxing, q):
    q.page([1, 2], next_cursor="c_2")
    q.page([3], next_cursor=None)
    assert list(boxing.bouts.list(kind="amateur").items()) == [1, 2, 3]
    assert q.query() == {"kind": "amateur", "cursor": "c_2"}


def test_a_page_number_is_dropped_once_a_cursor_takes_over(boxing, q):
    q.page([1], next_cursor="c_2")
    q.page([2])
    assert list(boxing.fighters.list("crawford", page=3).items()) == [1, 2]
    assert q.query() == {"q": "crawford", "cursor": "c_2"}


def test_a_path_keeps_its_ids_on_the_next_page(boxing, q):
    q.page([1], next_cursor="c_2")
    q.page([2])
    assert list(boxing.fighters.bouts("fi_1").items()) == [1, 2]
    assert (q.path(), q.query()) == ("/v1/fighters/fi_1/bouts", {"cursor": "c_2"})


def test_items_stop_at_max_without_fetching_more(boxing, q):
    q.page([1, 2, 3], next_cursor="c_2")
    assert list(boxing.results.yesterday().items(max=3)) == [1, 2, 3]
    assert list(boxingapi.Response([1], {}, httpx.Response(200)).items(max=0)) == []
    assert len(q.requests) == 1


def test_a_list_that_only_counts_its_pages_is_walked_by_number(boxing, q):
    q.page([1], page=1, total_pages=2, next_page=2)
    q.page([2], page=2, total_pages=2, next_page=None)
    assert list(boxing.rankings.list().items()) == [1, 2]
    assert q.query() == {"page": "2"}


def test_the_last_page_ends_the_walk_whatever_the_page_numbers_say(boxing, q):
    q.page([1], next_cursor=None, page=1, next_page=2)
    assert list(boxing.results.yesterday().items()) == [1] and len(q.requests) == 1


def test_rows_beside_other_details_are_found(boxing, q):
    q.page({"meetings": 2, "first_wins": 1, "bouts": [1, 2]})
    h = boxing.fighters.head_to_head("fi_1", "fi_2")
    assert h["meetings"] == 2 and list(h.items()) == [1, 2]
    assert q.path() == "/v1/fighters/fi_1/vs/fi_2"


def test_a_count_named_matches_is_not_taken_for_rows(boxing, q):
    q.page({"id": "fi_1", "bouts": 45})
    assert list(boxing.fighters.get("fi_1").items()) == []


def test_a_cursor_that_never_moves_cannot_loop_for_ever(boxing, q):
    for _ in range(3):
        q.page([], next_cursor="c_same")
    assert list(boxing.bouts.list().items()) == []
    assert len(q.requests) == 2


@pytest.mark.parametrize("status,code,cls", [
    (400, "bad_request", ValidationError),
    (401, "unauthorized", AuthenticationError),
    (403, "upgrade_required", UpgradeRequiredError),
    (404, "not_found", NotFoundError),
    (405, "bad_request", APIError),
    (422, "unknown_parameter", ValidationError),
    (429, "quota_exceeded", QuotaExceededError),
])
def test_errors_become_exceptions_at_once(boxing, q, slept, status, code, cls):
    q.error(status, code, {"retry-after": "5"}, plan_needed="archive")
    with pytest.raises(cls) as e:
        boxing.bouts.get("mt_1")
    assert (type(e.value), e.value.status, e.value.code) == (cls, status, code)
    assert str(e.value) == "Said plainly." and e.value.docs.endswith("/errors")
    if isinstance(e.value, UpgradeRequiredError):
        assert e.value.plan_needed == "archive"
    assert slept == [] and len(q.requests) == 1


def test_an_error_page_that_is_not_json_is_still_an_error(boxing, q):
    q.answers = [httpx.Response(502, text="<html>") for _ in range(3)]
    with pytest.raises(ServerError):
        boxing.account.usage()
    q.answers = [httpx.Response(200, text="<html>")]
    with pytest.raises(APIError) as e:
        boxing.account.usage()
    assert e.value.code == "bad_response"


def test_the_minutes_limit_waits_as_long_as_the_api_says(boxing, q, slept):
    q.error(429, "rate_limited", {"retry-after": "7"})
    q.page([])
    boxing.results.yesterday()
    assert slept == [7.0]


def test_a_wait_longer_than_allowed_is_raised_not_slept(boxing, q, slept):
    q.error(429, "rate_limited", {"retry-after": "3600"})
    with pytest.raises(RateLimitError) as e:
        boxing.results.yesterday()
    assert e.value.retry_after == 3600 and slept == []


def test_server_errors_and_lost_connections_are_retried_then_raised(boxing, q, slept):
    q.error(503, "server_error")
    q.answers.append(httpx.ConnectError("reset"))
    q.page([5])
    assert boxing.results.yesterday().data == [5] and len(slept) == 2
    q.answers = [httpx.ConnectError("down")] * 3
    with pytest.raises(ConnectionError):
        boxing.results.yesterday()


def test_any_path_can_be_asked_for_directly(boxing, q):
    q.page({})
    boxing.get("v1/fighters/{id}/bouts", {"id": "fi_1", "kind": "amateur"})
    assert (q.path(), q.query()) == ("/v1/fighters/fi_1/bouts", {"kind": "amateur"})
