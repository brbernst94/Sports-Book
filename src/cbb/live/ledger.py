"""Durable, git-committed record of lines, games and picks.

ledger/lines/YYYY-MM-DD.csv  one row per (event, book): first and last pregame spread we saw
ledger/games.csv             odds event -> ESPN game: conference, neutral site, final score
ledger/picks.csv             every paper pick, graded once the game is final
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from cbb.paths import HOME

LEDGER = HOME / "ledger"
LINES_DIR = LEDGER / "lines"
GAMES = LEDGER / "games.csv"
PICKS = LEDGER / "picks.csv"
ET = "America/New_York"

LINE_COLS = ["event_id", "book", "commence_time", "home_team", "away_team",
             "first_ts", "first_spread", "first_home_price", "first_away_price",
             "last_ts", "last_spread", "last_home_price", "last_away_price", "n_seen"]
TS_COLS = ["commence_time", "first_ts", "last_ts"]


def _read(path: Path, ts_cols=()) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()
    df = pd.read_csv(path, dtype={"event_id": str, "espn_id": str})
    for c in ts_cols:
        if c in df:
            df[c] = pd.to_datetime(df[c], utc=True, format="ISO8601")
    return df


def update_lines(snap: pd.DataFrame) -> int:
    """snap: home-side spreads from one pull (snapshot_ts, event_id, book, ...). Pregame rows only."""
    snap = snap[snap.commence_time > snap.snapshot_ts]
    if snap.empty:
        return 0
    snap = snap.assign(day=snap.commence_time.dt.tz_convert(ET).dt.strftime("%Y-%m-%d"))
    LINES_DIR.mkdir(parents=True, exist_ok=True)
    for day, s in snap.groupby("day"):
        path = LINES_DIR / f"{day}.csv"
        old = _read(path, TS_COLS)
        new = pd.DataFrame({
            "event_id": s.event_id, "book": s.book, "commence_time": s.commence_time,
            "home_team": s.home_team, "away_team": s.away_team,
            "first_ts": s.snapshot_ts, "first_spread": s.home_spread,
            "first_home_price": s.home_price, "first_away_price": s.away_price,
            "last_ts": s.snapshot_ts, "last_spread": s.home_spread,
            "last_home_price": s.home_price, "last_away_price": s.away_price, "n_seen": 1,
        })
        if old.empty:
            merged = new
        else:
            both = old.merge(new, on=["event_id", "book"], how="outer", suffixes=("", "_n"))
            has_new = both.last_ts_n.notna()
            is_new_row = both.first_ts.isna()
            for c in ["commence_time", "home_team", "away_team", "first_ts", "first_spread",
                      "first_home_price", "first_away_price"]:
                both.loc[is_new_row, c] = both.loc[is_new_row, f"{c}_n"]
            newer = has_new & (both.last_ts.isna() | (both.last_ts_n > both.last_ts))
            # The feed sometimes flips which team is "home" (neutral sites, or a book that posted early).
            # Re-orient the stored first line to the latest home team so first and last stay comparable.
            flip = newer & ~is_new_row & (both.home_team != both.home_team_n)
            if flip.any():
                both.loc[flip, "first_spread"] = -both.loc[flip, "first_spread"]
                fh = both.loc[flip, "first_home_price"].copy()
                both.loc[flip, "first_home_price"] = both.loc[flip, "first_away_price"]
                both.loc[flip, "first_away_price"] = fh
                both.loc[flip, "home_team"] = both.loc[flip, "home_team_n"]
                both.loc[flip, "away_team"] = both.loc[flip, "away_team_n"]
            for c in ["last_ts", "last_spread", "last_home_price", "last_away_price", "commence_time"]:
                both.loc[newer, c] = both.loc[newer, f"{c}_n"]
            both["n_seen"] = both.n_seen.fillna(0) + has_new.astype(int)
            merged = both[LINE_COLS]
        merged.sort_values(["commence_time", "event_id", "book"])[LINE_COLS].to_csv(path, index=False)
    return len(snap)


def read_lines(since: str | None = None) -> pd.DataFrame:
    files = sorted(LINES_DIR.glob("*.csv"))
    if since:
        files = [f for f in files if f.stem >= since]
    frames = [_read(f, TS_COLS) for f in files]
    frames = [f for f in frames if len(f)]
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=LINE_COLS)


def read_games() -> pd.DataFrame:
    return _read(GAMES, ["start"])


def write_games(df: pd.DataFrame) -> None:
    GAMES.parent.mkdir(parents=True, exist_ok=True)
    df.sort_values("start").to_csv(GAMES, index=False)


def read_picks() -> pd.DataFrame:
    return _read(PICKS, ["created_ts", "commence_time", "line_ts"])


def write_picks(df: pd.DataFrame) -> None:
    df.sort_values("created_ts").to_csv(PICKS, index=False)


def merge_line_rows(a: pd.DataFrame, b: pd.DataFrame) -> pd.DataFrame:
    """Combine two sets of (event, book) rows: earliest first line, latest last line, sightings summed."""
    both = pd.concat([a, b], ignore_index=True)
    out = []
    for _, g in both.groupby(["event_id", "book"], sort=False):
        if len(g) == 1:
            out.append(g.iloc[0])
            continue
        last = g.loc[g.last_ts.idxmax()].copy()
        first = g.loc[g.first_ts.idxmin()]
        fs, fh, fa = first.first_spread, first.first_home_price, first.first_away_price
        if first.home_team != last.home_team:
            fs, fh, fa = -fs, fa, fh
        last["first_ts"], last["first_spread"] = first.first_ts, fs
        last["first_home_price"], last["first_away_price"] = fh, fa
        last["n_seen"] = g.n_seen.fillna(0).sum()
        out.append(last)
    return pd.DataFrame(out)[LINE_COLS]


def import_lines_file(day: str, df: pd.DataFrame) -> int:
    """Merge an exported day of lines into this ledger (used to move history onto the website)."""
    for c in TS_COLS:
        df[c] = pd.to_datetime(df[c], utc=True, format="ISO8601")
    path = LINES_DIR / f"{day}.csv"
    old = _read(path, TS_COLS)
    merged = df[LINE_COLS] if old.empty else merge_line_rows(old, df[LINE_COLS])
    LINES_DIR.mkdir(parents=True, exist_ok=True)
    merged.sort_values(["commence_time", "event_id", "book"]).to_csv(path, index=False)
    return len(merged)
