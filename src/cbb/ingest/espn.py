"""Final scores, venues and conferences from ESPN's public scoreboard (cached).

    python -m cbb.ingest.espn 2025-11-03 2026-04-06
"""

from __future__ import annotations

import json
import sys
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import requests

from cbb.paths import PROCESSED_DIR, RAW_DIR

URL = "https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard"
ALT_URL = URL.replace("site.api.espn.com", "site.web.api.espn.com")
# ESPN's edge refuses the default python-requests agent from some cloud hosts.
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                         "Chrome/131.0 Safari/537.36", "Accept": "application/json, text/plain, */*",
           "Accept-Language": "en-US,en;q=0.9", "Referer": "https://www.espn.com/", "Origin": "https://www.espn.com"}
CACHE = RAW_DIR / "espn" / "scoreboard"


def day_games(d: date, use_cache: bool = True) -> list[dict]:
    path = CACHE / f"{d:%Y%m%d}.json"
    if use_cache and path.exists():
        return json.loads(path.read_text())
    params = {"dates": f"{d:%Y%m%d}", "groups": 50, "limit": 500}
    r = requests.get(URL, params=params, headers=HEADERS, timeout=30)
    if r.status_code in (403, 429):
        r = requests.get(ALT_URL, params=params, headers=HEADERS, timeout=30)
    r.raise_for_status()
    events = r.json().get("events", [])
    # only cache days that are finished
    if all(e["status"]["type"]["completed"] or e["status"]["type"]["name"] == "STATUS_CANCELED" for e in events):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(events))
    return events


def flatten(events: list[dict]) -> pd.DataFrame:
    rows = []
    for e in events:
        comp = e["competitions"][0]
        teams = {c["homeAway"]: c for c in comp["competitors"]}
        if set(teams) != {"home", "away"}:
            continue
        h, a = teams["home"], teams["away"]
        rows.append(
            {
                "espn_id": e["id"],
                "start": e["date"],
                "completed": e["status"]["type"]["completed"],
                "neutral": comp.get("neutralSite", False),
                "conference_game": comp.get("conferenceCompetition", False),
                "home_id": h["team"]["id"],
                "away_id": a["team"]["id"],
                "home_name": h["team"].get("displayName"),
                "away_name": a["team"].get("displayName"),
                "home_location": h["team"].get("location"),
                "away_location": a["team"].get("location"),
                "home_conf_id": h["team"].get("conferenceId"),
                "away_conf_id": a["team"].get("conferenceId"),
                "home_score": pd.to_numeric(h.get("score"), errors="coerce"),
                "away_score": pd.to_numeric(a.get("score"), errors="coerce"),
            }
        )
    df = pd.DataFrame(rows)
    if len(df):
        df["start"] = pd.to_datetime(df.start, utc=True)
    return df


def build(start: date, end: date, dest: Path = PROCESSED_DIR / "espn_games.parquet") -> pd.DataFrame:
    frames, d = [], start
    while d <= end:
        frames.append(flatten(day_games(d)))
        d += timedelta(days=1)
    df = pd.concat([f for f in frames if len(f)], ignore_index=True).drop_duplicates("espn_id")
    dest.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(dest, index=False)
    return df


if __name__ == "__main__":
    s, e = (date.fromisoformat(x) for x in sys.argv[1:3])
    df = build(s, e)
    print(f"{len(df):,} games, {df.completed.sum():,} completed")
