"""The website's job: pull lines, update results from ESPN, rebuild the board, grade every user's bets.

Runs hourly (at :05) in a background thread, at startup if the board is stale, and when a user hits
Refresh. Refresh never pulls (spends an Odds API credit) if lines were pulled in the last 10 minutes.
"""
from __future__ import annotations

import json
import os
import threading
import time
import traceback
from datetime import datetime, timedelta, timezone

import pandas as pd

from cbb.live import ledger
from cbb.live.card import build_board
from cbb.live.grading import grade_bets
from cbb.live.model import fit, pinnacle_closes
from cbb.live.run import ET, SEASON_START, pull_live, update_games
from cbb.paths import HOME
from cbb.web import db

BOARD_PATH = HOME / "board.json"
LOCK = threading.Lock()
MIN_PULL_MINUTES = 10
FRESH_MINUTES = 90  # a book's line not seen within this long of the latest pull is off the board


def can_pull() -> bool:
    return bool(os.environ.get("ODDS_API_KEY")) or os.environ.get("CBB_PULL_VIA_PROXY") == "1"


def read_board() -> dict:
    if not BOARD_PATH.exists():
        return {"generated": None, "games": [], "n_games": 0, "hca": None}
    return json.loads(BOARD_PATH.read_text())


def board_age_minutes() -> float | None:
    gen = read_board().get("generated")
    if not gen:
        return None
    return (pd.Timestamp.now(tz="UTC") - pd.Timestamp(gen)).total_seconds() / 60


def _write_board(data: dict) -> None:
    BOARD_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp = BOARD_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(data))
    tmp.replace(BOARD_PATH)


def grade_all(con, games: pd.DataFrame, now: pd.Timestamp, user_id: int | None = None) -> int:
    b = db.bets_frame(con, user_id)
    todo = b[(b.result == "open") & (b.commence_time <= now)]
    if todo.empty:
        return 0
    since = (todo.commence_time.min() - pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    graded = grade_bets(todo, games, ledger.read_lines(since=since), now)
    db.save_grades(con, graded)
    return int((graded.result != "open").sum())


def run_once(con, kind: str = "hourly", pull: bool = True, wait: float = 120) -> dict:
    if not LOCK.acquire(timeout=wait):
        return {"ok": False, "message": "another run is in progress"}
    pulled, credits, notes = False, None, []
    try:
        now = datetime.now(timezone.utc).replace(microsecond=0)
        ts = pd.Timestamp(now)
        if pull and can_pull():
            last = db.last_pull_ts(con)
            if kind == "refresh" and last and pd.Timestamp(last) > ts - pd.Timedelta(minutes=MIN_PULL_MINUTES):
                notes.append(f"lines are under {MIN_PULL_MINUTES} min old, so no new pull")
            else:
                from cbb.ingest.odds_api import OddsAPI
                api = OddsAPI(min_credits_left=200)
                snap = pull_live(api, now)
                pulled, credits = True, api.credits_remaining
                notes.append(f"pulled {snap.event_id.nunique() if len(snap) else 0} games")
        today = now.astimezone(ET).date()
        lines = ledger.read_lines(since=SEASON_START)
        if lines.empty:  # brand-new volume: nothing until the first pull or the history import
            games, ratings, board = ledger.read_games(), None, []
            notes.append("no lines yet")
        else:
            games = update_games([today + timedelta(days=k) for k in (-2, -1, 0, 1, 2)])
            ratings = fit(pinnacle_closes(lines, games), ts)
            board = build_board(lines, games, ratings, ts, max_days=3, fresh_minutes=FRESH_MINUTES) if ratings else []
            if ratings is None:
                notes.append("not enough closing lines to rate teams yet (import history)")
        _write_board({"generated": now.isoformat(), "games": board,
                      "n_games": ratings.n_games if ratings else 0, "hca": ratings.hca if ratings else None,
                      "lines_ts": lines.last_ts.max().isoformat() if len(lines) else None})
        notes.append(f"{len(board)} games on the board")
        n = grade_all(con, games, ts)
        if n:
            notes.append(f"graded {n} bets")
        msg = "; ".join(notes)
        db.log_run(con, kind, True, pulled, credits, msg)
        return {"ok": True, "message": msg, "pulled": pulled}
    except Exception as e:  # keep the site up; the admin page shows the error
        db.log_run(con, kind, False, pulled, credits, f"{e}\n{traceback.format_exc()}")
        return {"ok": False, "message": str(e)}
    finally:
        LOCK.release()


def _next_run(now: datetime) -> datetime:
    at = now.replace(minute=5, second=0, microsecond=0)
    return at if at > now else at + timedelta(hours=1)


def start_scheduler() -> threading.Thread | None:
    if os.environ.get("CBB_SCHEDULER", "1") == "0":
        return None

    def loop():
        con = db.connect()
        time.sleep(3)
        age = board_age_minutes()
        if age is None or age > 55:
            run_once(con, "startup")
        while True:
            now = datetime.now(timezone.utc)
            time.sleep(max(1.0, (_next_run(now) - now).total_seconds()))
            run_once(con, "hourly")

    t = threading.Thread(target=loop, name="hourly-job", daemon=True)
    t.start()
    return t
