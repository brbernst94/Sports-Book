"""Turn cached Odds API snapshots into open/close spreads per game and book.

Spreads are from the home team's perspective (negative = home favored).
"Open" is the first time we saw the book's line in our snapshots, not
necessarily the book's true first post. "Close" is the last pregame snapshot.

    python -m cbb.ingest.odds_lines
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from cbb.ingest.odds_api import CACHE_DIR, flatten_snapshot
from cbb.paths import PROCESSED_DIR


def load_snapshots(tag: str = "spreads__10books") -> pd.DataFrame:
    files = sorted((CACHE_DIR / "historical" / tag).glob("*.json"))
    frames = [flatten_snapshot(json.loads(f.read_text())) for f in files]
    frames = [f for f in frames if len(f)]
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def spreads_home_side(long: pd.DataFrame) -> pd.DataFrame:
    """One row per (snapshot, event, book): home spread and both prices."""
    s = long[long.market == "spreads"]
    home = s[s.outcome == s.home_team]
    away = s[s.outcome == s.away_team]
    keys = ["snapshot_ts", "event_id", "book"]
    out = home.merge(
        away[keys + ["point", "price"]].rename(columns={"point": "away_point", "price": "away_price"}),
        on=keys,
        how="left",
    ).rename(columns={"point": "home_spread", "price": "home_price"})
    return out[
        keys + ["commence_time", "home_team", "away_team", "book_last_update",
                "home_spread", "home_price", "away_price"]
    ]


def open_close(rows: pd.DataFrame) -> pd.DataFrame:
    rows = rows.sort_values("snapshot_ts")
    g = rows.groupby(["event_id", "book"], sort=False)
    first, last = g.first(), g.last()
    out = pd.DataFrame(
        {
            "commence_time": last.commence_time,
            "home_team": last.home_team,
            "away_team": last.away_team,
            "open_ts": first.snapshot_ts,
            "open_home_spread": first.home_spread,
            "open_home_price": first.home_price,
            "open_away_price": first.away_price,
            "close_ts": last.snapshot_ts,
            "close_home_spread": last.home_spread,
            "close_home_price": last.home_price,
            "close_away_price": last.away_price,
            "n_snapshots": g.size(),
        }
    ).reset_index()
    out["close_mins_before_tip"] = (
        (out.commence_time - out.close_ts).dt.total_seconds() / 60
    ).round(1)
    return out


def build(dest: Path = PROCESSED_DIR / "odds_api_spreads.parquet") -> pd.DataFrame:
    long = load_snapshots()
    oc = open_close(spreads_home_side(long))
    dest.parent.mkdir(parents=True, exist_ok=True)
    oc.to_parquet(dest, index=False)
    return oc


if __name__ == "__main__":
    oc = build()
    print(f"{oc.event_id.nunique():,} games, {len(oc):,} game-book rows")
    print(oc.groupby("book").event_id.nunique().sort_values(ascending=False).to_string())
