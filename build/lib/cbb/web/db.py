"""SQLite store for the website: users, invites, each user's bets and passes, job runs.

Lives next to the ledger (CBB_HOME), so on Railway it sits on the mounted volume.
Bets keep the columns of ledger/bets.csv so the shared grader works on them unchanged.
"""
from __future__ import annotations

import hashlib
import hmac
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from cbb.paths import HOME

DB_PATH = HOME / "app.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL UNIQUE COLLATE NOCASE,
    pw_hash TEXT NOT NULL,
    books TEXT NOT NULL DEFAULT '',
    unit REAL NOT NULL DEFAULT 10,
    tz TEXT NOT NULL DEFAULT 'America/Denver',
    is_admin INTEGER NOT NULL DEFAULT 0,
    created_ts TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS invites (
    code TEXT PRIMARY KEY,
    note TEXT,
    created_ts TEXT NOT NULL,
    used_by INTEGER REFERENCES users(id),
    used_ts TEXT
);
CREATE TABLE IF NOT EXISTS bets (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    placed_ts TEXT NOT NULL,
    event_id TEXT NOT NULL,
    commence_time TEXT NOT NULL,
    home_team TEXT, away_team TEXT, pick TEXT, pick_side TEXT,
    line REAL, book TEXT, price REAL, stake REAL, bonus_bet INTEGER NOT NULL DEFAULT 0,
    model_line REAL, gap_at_bet REAL, source TEXT,
    result TEXT NOT NULL DEFAULT 'open',
    pin_close REAL, clv REAL, pick_margin REAL, final TEXT, units REAL, dollars REAL
);
CREATE INDEX IF NOT EXISTS bets_user ON bets(user_id, commence_time);
CREATE TABLE IF NOT EXISTS passes (
    user_id INTEGER NOT NULL REFERENCES users(id),
    event_id TEXT NOT NULL,
    ts TEXT NOT NULL,
    PRIMARY KEY (user_id, event_id)
);
CREATE TABLE IF NOT EXISTS runs (
    id INTEGER PRIMARY KEY,
    ts TEXT NOT NULL,
    kind TEXT NOT NULL,
    ok INTEGER NOT NULL,
    pulled INTEGER NOT NULL DEFAULT 0,
    credits INTEGER,
    message TEXT
);
CREATE TABLE IF NOT EXISTS kv (key TEXT PRIMARY KEY, value TEXT, ts TEXT);
"""

BET_COLS = ["placed_ts", "event_id", "commence_time", "home_team", "away_team", "pick", "pick_side", "line",
            "book", "price", "stake", "bonus_bet", "model_line", "gap_at_bet", "source", "result",
            "pin_close", "clv", "pick_margin", "final", "units", "dollars"]
GRADE_COLS = ["result", "pin_close", "clv", "pick_margin", "final", "units", "dollars"]


def utcnow() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def connect(path: Path | None = None) -> sqlite3.Connection:
    path = path or DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path, timeout=30, check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("PRAGMA foreign_keys=ON")
    con.executescript(SCHEMA)
    return con


@contextmanager
def tx(con: sqlite3.Connection):
    try:
        yield con
        con.commit()
    except Exception:
        con.rollback()
        raise


# ---------------------------------------------------------------- passwords
def hash_pw(pw: str) -> str:
    salt = secrets.token_bytes(16)
    h = hashlib.scrypt(pw.encode(), salt=salt, n=2 ** 14, r=8, p=1)
    return f"scrypt${salt.hex()}${h.hex()}"


def check_pw(pw: str, stored: str) -> bool:
    try:
        _, salt, h = stored.split("$")
        got = hashlib.scrypt(pw.encode(), salt=bytes.fromhex(salt), n=2 ** 14, r=8, p=1)
        return hmac.compare_digest(got.hex(), h)
    except ValueError:
        return False


# ---------------------------------------------------------------- users
def create_user(con, username: str, pw: str, books: list[str], is_admin: bool = False) -> int:
    with tx(con):
        cur = con.execute("INSERT INTO users (username, pw_hash, books, is_admin, created_ts) VALUES (?,?,?,?,?)",
                          (username.strip(), hash_pw(pw), ",".join(books), int(is_admin), utcnow()))
    return cur.lastrowid


def get_user(con, user_id: int):
    return con.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()


def find_user(con, username: str):
    return con.execute("SELECT * FROM users WHERE username=?", (username.strip(),)).fetchone()


def user_count(con) -> int:
    return con.execute("SELECT COUNT(*) FROM users").fetchone()[0]


def user_books(user) -> list[str]:
    return [b for b in (user["books"] or "").split(",") if b]


# ---------------------------------------------------------------- invites
def new_invite(con, note: str = "") -> str:
    code = "-".join(secrets.token_hex(2) for _ in range(3))
    with tx(con):
        con.execute("INSERT INTO invites (code, note, created_ts) VALUES (?,?,?)", (code, note, utcnow()))
    return code


def use_invite(con, code: str, user_id: int) -> None:
    con.execute("UPDATE invites SET used_by=?, used_ts=? WHERE code=?", (user_id, utcnow(), code.strip().lower()))


def valid_invite(con, code: str) -> bool:
    row = con.execute("SELECT used_by FROM invites WHERE code=?", (code.strip().lower(),)).fetchone()
    return row is not None and row["used_by"] is None


# ---------------------------------------------------------------- bets
def bets_frame(con, user_id: int | None = None) -> pd.DataFrame:
    q = "SELECT * FROM bets" + (" WHERE user_id=?" if user_id is not None else "")
    df = pd.read_sql_query(q, con, params=(user_id,) if user_id is not None else ())
    for c in ["placed_ts", "commence_time"]:
        df[c] = pd.to_datetime(df[c], utc=True, format="ISO8601")
    return df


def add_bet(con, user_id: int, bet: dict) -> int:
    cols = [c for c in BET_COLS if c in bet]
    with tx(con):
        cur = con.execute(f"INSERT INTO bets (user_id, {', '.join(cols)}) VALUES (?, {', '.join('?' * len(cols))})",
                          (user_id, *[_sql(bet[c]) for c in cols]))
    return cur.lastrowid


def save_grades(con, graded: pd.DataFrame) -> int:
    """Write grade columns back for rows that changed (graded has the bets table's id column)."""
    n = 0
    with tx(con):
        for r in graded.itertuples():
            con.execute(f"UPDATE bets SET {', '.join(f'{c}=?' for c in GRADE_COLS)} WHERE id=?",
                        (*[_sql(getattr(r, c)) for c in GRADE_COLS], r.id))
            n += 1
    return n


def _sql(v):
    if v is None:
        return None
    if isinstance(v, pd.Timestamp):
        return v.isoformat()
    try:
        if pd.isna(v):
            return None
    except (TypeError, ValueError):
        pass
    if hasattr(v, "item"):
        return v.item()
    return v


# ---------------------------------------------------------------- passes, runs, kv
def pass_event(con, user_id: int, event_id: str) -> None:
    with tx(con):
        con.execute("INSERT OR REPLACE INTO passes (user_id, event_id, ts) VALUES (?,?,?)", (user_id, event_id, utcnow()))


def unpass_event(con, user_id: int, event_id: str) -> None:
    with tx(con):
        con.execute("DELETE FROM passes WHERE user_id=? AND event_id=?", (user_id, event_id))


def passed_events(con, user_id: int) -> set[str]:
    return {r[0] for r in con.execute("SELECT event_id FROM passes WHERE user_id=?", (user_id,))}


def bet_events(con, user_id: int) -> set[str]:
    return {r[0] for r in con.execute("SELECT DISTINCT event_id FROM bets WHERE user_id=?", (user_id,))}


def log_run(con, kind: str, ok: bool, pulled: bool, credits: int | None, message: str) -> None:
    with tx(con):
        con.execute("INSERT INTO runs (ts, kind, ok, pulled, credits, message) VALUES (?,?,?,?,?,?)",
                    (utcnow(), kind, int(ok), int(pulled), credits, message[:2000]))


def last_runs(con, n: int = 10):
    return con.execute("SELECT * FROM runs ORDER BY id DESC LIMIT ?", (n,)).fetchall()


def last_pull_ts(con) -> str | None:
    r = con.execute("SELECT ts FROM runs WHERE ok=1 AND pulled=1 ORDER BY id DESC LIMIT 1").fetchone()
    return r["ts"] if r else None


def kv_get(con, key: str):
    r = con.execute("SELECT value, ts FROM kv WHERE key=?", (key,)).fetchone()
    return (r["value"], r["ts"]) if r else (None, None)


def kv_set(con, key: str, value: str | None) -> None:
    with tx(con):
        if value is None:
            con.execute("DELETE FROM kv WHERE key=?", (key,))
        else:
            con.execute("INSERT OR REPLACE INTO kv (key, value, ts) VALUES (?,?,?)", (key, value, utcnow()))
