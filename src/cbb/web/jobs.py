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


def _api():
    from cbb.ingest.odds_api import OddsAPI
    return OddsAPI(min_credits_left=200)


def scores_fallback(api, lines: pd.DataFrame, now: pd.Timestamp) -> tuple[pd.DataFrame, int | None]:
    """Mark recent games final from the Odds API scores feed (same event ids, so no matching).

    Only calls (2 credits) when a game that tipped 2h-3d ago isn't final yet. Keeps ESPN's neutral-site
    and conference fields when a game already has them; new games default to not neutral.
    """
    games = ledger.read_games()
    recent = lines[(lines.commence_time < now - pd.Timedelta(hours=2)) &
                   (lines.commence_time > now - pd.Timedelta(days=3))]
    done = set(games.event_id[games.completed.astype(bool)]) if len(games) else set()
    if not set(recent.event_id) - done:
        return games, None
    api = api or _api()
    home_of = recent.sort_values("last_ts").groupby("event_id").home_team.last()
    rows = []
    for e in api.scores(days_from=3):
        if not e.get("completed") or not e.get("scores") or e["id"] in done:
            continue
        sc = {x["name"]: pd.to_numeric(x["score"], errors="coerce") for x in e["scores"]}
        home = home_of.get(e["id"], e["home_team"])
        away = e["away_team"] if home == e["home_team"] else e["home_team"]
        rows.append({"event_id": e["id"], "start": pd.Timestamp(e["commence_time"]), "completed": True,
                     "home_score": sc.get(home), "away_score": sc.get(away)})
    if not rows:
        return games, 0
    new = pd.DataFrame(rows)
    prev = games.set_index("event_id").reindex(new.event_id) if len(games) else None
    for c, default in [("espn_id", None), ("swapped", False), ("neutral", False), ("home_conf_id", None),
                       ("away_conf_id", None), ("conf", "")]:
        new[c] = prev[c].values if prev is not None and c in prev else default
        if default is not None:
            new[c] = new[c].where(pd.notna(new[c]), default)
    games = pd.concat([games[~games.event_id.isin(new.event_id)] if len(games) else games, new], ignore_index=True)
    games["start"] = pd.to_datetime(games.start, utc=True)
    ledger.write_games(games)
    return games, len(new)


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
    pulled, credits, notes, api = False, None, [], None
    try:
        now = datetime.now(timezone.utc).replace(microsecond=0)
        ts = pd.Timestamp(now)
        if pull and can_pull():
            last = db.last_pull_ts(con)
            if kind == "refresh" and last and pd.Timestamp(last) > ts - pd.Timedelta(minutes=MIN_PULL_MINUTES):
                notes.append(f"lines are under {MIN_PULL_MINUTES} min old, so no new pull")
            else:
                api = _api()
                snap = pull_live(api, now)
                pulled, credits = True, api.credits_remaining
                notes.append(f"pulled {snap.event_id.nunique() if len(snap) else 0} games")
        today = now.astimezone(ET).date()
        lines = ledger.read_lines(since=SEASON_START)
        if lines.empty:  # brand-new volume: nothing until the first pull or the history import
            games, ratings, board = ledger.read_games(), None, []
            notes.append("no lines yet")
        else:
            try:
                games = update_games([today + timedelta(days=k) for k in (-2, -1, 0, 1, 2)])
            except Exception as e:  # ESPN down or blocking this host: scores from the Odds API instead
                games = ledger.read_games()
                notes.append(f"ESPN unavailable ({str(e)[:90]})")
                if can_pull():
                    games, n_sc = scores_fallback(api, lines, ts)
                    if n_sc is not None:
                        notes.append(f"{n_sc} finals from the Odds API")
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
        if api is not None and api.credits_remaining is not None:
            credits = api.credits_remaining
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
