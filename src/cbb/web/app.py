"""The picks website.

    uvicorn cbb.web.app:app            # CBB_HOME points at the data folder (the Railway volume)

Invite-only. Each user picks their books; their card is the shared board filtered to those books.
Adding a bet moves it off the card into that user's history, which is graded automatically.
Environment: ODDS_API_KEY (pull lines), SETUP_CODE (lets the first account sign up as admin),
SESSION_SECRET (optional; else one is kept in CBB_HOME), CBB_SCHEDULER=0 (no hourly thread, for tests).
"""
from __future__ import annotations

import io
import os
import re
import secrets
import tarfile
from contextlib import asynccontextmanager
from datetime import timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd
from fastapi import Depends, FastAPI, File, Form, Header, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

from cbb.live import ledger
from cbb.live.card import ABBR, BOOKS, fmt_line, fmt_price, picks_for
from cbb.live.grading import summary
from cbb.paths import HOME
from cbb.web import db, jobs

HERE = Path(__file__).parent
TZS = {"America/New_York": "Eastern", "America/Chicago": "Central", "America/Denver": "Mountain",
       "America/Phoenix": "Arizona", "America/Los_Angeles": "Pacific"}
IMPORT_TTL = timedelta(hours=2)


def _secret_key() -> str:
    if os.environ.get("SESSION_SECRET"):
        return os.environ["SESSION_SECRET"]
    path = HOME / "secret.key"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(secrets.token_hex(32))
    return path.read_text().strip()


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.connect().close()
    jobs.start_scheduler()
    yield


app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(SessionMiddleware, secret_key=_secret_key(), same_site="lax",
                   https_only=bool(os.environ.get("RAILWAY_ENVIRONMENT_ID") or os.environ.get("RAILWAY_ENVIRONMENT")), max_age=60 * 60 * 24 * 90)
app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")
templates = Jinja2Templates(directory=HERE / "templates")
templates.env.globals.update(BOOKS=BOOKS, ABBR=ABBR, fmt_line=fmt_line, fmt_price=fmt_price, TZS=TZS)


# ---------------------------------------------------------------- helpers
def get_con():
    con = db.connect()
    try:
        yield con
    finally:
        con.close()


class Redirect(Exception):
    def __init__(self, url: str):
        self.url = url


@app.exception_handler(Redirect)
async def _redirect(request: Request, exc: Redirect):
    return RedirectResponse(exc.url, status_code=303)


def user_or_login(request: Request, con=Depends(get_con)):
    uid = request.session.get("uid")
    user = db.get_user(con, uid) if uid else None
    if user is None:
        request.session.pop("uid", None)
        raise Redirect("/login")
    return user


def admin_only(user=Depends(user_or_login)):
    if not user["is_admin"]:
        raise HTTPException(403)
    return user


def flash(request: Request, msg: str, kind: str = "ok") -> None:
    request.session["flash"] = {"msg": msg, "kind": kind}


def render(request: Request, name: str, **ctx):
    ctx.setdefault("user", None)
    return templates.TemplateResponse(request, name, {"flash": request.session.pop("flash", None), **ctx})


def local(ts, tz: str) -> pd.Timestamp:
    return pd.Timestamp(ts).tz_convert(ZoneInfo(tz))


def day_label(ts: pd.Timestamp, today: pd.Timestamp) -> str:
    d = (ts.normalize() - today.normalize()).days
    rel = {0: "Today", 1: "Tomorrow"}.get(d)
    date = ts.strftime("%A %-m/%-d")
    return f"{rel} · {date}" if rel else date


def tip_str(ts: pd.Timestamp) -> str:
    return ts.strftime("%a %-I:%M %p").replace(":00 ", " ")


def money(x) -> str:
    if x is None or pd.isna(x):
        return "-"
    return f"{'+' if x > 0 else '-' if x < 0 else ''}${abs(x):,.2f}"


templates.env.globals.update(money=money)
templates.env.filters["abbr"] = lambda bs: ", ".join(ABBR.get(b, b) for b in bs)


# ---------------------------------------------------------------- auth
@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request, con=Depends(get_con)):
    return render(request, "login.html", first=db.user_count(con) == 0)


@app.post("/login")
def login(request: Request, username: str = Form(...), password: str = Form(...), con=Depends(get_con)):
    u = db.find_user(con, username)
    if u is None or not db.check_pw(password, u["pw_hash"]):
        flash(request, "Wrong username or password.", "err")
        return RedirectResponse("/login", 303)
    request.session["uid"] = u["id"]
    return RedirectResponse("/", 303)


@app.post("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/login", 303)


@app.get("/signup", response_class=HTMLResponse)
def signup_page(request: Request, code: str = "", con=Depends(get_con)):
    return render(request, "signup.html", first=db.user_count(con) == 0, code=code)


@app.post("/signup")
def signup(request: Request, code: str = Form(...), username: str = Form(...), password: str = Form(...),
           books: list[str] = Form(default=[]), con=Depends(get_con)):
    first = db.user_count(con) == 0
    setup = os.environ.get("SETUP_CODE", "")
    if first:
        ok = bool(setup) and secrets.compare_digest(code.strip(), setup)
    else:
        ok = db.valid_invite(con, code)
    back = f"/signup?code={code}"
    if not ok:
        flash(request, "That code isn't valid." if (setup or not first) else
              "Set SETUP_CODE in Railway's variables first.", "err")
        return RedirectResponse(back, 303)
    if not re.fullmatch(r"[A-Za-z0-9_.-]{2,30}", username.strip()):
        flash(request, "Username: 2-30 letters, numbers, . _ or -", "err")
        return RedirectResponse(back, 303)
    if len(password) < 8:
        flash(request, "Password needs at least 8 characters.", "err")
        return RedirectResponse(back, 303)
    if db.find_user(con, username):
        flash(request, "That username is taken.", "err")
        return RedirectResponse(back, 303)
    books = [b for b in books if b in BOOKS] or ["fanduel"]
    uid = db.create_user(con, username, password, books, is_admin=first)
    if not first:
        with db.tx(con):
            db.use_invite(con, code, uid)
    request.session["uid"] = uid
    flash(request, f"Welcome, {username}. These are today's picks at your books.")
    return RedirectResponse("/", 303)


# ---------------------------------------------------------------- picks
@app.get("/", response_class=HTMLResponse)
def picks_page(request: Request, user=Depends(user_or_login), con=Depends(get_con)):
    board = jobs.read_board()
    now = pd.Timestamp.now(tz="UTC")
    books = db.user_books(user)
    taken, passed = db.bet_events(con, user["id"]), db.passed_events(con, user["id"])
    rows = picks_for(board["games"], books, now, skip=taken | passed)
    # Best edge first within each day (today's games stay above tomorrow's).
    rows.sort(key=lambda r: (local(r["commence_time"], user["tz"]).date(), -r["gap"]))
    passed_rows = [r for r in picks_for(board["games"], books, now, skip=taken) if r["event_id"] in passed]
    today = local(now, user["tz"])
    groups: dict[str, dict] = {}
    for r in rows:
        t = local(r["commence_time"], user["tz"])
        r["tip"], r["stake"] = tip_str(t), r["units"] * user["unit"]
        g = groups.setdefault(t.strftime("%Y%m%d"), {"label": day_label(t, today), "short": t.strftime("%a %-m/%-d"),
                                                     "rows": [], "stake": 0.0})
        g["rows"].append(r)
        g["stake"] += r["stake"]
    for r in passed_rows:
        r["tip"] = tip_str(local(r["commence_time"], user["tz"]))
    gen = board.get("generated")
    return render(request, "picks.html", user=user, groups=groups, passed=passed_rows, books=books,
                  updated=tip_str(local(gen, user["tz"])) if gen else None,
                  n_total=sum(len(v["rows"]) for v in groups.values()))


def _board_game(event_id: str) -> dict | None:
    return next((g for g in jobs.read_board()["games"] if g["event_id"] == event_id), None)


@app.post("/bet")
def add_bet(request: Request, event_id: str = Form(...), book: str = Form(...), line: float = Form(...),
            price: float = Form(...), stake: float = Form(...), user=Depends(user_or_login), con=Depends(get_con)):
    g = _board_game(event_id)
    if g is None:
        flash(request, "That game isn't on the board anymore.", "err")
        return RedirectResponse("/", 303)
    if book not in BOOKS or stake <= 0 or not (-10000 <= price <= 10000) or abs(line) > 80 or -100 < price < 100:
        flash(request, "Check the book, line, price and stake.", "err")
        return RedirectResponse("/", 303)
    db.add_bet(con, user["id"], {
        "placed_ts": db.utcnow(), "event_id": event_id, "commence_time": g["commence_time"],
        "home_team": g["home_team"], "away_team": g["away_team"], "pick": g["pick"], "pick_side": g["pick_side"],
        "line": line, "book": book, "price": price, "stake": stake, "bonus_bet": 0,
        "model_line": round(g["model"], 2), "gap_at_bet": round(line - g["model"], 2), "source": "site",
        "result": "open"})
    flash(request, f"Added {g['pick']} {fmt_line(line)} ({fmt_price(price)}) at {BOOKS[book]}, ${stake:g}.")
    return RedirectResponse("/", 303)


@app.post("/pass")
def pass_pick(request: Request, event_id: str = Form(...), user=Depends(user_or_login), con=Depends(get_con)):
    db.pass_event(con, user["id"], event_id)
    return RedirectResponse("/", 303)


@app.post("/unpass")
def unpass_pick(request: Request, event_id: str = Form(...), user=Depends(user_or_login), con=Depends(get_con)):
    db.unpass_event(con, user["id"], event_id)
    return RedirectResponse("/", 303)


@app.post("/refresh")
def refresh(request: Request, user=Depends(user_or_login), con=Depends(get_con)):
    """Re-run, and bring back passed picks that haven't tipped: refreshing means there's capital to bet again."""
    books = db.user_books(user)
    before = {g["event_id"] for g in picks_for(jobs.read_board()["games"], books)}
    passed = db.passed_events(con, user["id"])
    res = jobs.run_once(con, "refresh")
    if not res["ok"]:
        flash(request, f"Refresh failed: {res['message']}", "err")
        return RedirectResponse("/", 303)
    with db.tx(con):
        con.execute("DELETE FROM passes WHERE user_id=?", (user["id"],))
    after = {g["event_id"] for g in picks_for(jobs.read_board()["games"], books, pd.Timestamp.now(tz="UTC"),
                                              skip=db.bet_events(con, user["id"]))}
    new, back = len(after - before), len(after & passed)
    parts = [f"{new} new pick{'s' if new != 1 else ''}" if new else "No new picks"]
    if back:
        parts.append(f"{back} passed pick{'s' if back != 1 else ''} back on your card")
    note = "" if res.get("pulled") else " (lines were already fresh)"
    flash(request, ", ".join(parts) + "." + note)
    return RedirectResponse("/", 303)


# ---------------------------------------------------------------- history
@app.get("/history", response_class=HTMLResponse)
def history(request: Request, user=Depends(user_or_login), con=Depends(get_con)):
    b = db.bets_frame(con, user["id"]).sort_values("commence_time", ascending=False)
    now = pd.Timestamp.now(tz="UTC")
    rows = []
    for r in b.to_dict("records"):
        t = local(r["commence_time"], user["tz"])
        r["tip"], r["started"] = tip_str(t), r["commence_time"] <= now
        r["day"] = t.strftime("%a %-m/%-d")
        rows.append(r)
    done = b[b.result != "open"]
    by_book = {BOOKS.get(k, k): summary(v) for k, v in done.groupby("book")} if len(done) else {}
    last7 = summary(b[b.commence_time >= now - pd.Timedelta(days=7)]) if len(b) else None
    return render(request, "history.html", user=user, open_rows=[r for r in rows if r["result"] == "open"],
                  done_rows=[r for r in rows if r["result"] != "open"], s=summary(b) if len(b) else None,
                  last7=last7, by_book=by_book)


def _own_bet(con, user, bet_id: int):
    row = con.execute("SELECT * FROM bets WHERE id=? AND user_id=?", (bet_id, user["id"])).fetchone()
    if row is None:
        raise HTTPException(404)
    return row


@app.post("/bet/{bet_id}/delete")
def delete_bet(request: Request, bet_id: int, user=Depends(user_or_login), con=Depends(get_con)):
    row = _own_bet(con, user, bet_id)
    with db.tx(con):
        con.execute("DELETE FROM bets WHERE id=?", (row["id"],))
    flash(request, f"Removed {row['pick']} {fmt_line(row['line'])}. It's back on your card if it still qualifies.")
    return RedirectResponse("/history", 303)


@app.post("/bet/{bet_id}/edit")
def edit_bet(request: Request, bet_id: int, book: str = Form(...), line: float = Form(...), price: float = Form(...),
             stake: float = Form(...), user=Depends(user_or_login), con=Depends(get_con)):
    row = _own_bet(con, user, bet_id)
    if book not in BOOKS or stake <= 0 or -100 < price < 100:
        flash(request, "Check the book, price and stake.", "err")
        return RedirectResponse("/history", 303)
    gap = None if row["model_line"] is None else round(line - row["model_line"], 2)
    with db.tx(con):
        con.execute("UPDATE bets SET book=?, line=?, price=?, stake=?, gap_at_bet=?, result='open', pin_close=NULL, "
                    "clv=NULL, pick_margin=NULL, final=NULL, units=NULL, dollars=NULL WHERE id=?",
                    (book, line, price, stake, gap, row["id"]))
    jobs.grade_all(con, ledger.read_games(), pd.Timestamp.now(tz="UTC"), user["id"])
    flash(request, f"Updated {row['pick']}.")
    return RedirectResponse("/history", 303)


# ---------------------------------------------------------------- settings
@app.get("/settings", response_class=HTMLResponse)
def settings_page(request: Request, user=Depends(user_or_login)):
    return render(request, "settings.html", user=user, mine=set(db.user_books(user)))


@app.post("/settings")
def save_settings(request: Request, books: list[str] = Form(default=[]), unit: float = Form(...), tz: str = Form(...),
                  user=Depends(user_or_login), con=Depends(get_con)):
    books = [b for b in books if b in BOOKS]
    if not books:
        flash(request, "Pick at least one book.", "err")
        return RedirectResponse("/settings", 303)
    unit = min(max(unit, 1), 10000)
    tz = tz if tz in TZS else "America/Denver"
    with db.tx(con):
        con.execute("UPDATE users SET books=?, unit=?, tz=? WHERE id=?", (",".join(books), unit, tz, user["id"]))
    flash(request, "Saved.")
    return RedirectResponse("/", 303)


@app.post("/settings/password")
def change_password(request: Request, current: str = Form(...), new: str = Form(...),
                    user=Depends(user_or_login), con=Depends(get_con)):
    if not db.check_pw(current, user["pw_hash"]) or len(new) < 8:
        flash(request, "Current password is wrong, or the new one is under 8 characters.", "err")
        return RedirectResponse("/settings", 303)
    with db.tx(con):
        con.execute("UPDATE users SET pw_hash=? WHERE id=?", (db.hash_pw(new), user["id"]))
    flash(request, "Password changed.")
    return RedirectResponse("/settings", 303)


# ---------------------------------------------------------------- admin
@app.get("/admin", response_class=HTMLResponse)
def admin_page(request: Request, user=Depends(admin_only), con=Depends(get_con)):
    users = con.execute("SELECT * FROM users ORDER BY id").fetchall()
    allb = db.bets_frame(con)
    stats = {u["id"]: summary(allb[allb.user_id == u["id"]]) for u in users}
    invites = con.execute("SELECT i.*, u.username FROM invites i LEFT JOIN users u ON u.id=i.used_by "
                          "ORDER BY i.created_ts DESC LIMIT 30").fetchall()
    token, token_ts = db.kv_get(con, "import_token")
    token_live = token and pd.Timestamp(token_ts) > pd.Timestamp.now(tz="UTC") - IMPORT_TTL
    base = str(request.base_url).rstrip("/")
    return render(request, "admin.html", user=user, users=users, stats=stats, invites=invites, base=base,
                  runs=db.last_runs(con, 12), board=jobs.read_board(), can_pull=jobs.can_pull(),
                  token=token.split(":", 1)[1] if token_live else None)


@app.post("/admin/invite")
def make_invite(request: Request, note: str = Form(""), user=Depends(admin_only), con=Depends(get_con)):
    code = db.new_invite(con, note.strip()[:60])
    flash(request, f"Invite code {code} created. Send them {str(request.base_url).rstrip('/')}/signup?code={code}")
    return RedirectResponse("/admin", 303)


@app.post("/admin/run")
def admin_run(request: Request, user=Depends(admin_only), con=Depends(get_con)):
    res = jobs.run_once(con, "manual")
    flash(request, res["message"], "ok" if res["ok"] else "err")
    return RedirectResponse("/admin", 303)


@app.post("/admin/import-token")
def import_token(request: Request, user=Depends(admin_only), con=Depends(get_con)):
    db.kv_set(con, "import_token", f"{user['id']}:{secrets.token_urlsafe(18)}")
    return RedirectResponse("/admin", 303)


@app.post("/api/import")
async def api_import(bundle: UploadFile = File(...), x_import_token: str = Header(...), con=Depends(get_con)):
    """One-time move of the ledger (lines, games) and the admin's bet history onto the site."""
    token, ts = db.kv_get(con, "import_token")
    if not token or pd.Timestamp(ts) < pd.Timestamp.now(tz="UTC") - IMPORT_TTL:
        raise HTTPException(403, "no live import token")
    uid, tok = token.split(":", 1)
    if not secrets.compare_digest(tok, x_import_token):
        raise HTTPException(403, "bad token")
    data = await bundle.read()
    counts = {"line_days": 0, "games": 0, "bets": 0}
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        for m in tar.getmembers():
            if not m.isfile():
                continue
            f = tar.extractfile(m)
            name = m.name.removeprefix("./")
            if (mm := re.fullmatch(r"ledger/lines/(\d{4}-\d{2}-\d{2})\.csv", name)):
                ledger.import_lines_file(mm.group(1), pd.read_csv(f, dtype={"event_id": str}))
                counts["line_days"] += 1
            elif name == "ledger/games.csv":
                new = pd.read_csv(f, dtype={"event_id": str, "espn_id": str})
                old = ledger.read_games()
                games = pd.concat([new, old.astype({"start": str}) if len(old) else old], ignore_index=True)
                games = games.drop_duplicates("event_id", keep="last")
                games["start"] = pd.to_datetime(games.start, utc=True, format="ISO8601")
                ledger.write_games(games)
                counts["games"] = len(games)
            elif name == "ledger/bets.csv":
                counts["bets"] = _import_bets(con, int(uid), pd.read_csv(f, dtype={"event_id": str}))
    db.kv_set(con, "import_token", None)
    return JSONResponse(counts)


def _import_bets(con, user_id: int, b: pd.DataFrame) -> int:
    have = {(r["event_id"], r["pick"], r["line"], r["book"])
            for r in con.execute("SELECT event_id, pick, line, book FROM bets WHERE user_id=?", (user_id,))}
    n = 0
    for r in b.to_dict("records"):
        if (r["event_id"], r["pick"], r["line"], r["book"]) in have:
            continue
        r["bonus_bet"] = 1 if str(r.get("bonus_bet")) == "True" else 0
        for c in ["placed_ts", "commence_time"]:
            r[c] = pd.Timestamp(r[c]).tz_convert("UTC").isoformat() if pd.Timestamp(r[c]).tzinfo else \
                pd.Timestamp(r[c]).tz_localize("UTC").isoformat()
        db.add_bet(con, user_id, {k: v for k, v in r.items() if k in db.BET_COLS})
        n += 1
    return n


@app.get("/healthz")
def healthz():
    return {"ok": True, "board": jobs.read_board().get("generated")}
