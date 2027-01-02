"""Hourly paper-trading run.

    python -m cbb.live.run                 # pull lines, update games, make + grade picks, write report
    python -m cbb.live.run --no-pull       # everything except the paid odds pull
    python -m cbb.live.run --seed 2026-11-02 2026-12-08   # backfill season-to-date closes (historical API)

Pick rule (v1.1, validated on 2008-21 archive and 2025-26 out of sample):
bet the spread toward our rating when the best available line is 2.5+ points off
our number (and no more than 8, which usually means news we don't have).
One pick per game, logged the first time it qualifies, at the best book.
"""
from __future__ import annotations

import argparse
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from cbb.ingest import espn
from cbb.ingest.match import match_events
from cbb.ingest.odds_api import DEFAULT_BOOKS, OddsAPI, flatten, flatten_snapshot
from cbb.ingest.odds_lines import spreads_home_side
from cbb.live import ledger
from cbb.live.model import fit, pinnacle_closes
from cbb.paths import HOME

SEASON_START = "2026-11-02"
ET = ZoneInfo("America/New_York")
MIN_GAP, MAX_GAP = 2.5, 8.0  # 2-2.5 gaps hit 52.3% on 2025-26 (analysis/gap_buckets.py): below break-even
PICK_HORIZON_HOURS = 48
# Books we can bet at: FanDuel, Caesars (williamhill_us) and Fanatics. The live pull swaps lowvig (a
# near-copy of BetOnline) for Fanatics so it stays at 10 books = 1 credit per pull.
USER_BOOKS = ["fanduel", "williamhill_us", "fanatics"]
LIVE_BOOKS = [b for b in DEFAULT_BOOKS if b != "lowvig"] + ["fanatics"]
MAX_JUICE = -120  # ignore heavily juiced lines (e.g. -3.5 at -152): the extra half point isn't free
MIN_HOURS_BEFORE_TIP = 3
# Flag (don't skip) picks where the market has moved this far away from our side since the earliest posted lines.
# Backtest at pick time on 2025-26 (analysis/adverse_open_def.py): those picks still won ~60%, so skipping cost us.
ADVERSE_MOVE = 1.5
OPEN_WINDOW_DAYS = 5  # openers = lines first posted within this many days of tip (Caesars posts marquee games weeks early)
# Nov-Dec: skip taking 20+ points. Thin early ratings flatter bad teams; 2025-26 Nov-Dec 52.8% (n=142) vs 66.7% Jan-Mar.
BIG_DOG_POINTS, BIG_DOG_MONTHS = 20.0, (11, 12)
CONF_NAMES = {
    "1": "America East", "2": "ACC", "3": "Atlantic 10", "4": "Big East", "5": "Big Sky", "6": "Big South",
    "7": "Big Ten", "8": "Big 12", "9": "Big West", "10": "CAA", "11": "C-USA", "12": "Ivy", "13": "MAAC",
    "14": "MAC", "16": "MEAC", "18": "Missouri Valley", "19": "NEC", "20": "Ohio Valley", "21": "Pac-12",
    "22": "Patriot", "23": "SEC", "24": "SoCon", "25": "Southland", "26": "SWAC", "27": "Sun Belt",
    "29": "WCC", "30": "WAC/UAC", "44": "Mountain West", "45": "Horizon", "46": "ASUN", "49": "Summit",
    "62": "American",
}
REPORT = HOME / "reports" / "Paper trading.md"


# ---------------------------------------------------------------- lines
def pull_live(api: OddsAPI, now: datetime) -> pd.DataFrame:
    events = api.current_odds(markets=("spreads",), bookmakers=LIVE_BOOKS)
    long = flatten(events, now.strftime("%Y-%m-%dT%H:%M:%SZ"))
    if long.empty:
        return pd.DataFrame()
    snap = spreads_home_side(long)
    ledger.update_lines(snap)
    print(f"pulled {snap.event_id.nunique()} games / {len(snap)} lines; credits left {api.credits_remaining}")
    return snap


def seed(api: OddsAPI, start: date, end: date) -> None:
    """Season-to-date closes from the historical API, 4 snapshots per day."""
    times = [time(11, 55), time(14, 55), time(18, 55), time(20, 55)]
    d = start
    while d <= end:
        for t in times:
            when = datetime.combine(d, t, tzinfo=ET)
            snap = flatten_snapshot(api.historical_snapshot(when, markets=("spreads",)))
            if len(snap):
                ledger.update_lines(spreads_home_side(snap))
        print(f"seeded {d}; credits left {api.credits_remaining}", flush=True)
        d += timedelta(days=1)


# ---------------------------------------------------------------- games (ESPN)
def update_games(days: list[date]) -> pd.DataFrame:
    games = ledger.read_games()
    lines = ledger.read_lines(since=min(days).isoformat())
    ev = lines.drop_duplicates("event_id")[["event_id", "commence_time", "home_team", "away_team"]]
    ev = ev[ev.commence_time.dt.tz_convert(ET).dt.date.isin(days)]
    if ev.empty:
        return games
    frames = [espn.flatten(espn.day_games(d, use_cache=True)) for d in days]
    e = pd.concat([f for f in frames if len(f)], ignore_index=True).drop_duplicates("espn_id")
    if e.empty:
        return games
    m = match_events(ev, e)
    if m.empty:
        return games
    x = m.merge(e, on="espn_id")
    sw = x.swapped.astype(bool)
    new = pd.DataFrame({
        "event_id": x.event_id, "espn_id": x.espn_id, "swapped": sw, "start": x.start,
        "neutral": x.neutral.astype(bool), "completed": x.completed.astype(bool),
        "home_conf_id": np.where(sw, x.away_conf_id, x.home_conf_id),
        "away_conf_id": np.where(sw, x.home_conf_id, x.away_conf_id),
        "home_score": np.where(sw, x.away_score, x.home_score),
        "away_score": np.where(sw, x.home_score, x.away_score),
    })
    new["conf"] = [CONF_NAMES.get(str(h), str(h)) if str(h) == str(a) else "Non-conf"
                   for h, a in zip(new.home_conf_id, new.away_conf_id)]
    if len(games):
        games = games[~games.event_id.isin(new.event_id)]
    games = pd.concat([games, new], ignore_index=True)
    ledger.write_games(games)
    return games


# ---------------------------------------------------------------- picks
def make_picks(snap: pd.DataFrame, games: pd.DataFrame, now: datetime) -> int:
    lines = ledger.read_lines(since=SEASON_START)
    ratings = fit(pinnacle_closes(lines, games), pd.Timestamp(now))
    if ratings is None:
        print("not enough games for ratings yet")
        return 0
    print(f"ratings: {ratings.n_games} games, HCA {ratings.hca:.2f}")
    if snap.empty:
        return 0
    s = snap[(snap.commence_time > now + timedelta(hours=MIN_HOURS_BEFORE_TIP))
             & (snap.commence_time <= now + timedelta(hours=PICK_HORIZON_HOURS))].copy()
    gi = games.set_index("event_id") if len(games) else pd.DataFrame()
    s["neutral"] = s.event_id.map(gi.neutral).fillna(False).astype(bool) if len(gi) else False
    s["conf"] = s.event_id.map(gi.conf) if len(gi) else None
    s["pred"] = [ratings.home_margin(h, a, n) for h, a, n in zip(s.home_team, s.away_team, s.neutral)]
    s = s.dropna(subset=["pred", "home_spread"])
    our_price = np.where(s.pred + s.home_spread > 0, s.home_price, s.away_price)
    s = s[pd.Series(our_price, index=s.index).fillna(-110) >= MAX_JUICE]
    s["gap"] = s.pred + s.home_spread           # + means we like home vs this line
    s["side"] = np.sign(s.gap)
    s["value"] = s.home_spread * s.side          # higher = better number for our side
    # where each game opened: median of the earliest-posted lines (later books may post after news)
    # (ignore lines posted weeks ahead, e.g. Caesars' preseason marquee games)
    recent = lines[lines.first_ts >= lines.commence_time - pd.Timedelta(days=OPEN_WINDOW_DAYS)]
    earliest = recent[recent.first_ts == recent.groupby("event_id").first_ts.transform("min")]
    opened = earliest.groupby("event_id").first_spread.median()
    picks = ledger.read_picks()
    done = set(picks.event_id) if len(picks) else set()
    pin = s[s.book == "pinnacle"].set_index("event_id").home_spread
    new = []
    for eid, grp in s.groupby("event_id"):
        if eid in done:
            continue
        # side is decided by consensus of books; take the best number on that side
        side = np.sign(grp.gap.median())
        g2 = grp[grp.side == side].sort_values("value", ascending=False)
        if g2.empty:
            continue
        b = g2.iloc[0]
        if not (MIN_GAP <= abs(b.gap) <= MAX_GAP):
            continue
        team_pts = b.home_spread * side  # points our side gets (+) or lays (-)
        if team_pts >= BIG_DOG_POINTS and b.commence_time.tz_convert(ET).month in BIG_DOG_MONTHS:
            continue
        # moved toward the other side since open (home spread up = market likes away more)
        moved_against = (grp.home_spread.median() - opened.get(eid, grp.home_spread.median())) * side
        if moved_against >= ADVERSE_MOVE:
            print(f"flag {b.away_team} @ {b.home_team}: market moved {moved_against:.1f} pts away from our side since open")
        home = side > 0
        team_line = b.home_spread if home else -b.home_spread
        new.append({
            "event_id": eid, "created_ts": pd.Timestamp(now), "commence_time": b.commence_time,
            "et_date": b.commence_time.tz_convert(ET).strftime("%Y-%m-%d"),
            "home_team": b.home_team, "away_team": b.away_team, "conf": b.conf,
            "neutral": bool(b.neutral), "pick": b.home_team if home else b.away_team,
            "pick_side": "home" if home else "away", "book": b.book, "line": team_line,
            "price": b.home_price if home else b.away_price,
            "model_line": -b.pred if home else b.pred, "gap": round(abs(b.gap), 2),
            "pin_line_at_pick": (pin.get(eid) if home else -pin.get(eid)) if eid in pin.index else np.nan,
            "hours_before_tip": round((b.commence_time - pd.Timestamp(now)).total_seconds() / 3600, 1),
            "mkt_move_against": round(float(moved_against), 2),
            "pin_close": np.nan, "clv": np.nan, "pick_margin": np.nan, "result": "open", "units": np.nan,
        })
    if new:
        picks = pd.concat([picks, pd.DataFrame(new)], ignore_index=True) if len(picks) else pd.DataFrame(new)
        ledger.write_picks(picks)
    print(f"new picks: {len(new)}")
    return len(new)


def grade(games: pd.DataFrame, now: datetime) -> None:
    picks = ledger.read_picks()
    if picks.empty:
        return
    lines = ledger.read_lines(since=SEASON_START)
    closes = pinnacle_closes(lines).set_index("event_id").close
    gi = games.set_index("event_id") if len(games) else pd.DataFrame()
    for i, p in picks[picks.result == "open"].iterrows():
        if p.commence_time > pd.Timestamp(now):
            continue
        home = p.pick_side == "home"
        if p.event_id in closes.index:
            close = closes[p.event_id] if home else -closes[p.event_id]
            picks.loc[i, "pin_close"] = close
            picks.loc[i, "clv"] = p.line - close
        if len(gi) and p.event_id in gi.index and bool(gi.loc[p.event_id, "completed"]):
            gm = gi.loc[p.event_id]
            margin = gm.home_score - gm.away_score
            m = margin if home else -margin
            r = np.sign(m + p.line)
            picks.loc[i, "pick_margin"] = m
            picks.loc[i, "result"] = {1: "win", -1: "loss", 0: "push"}[int(r)]
            price = p.price if pd.notna(p.price) else -110
            win_units = price / 100 if price > 0 else 100 / abs(price)
            picks.loc[i, "units"] = win_units if r > 0 else (-1.0 if r < 0 else 0.0)
    ledger.write_picks(picks)


# ---------------------------------------------------------------- report
def _summary(df: pd.DataFrame) -> dict:
    d = df[df.result.isin(["win", "loss", "push"])]
    w, l, pu = (d.result == "win").sum(), (d.result == "loss").sum(), (d.result == "push").sum()
    n = w + l
    return {"record": f"{w}-{l}-{pu}", "win%": f"{100 * w / n:.1f}%" if n else "-",
            "units": f"{d.units.sum():+.2f}", "roi": f"{100 * d.units.sum() / max(1, len(d)):+.1f}%",
            "avg CLV": f"{df.clv.mean():+.2f}" if df.clv.notna().any() else "-",
            "beat close": f"{100 * (df.clv > 0).mean():.0f}%" if df.clv.notna().any() else "-"}


def write_report(now: datetime) -> None:
    picks = ledger.read_picks()
    lines = [f"# Paper trading: college basketball spreads (v1 model)\n",
             f"Updated {pd.Timestamp(now).tz_convert(ET):%Y-%m-%d %H:%M} ET. Flat 1 unit per pick at the logged price. "
             f"CLV = points gained vs Pinnacle's closing line.\n"]
    if picks.empty:
        lines.append("No picks yet.\n")
    else:
        picks["group"] = np.where(picks.conf.isin(["SWAC", "NEC", "MEAC"]), picks.conf, "Other")
        picks["tier"] = np.where(picks.gap >= 4, "gap 4+", "gap 2-4")
        rows = [{"slice": "All picks", **_summary(picks)}]
        rows += [{"slice": f"{k}", **_summary(v)} for k, v in picks.groupby("group")]
        rows += [{"slice": f"{k}", **_summary(v)} for k, v in picks.groupby("tier")]
        rows += [{"slice": f"Month {k}", **_summary(v)} for k, v in picks.groupby(picks.et_date.str[:7])]
        lines.append(pd.DataFrame(rows).to_markdown(index=False) + "\n")
        op = picks[picks.result == "open"].sort_values("commence_time")
        if len(op):
            lines.append("\n## Open picks\n")
            lines.append(op[["et_date", "away_team", "home_team", "conf", "pick", "line", "book", "price", "model_line", "gap"]]
                         .to_markdown(index=False) + "\n")
        done = picks[picks.result != "open"].sort_values("commence_time", ascending=False).head(30)
        if len(done):
            lines.append("\n## Last 30 graded\n")
            lines.append(done[["et_date", "pick", "line", "book", "pin_close", "clv", "pick_margin", "result"]]
                         .to_markdown(index=False) + "\n")
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines))


# ---------------------------------------------------------------- main
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-pull", action="store_true")
    ap.add_argument("--seed", nargs=2, type=date.fromisoformat)
    args = ap.parse_args()
    now = datetime.now(timezone.utc).replace(microsecond=0)
    api = OddsAPI(min_credits_left=200)
    if args.seed:
        api.sports()
        seed(api, *args.seed)
        days = [args.seed[0] + timedelta(days=i) for i in range((args.seed[1] - args.seed[0]).days + 1)]
        for i in range(0, len(days), 7):
            update_games(days[i:i + 7])
        return
    snap = pd.DataFrame() if args.no_pull else pull_live(api, now)
    today = now.astimezone(ET).date()
    games = update_games([today + timedelta(days=k) for k in (-2, -1, 0, 1, 2)])
    make_picks(snap, games, now)
    grade(games, now)
    write_report(now)


if __name__ == "__main__":
    main()
