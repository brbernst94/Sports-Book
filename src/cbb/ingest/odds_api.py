"""Client for The Odds API (the-odds-api.com), NCAAB spreads and totals.

Historical snapshots exist from 2020-06-06 (10-minute intervals, 5-minute from
Sept 2022). Each historical call costs 10 credits per market per region, and
every group of up to 10 bookmakers counts as one region. Every response is
cached on disk so a snapshot is never paid for twice.

Auth: the key is sent in the x-api-key header. In the cloud environment the
network proxy injects it; locally, set ODDS_API_KEY.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

from cbb.paths import RAW_DIR

BASE = "https://api.the-odds-api.com/v4"
SPORT = "basketball_ncaab"
CACHE_DIR = RAW_DIR / "odds_api"

# Sharp books first: Pinnacle and Circa are the benchmark closes.
DEFAULT_BOOKS = [
    "pinnacle",
    "circasports",
    "lowvig",
    "betonlineag",
    "bovada",
    "draftkings",
    "fanduel",
    "betmgm",
    "williamhill_us",
    "betrivers",
]


class CreditBudgetExceeded(RuntimeError):
    pass


def historical_cost(markets: list[str], bookmakers: list[str]) -> int:
    regions = -(-len(bookmakers) // 10)
    return 10 * len(markets) * regions


class OddsAPI:
    def __init__(self, api_key: str | None = None, min_credits_left: int = 500):
        key = api_key or os.environ.get("ODDS_API_KEY") or "injected-by-proxy"
        self.session = requests.Session()
        self.session.headers.update({"x-api-key": key, "Accept-Encoding": "gzip"})
        self.min_credits_left = min_credits_left
        self.credits_remaining: int | None = None
        self.credits_used: int | None = None

    def _get(self, path: str, params: dict) -> dict | list:
        r = self.session.get(f"{BASE}{path}", params=params, timeout=60)
        r.raise_for_status()
        rem = r.headers.get("x-requests-remaining")
        used = r.headers.get("x-requests-used")
        self.credits_remaining = int(float(rem)) if rem is not None else None
        self.credits_used = int(float(used)) if used is not None else None
        return r.json()

    def _check_budget(self, cost: int) -> None:
        if (
            self.credits_remaining is not None
            and self.credits_remaining - cost < self.min_credits_left
        ):
            raise CreditBudgetExceeded(
                f"{self.credits_remaining} credits left; call costs {cost}, "
                f"floor is {self.min_credits_left}"
            )

    def sports(self) -> list[dict]:
        """Free call; useful to confirm the key works and see credits left."""
        return self._get("/sports", {})

    def historical_events(self, when: datetime, use_cache: bool = True, **filters) -> dict:
        """Events listed at `when` (no odds). Costs 1 credit; cached."""
        when = when.astimezone(timezone.utc).replace(microsecond=0)
        stamp = when.strftime("%Y-%m-%dT%H:%M:%SZ")
        suffix = "_".join(f"{k}={v}" for k, v in sorted(filters.items()))
        name = f"{stamp}{'__' + suffix if suffix else ''}".replace(":", "")
        path = CACHE_DIR / "historical_events" / f"{name}.json"
        if use_cache and path.exists():
            return json.loads(path.read_text())
        self._check_budget(1)
        data = self._get(
            f"/historical/sports/{SPORT}/events",
            {"date": stamp, "dateFormat": "iso", **filters},
        )
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data))
        return data

    def scores(self, days_from: int = 3) -> list[dict]:
        """Live and recent final scores. Costs 2 credits with days_from (1 without)."""
        self._check_budget(2 if days_from else 1)
        params = {"dateFormat": "iso", **({"daysFrom": days_from} if days_from else {})}
        return self._get(f"/sports/{SPORT}/scores", params)

    def current_odds(
        self, markets=("spreads", "totals"), bookmakers=DEFAULT_BOOKS
    ) -> list[dict]:
        """Live board. Costs 1 credit per market per region."""
        return self._get(
            f"/sports/{SPORT}/odds",
            {
                "markets": ",".join(markets),
                "bookmakers": ",".join(bookmakers),
                "oddsFormat": "american",
                "dateFormat": "iso",
            },
        )

    def historical_snapshot(
        self,
        when: datetime,
        markets=("spreads", "totals"),
        bookmakers=DEFAULT_BOOKS,
        use_cache: bool = True,
    ) -> dict:
        """Board as it stood at `when` (UTC). Cached to disk."""
        when = when.astimezone(timezone.utc).replace(microsecond=0)
        stamp = when.strftime("%Y-%m-%dT%H:%M:%SZ")
        tag = f"{'-'.join(markets)}__{len(bookmakers)}books"
        path = CACHE_DIR / "historical" / tag / f"{stamp.replace(':', '')}.json"
        if use_cache and path.exists():
            return json.loads(path.read_text())
        cost = historical_cost(list(markets), list(bookmakers))
        self._check_budget(cost)
        data = self._get(
            f"/historical/sports/{SPORT}/odds",
            {
                "date": stamp,
                "markets": ",".join(markets),
                "bookmakers": ",".join(bookmakers),
                "oddsFormat": "american",
                "dateFormat": "iso",
            },
        )
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data))
        return data


def flatten(events: list[dict], snapshot_ts: str | None = None) -> pd.DataFrame:
    """Odds API event list -> one row per (event, book, market, outcome)."""
    rows = []
    for ev in events:
        for bk in ev.get("bookmakers", []):
            for mk in bk.get("markets", []):
                for oc in mk.get("outcomes", []):
                    rows.append(
                        {
                            "snapshot_ts": snapshot_ts,
                            "event_id": ev["id"],
                            "commence_time": ev["commence_time"],
                            "home_team": ev["home_team"],
                            "away_team": ev["away_team"],
                            "book": bk["key"],
                            "book_last_update": mk.get("last_update")
                            or bk.get("last_update"),
                            "market": mk["key"],
                            "outcome": oc["name"],
                            "point": oc.get("point"),
                            "price": oc.get("price"),
                        }
                    )
    df = pd.DataFrame(rows)
    for c in ("snapshot_ts", "commence_time", "book_last_update"):
        if c in df:
            df[c] = pd.to_datetime(df[c], utc=True)
    return df


def flatten_snapshot(snapshot: dict, drop_in_play: bool = True) -> pd.DataFrame:
    """Historical response ({timestamp, data: [...]}) -> long DataFrame.

    Snapshots include games already under way, priced with live lines. Those
    are dropped by default so they can never be mistaken for closing lines.
    """
    df = flatten(snapshot.get("data", []), snapshot.get("timestamp"))
    if drop_in_play and len(df):
        df = df[df.commence_time > df.snapshot_ts].reset_index(drop=True)
    return df
