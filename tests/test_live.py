import pandas as pd
import pytest

from cbb.live import ledger


@pytest.fixture
def tmp_ledger(tmp_path, monkeypatch):
    monkeypatch.setattr(ledger, "LINES_DIR", tmp_path / "lines")
    return tmp_path


def _snap(ts, spread, commence="2026-12-10T00:00:00Z", book="pinnacle"):
    return pd.DataFrame({
        "snapshot_ts": [pd.Timestamp(ts)], "event_id": ["e1"], "book": [book],
        "commence_time": [pd.Timestamp(commence)], "home_team": ["A"], "away_team": ["B"],
        "home_spread": [spread], "home_price": [-110.0], "away_price": [-110.0],
    })


def test_update_lines_keeps_first_and_latest(tmp_ledger):
    ledger.update_lines(_snap("2026-12-09T15:00:00Z", -3.0))
    ledger.update_lines(_snap("2026-12-09T20:00:00Z", -4.5))
    ledger.update_lines(_snap("2026-12-09T18:00:00Z", -9.0))  # out-of-order older pull must not win
    lines = ledger.read_lines()
    row = lines.iloc[0]
    assert row.first_spread == -3.0 and row.last_spread == -4.5 and row.n_seen == 3


def test_update_lines_follows_home_flip(tmp_ledger):
    ledger.update_lines(_snap("2026-12-09T15:00:00Z", -2.5).assign(home_price=-105.0, away_price=-115.0))
    flipped = _snap("2026-12-09T20:00:00Z", 3.5).assign(home_team="B", away_team="A")  # feed now lists B at home
    ledger.update_lines(flipped)
    row = ledger.read_lines().iloc[0]
    assert (row.home_team, row.away_team) == ("B", "A")
    assert row.first_spread == 2.5 and row.last_spread == 3.5  # both in B-home terms
    assert (row.first_home_price, row.first_away_price) == (-115.0, -105.0)


def test_update_lines_ignores_in_play(tmp_ledger):
    ledger.update_lines(_snap("2026-12-10T01:00:00Z", -20.0))  # after tip: live line
    assert ledger.read_lines().empty


def test_ratings_fit_recovers_order():
    import numpy as np
    from cbb.live.model import fit
    rng = np.random.default_rng(0)
    teams = [f"T{i}" for i in range(30)]
    true = dict(zip(teams, np.linspace(-15, 15, 30)))
    rows = []
    for k in range(600):
        h, a = rng.choice(teams, 2, replace=False)
        rows.append({"event_id": str(k), "commence_time": pd.Timestamp("2026-12-01", tz="UTC") + pd.Timedelta(hours=k),
                     "home_team": h, "away_team": a, "neutral": False, "close": -(true[h] - true[a] + 3.0)})
    r = fit(pd.DataFrame(rows), pd.Timestamp("2027-01-15", tz="UTC"))
    assert r.team.idxmax() == "T29" and r.team.idxmin() == "T0"
    assert 2.5 < r.hca < 3.5
