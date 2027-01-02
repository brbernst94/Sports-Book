"""Backfill a season of NCAAB lines from The Odds API, within a credit budget.

Plan per game day (US/Eastern):
  1. Two cheap event listings (1 credit each) to learn every tip time.
  2. Group tip times into clusters (games tipping within `cluster_min` of the
     first one) and take one odds snapshot `lead_min` before each cluster.
     That snapshot is the close for every game in the cluster.
  3. Optional "early" snapshots (night before, game-day morning) to capture
     opening-ish prices.

Every response is cached, so re-running never pays twice.

    python -m cbb.ingest.odds_backfill --season 2026 --dry-run
"""

from __future__ import annotations

import argparse
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

import pandas as pd

from cbb.ingest.odds_api import OddsAPI, historical_cost, DEFAULT_BOOKS

ET = ZoneInfo("America/New_York")
UTC = ZoneInfo("UTC")

# Season label = year the season ends (2026 = 2025-26).
SEASON_DATES = {
    2021: (date(2020, 11, 25), date(2021, 4, 5)),
    2022: (date(2021, 11, 9), date(2022, 4, 4)),
    2023: (date(2022, 11, 7), date(2023, 4, 3)),
    2024: (date(2023, 11, 6), date(2024, 4, 8)),
    2025: (date(2024, 11, 4), date(2025, 4, 7)),
    2026: (date(2025, 11, 3), date(2026, 4, 6)),
    2027: (date(2026, 11, 2), date(2027, 4, 5)),
}

EVENT_LISTING_TIMES_ET = (time(11, 0), time(17, 0))
EARLY_SNAPSHOT_TIMES = {
    # name: (days relative to game day, ET clock time)
    "night_before": (-1, time(23, 0)),
    "morning": (0, time(10, 0)),
}


def _et(d: date, t: time) -> datetime:
    return datetime.combine(d, t, tzinfo=ET)


def day_tip_times(api: OddsAPI, day: date) -> list[datetime]:
    """All distinct tip times (UTC) for games on an ET calendar day."""
    start = _et(day, time(0, 0)).astimezone(UTC)
    end = _et(day + timedelta(days=1), time(0, 0)).astimezone(UTC) - timedelta(seconds=1)
    filters = {
        "commenceTimeFrom": start.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "commenceTimeTo": end.strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    tips: set[datetime] = set()
    for t in EVENT_LISTING_TIMES_ET:
        resp = api.historical_events(_et(day, t), **filters)
        for ev in resp.get("data", []) or []:
            tips.add(pd.Timestamp(ev["commence_time"]).to_pydatetime())
    return sorted(tips)


def cluster_snapshot_times(
    tips: list[datetime], cluster_min: int = 20, lead_min: int = 5
) -> list[datetime]:
    """One snapshot `lead_min` before the first tip of each cluster."""
    out: list[datetime] = []
    cluster_start: datetime | None = None
    for tip in sorted(tips):
        if cluster_start is None or tip > cluster_start + timedelta(minutes=cluster_min):
            cluster_start = tip
            out.append(tip - timedelta(minutes=lead_min))
    return out


def plan_season(
    api: OddsAPI,
    season: int,
    early: tuple[str, ...] = ("night_before",),
    cluster_min: int = 20,
    lead_min: int = 5,
    start: date | None = None,
    end: date | None = None,
) -> pd.DataFrame:
    s, e = SEASON_DATES[season]
    s, e = start or s, end or e
    rows = []
    d = s
    while d <= e:
        tips = day_tip_times(api, d)
        if tips:
            for name in early:
                offset, clock = EARLY_SNAPSHOT_TIMES[name]
                rows.append({"day": d, "kind": name, "when": _et(d + timedelta(days=offset), clock)})
            for w in cluster_snapshot_times(tips, cluster_min, lead_min):
                rows.append({"day": d, "kind": "close", "when": w})
        d += timedelta(days=1)
    plan = pd.DataFrame(rows)
    if len(plan):
        plan["when"] = pd.to_datetime(plan["when"], utc=True)
        plan = plan.drop_duplicates("when").sort_values("when").reset_index(drop=True)
    return plan


def run(api: OddsAPI, plan: pd.DataFrame, markets=("spreads",), books=DEFAULT_BOOKS) -> int:
    done = 0
    for w in plan["when"]:
        api.historical_snapshot(w.to_pydatetime(), markets=markets, bookmakers=books)
        done += 1
        if done % 50 == 0:
            print(f"{done}/{len(plan)} snapshots, credits left {api.credits_remaining}", flush=True)
    return done


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--season", type=int, required=True)
    ap.add_argument("--markets", default="spreads")
    ap.add_argument("--early", default="night_before", help="comma list or 'none'")
    ap.add_argument("--start", type=date.fromisoformat)
    ap.add_argument("--end", type=date.fromisoformat)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    api = OddsAPI()
    api.sports()  # free; reads current credit balance
    early = () if args.early == "none" else tuple(args.early.split(","))
    markets = tuple(args.markets.split(","))
    plan = plan_season(api, args.season, early=early, start=args.start, end=args.end)
    per = historical_cost(list(markets), DEFAULT_BOOKS)
    print(plan.groupby("kind").size().to_string())
    print(f"{len(plan)} snapshots x {per} credits = {len(plan) * per:,} credits "
          f"(balance {api.credits_remaining:,})")
    if not args.dry_run:
        run(api, plan, markets=markets)
        print(f"done; credits left {api.credits_remaining:,}")


if __name__ == "__main__":
    main()
