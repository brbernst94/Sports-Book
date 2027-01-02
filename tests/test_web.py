import importlib
import json
import re

import pandas as pd
import pytest

from cbb.live import ledger
from cbb.live.card import picks_for
from cbb.live.grading import grade_bets, summary

NOW = pd.Timestamp("2026-12-15T12:00:00Z")


def _game(eid, books, model=3.5, tip="2026-12-16T00:00:00Z", moved=0.0):
    return {"event_id": eid, "commence_time": tip, "home_team": f"H{eid}", "away_team": f"A{eid}",
            "pick": f"A{eid}", "opp": f"H{eid}", "pick_side": "away", "neutral": False,
            "model": model, "down_to": model + 2.5, "moved_against": moved,
            "books": {b: {"line": l, "price": p} for b, (l, p) in books.items()}}


# ---------------------------------------------------------------- card rules
def test_picks_sizes_and_best_book():
    board = [_game("a", {"fanduel": (7.0, -110), "williamhill_us": (6.5, -105), "draftkings": (8.0, -110)})]
    (p,) = picks_for(board, ["fanduel", "williamhill_us"], NOW)
    assert p["best_book"] == "fanduel" and p["line"] == 7.0 and p["units"] == 2
    assert p["eligible"] == ["fanduel", "williamhill_us"]  # both at or past down_to (6.0)
    assert set(p["mine"]) == {"fanduel", "williamhill_us"}  # DraftKings isn't theirs


def test_picks_rules():
    board = [
        _game("juice", {"fanduel": (7.0, -125)}),                  # worse than -120: no bet
        _game("small", {"fanduel": (5.5, -110)}),                  # gap 2.0: no bet
        _game("one", {"fanduel": (6.0, -110)}),                    # gap 2.5: 1u
        _game("big", {"fanduel": (11.0, -110)}),                   # gap 7.5: 1u with a flag
        _game("dog", {"fanduel": (21.0, -110)}, model=17.0),       # 20+ dog in December: skipped
        _game("moved", {"fanduel": (7.0, -110)}, moved=2.0),       # flagged, still a pick
        _game("old", {"fanduel": (7.0, -110)}, tip="2026-12-15T11:00:00Z"),  # already tipped
    ]
    got = {p["event_id"]: p for p in picks_for(board, ["fanduel"], NOW)}
    assert set(got) == {"one", "big", "moved"}
    assert got["one"]["units"] == 1
    assert got["big"]["units"] == 1 and "Big gap" in got["big"]["flags"][0]
    assert got["moved"]["units"] == 2 and "moved 2.0" in got["moved"]["flags"][0]
    assert picks_for(board, ["fanduel"], NOW, skip={"one", "big", "moved"}) == []


# ---------------------------------------------------------------- grading
def test_grade_bets_and_summary():
    tip = pd.Timestamp("2026-12-14T00:00:00Z")
    bets = pd.DataFrame({
        "event_id": ["e1", "e1", "e2", "e3"], "commence_time": [tip] * 4,
        "home_team": ["H", "H", "X", "Y"], "away_team": ["A", "A", "Z", "W"],
        "pick": ["A", "H", "X", "Y"], "pick_side": ["away", "home", "home", "home"],
        "line": [7.5, -7.5, -3.0, -2.0], "price": [-110.0, 120.0, -110.0, -110.0], "stake": [22.0, 10.0, 10.0, 10.0],
        "bonus_bet": [0, 0, 0, 0], "result": ["open"] * 4})
    games = pd.DataFrame({"event_id": ["e1", "e2", "e3"], "completed": [True, True, False],
                          "home_score": [80, 70, None], "away_score": [75, 67, None]})
    lines = pd.DataFrame({"event_id": ["e1"], "book": ["pinnacle"], "home_team": ["H"], "away_team": ["A"],
                          "last_spread": [-6.0], "commence_time": [tip], "last_ts": [tip - pd.Timedelta(hours=1)]})
    g = grade_bets(bets, games, lines, NOW).set_index("pick")
    assert g.loc["A", "result"] == "win" and g.loc["A", "dollars"] == pytest.approx(20.0)  # lost by 5, +7.5
    assert g.loc["A", "clv"] == pytest.approx(1.5)  # 7.5 vs close +6
    assert g.loc["H", "result"] == "loss" and g.loc["H", "dollars"] == -10.0
    assert g.loc["X", "result"] == "push" and g.loc["X", "dollars"] == 0.0
    assert g.loc["Y", "result"] == "open"  # not final yet
    s = summary(g.reset_index())
    assert (s["w"], s["l"], s["p"], s["open"]) == (1, 1, 1, 1) and s["net"] == pytest.approx(10.0)


# ---------------------------------------------------------------- website
@pytest.fixture
def site(tmp_path, monkeypatch):
    monkeypatch.setenv("CBB_SCHEDULER", "0")
    monkeypatch.setenv("SETUP_CODE", "founder-code")
    monkeypatch.setenv("SESSION_SECRET", "test-secret")
    from cbb.web import db, jobs
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "app.db")
    monkeypatch.setattr(jobs, "BOARD_PATH", tmp_path / "board.json")
    monkeypatch.setattr(ledger, "LINES_DIR", tmp_path / "lines")
    monkeypatch.setattr(ledger, "GAMES", tmp_path / "games.csv")
    soon = (pd.Timestamp.now(tz="UTC") + pd.Timedelta(hours=6)).isoformat()
    board = [_game("fd1", {"fanduel": (7.0, -110), "williamhill_us": (6.5, -110)}, tip=soon),
             _game("dk1", {"draftkings": (4.0, -110)}, model=1.0, tip=soon)]
    (tmp_path / "board.json").write_text(json.dumps({"generated": pd.Timestamp.now(tz="UTC").isoformat(),
                                                     "games": board, "n_games": 100, "hca": 3.4}))
    from fastapi.testclient import TestClient
    from cbb.web import app as appmod
    appmod = importlib.reload(appmod)
    with TestClient(appmod.app) as c:
        yield c


def _cards(html):
    return re.findall(r'<div class="pick">(\S+)', html)


def test_site_per_user_cards_and_history(site):
    c = site
    assert c.get("/").url.path == "/login"
    r = c.post("/signup", data={"code": "wrong", "username": "brian", "password": "password1"})
    assert "isn&#39;t valid" in r.text
    r = c.post("/signup", data={"code": "founder-code", "username": "brian", "password": "password1",
                                "books": ["fanduel", "williamhill_us"]})
    assert _cards(r.text) == ["Afd1"]  # DraftKings-only game isn't on a FanDuel/Caesars card

    r = c.post("/bet", data={"event_id": "fd1", "book": "williamhill_us", "line": "6.5", "price": "-110", "stake": "20"})
    assert "Added Afd1 +6.5" in r.text and _cards(r.text) == []  # off the card...
    h = c.get("/history").text
    assert "Afd1 +6.5" in h and "Caesars" in h  # ...and into history

    code = re.search(r"Invite code (\S+) created", c.post("/admin/invite", data={"note": "Mike"}).text).group(1)
    c.post("/logout")
    r = c.post("/signup", data={"code": code, "username": "mike", "password": "password2", "books": ["draftkings"]})
    assert _cards(r.text) == ["Adk1"]
    assert "No bets yet" in c.get("/history").text  # Brian's bet isn't in Mike's history
    assert c.get("/admin").status_code == 403
    r = c.post("/pass", data={"event_id": "dk1"})
    assert _cards(r.text) == [] and "Passed (1)" in r.text
    assert _cards(c.post("/unpass", data={"event_id": "dk1"}).text) == ["Adk1"]

    c.post("/logout")
    r = c.post("/signup", data={"code": code, "username": "mike2", "password": "password2"})
    assert "isn&#39;t valid" in r.text  # an invite works once


def test_site_edit_and_delete_bet(site):
    c = site
    c.post("/signup", data={"code": "founder-code", "username": "brian", "password": "password1", "books": ["fanduel"]})
    c.post("/bet", data={"event_id": "fd1", "book": "fanduel", "line": "7", "price": "-110", "stake": "20"})
    bid = re.search(r'/bet/(\d+)/edit', c.get("/history").text).group(1)
    c.post(f"/bet/{bid}/edit", data={"book": "fanduel", "line": "6.5", "price": "-115", "stake": "10"})
    assert "Afd1 +6.5" in c.get("/history").text
    c.post(f"/bet/{bid}/delete")
    assert _cards(c.get("/").text) == ["Afd1"]  # back on the card


def test_scores_fallback_marks_finals(tmp_path, monkeypatch):
    from cbb.web import jobs
    monkeypatch.setattr(ledger, "GAMES", tmp_path / "games.csv")
    now = pd.Timestamp("2026-12-15T12:00:00Z")
    tip = now - pd.Timedelta(hours=5)
    lines = pd.DataFrame({"event_id": ["e1", "e2"], "commence_time": [tip, tip], "home_team": ["H", "X"],
                          "away_team": ["A", "Y"], "last_ts": [tip, tip]})

    class FakeAPI:
        calls = 0

        def scores(self, days_from=3):
            FakeAPI.calls += 1
            return [{"id": "e1", "commence_time": tip.isoformat(), "completed": True, "home_team": "A",
                     "away_team": "H", "scores": [{"name": "H", "score": "70"}, {"name": "A", "score": "64"}]},
                    {"id": "e2", "commence_time": tip.isoformat(), "completed": False, "home_team": "X",
                     "away_team": "Y", "scores": None}]

    games, n = jobs.scores_fallback(FakeAPI(), lines, now)
    g = games.set_index("event_id")
    assert n == 1 and bool(g.loc["e1", "completed"]) and "e2" not in g.index
    assert (g.loc["e1", "home_score"], g.loc["e1", "away_score"]) == (70, 64)  # oriented to our home team
    assert not bool(g.loc["e1", "neutral"])
    jobs.scores_fallback(FakeAPI(), lines.iloc[:1], now)
    assert FakeAPI.calls == 1  # nothing left to finish: no credits spent


def test_refresh_brings_back_passed_picks(site, monkeypatch):
    from cbb.web import jobs
    monkeypatch.setattr(jobs, "run_once", lambda con, kind, **kw: {"ok": True, "message": "", "pulled": False})
    c = site
    c.post("/signup", data={"code": "founder-code", "username": "brian", "password": "password1", "books": ["fanduel"]})
    assert _cards(c.post("/pass", data={"event_id": "fd1"}).text) == []
    r = c.post("/refresh")
    assert _cards(r.text) == ["Afd1"] and "1 passed pick back" in r.text


def test_cards_ranked_by_edge(site, tmp_path):
    from cbb.web import jobs
    soon = (pd.Timestamp.now(tz="UTC") + pd.Timedelta(hours=3)).isoformat()
    later = (pd.Timestamp.now(tz="UTC") + pd.Timedelta(hours=4)).isoformat()
    board = [_game("small", {"fanduel": (6.0, -110)}, tip=soon),   # edge 2.5, tips first
             _game("large", {"fanduel": (9.0, -110)}, tip=later)]  # edge 5.5
    jobs.BOARD_PATH.write_text(json.dumps({"generated": soon, "games": board, "n_games": 100, "hca": 3.4}))
    c = site
    r = c.post("/signup", data={"code": "founder-code", "username": "brian", "password": "password1", "books": ["fanduel"]})
    # same local day unless the 3-4h window crosses midnight in Mountain time
    if pd.Timestamp(soon).tz_convert("America/Denver").date() == pd.Timestamp(later).tz_convert("America/Denver").date():
        assert _cards(r.text) == ["Alarge", "Asmall"]
