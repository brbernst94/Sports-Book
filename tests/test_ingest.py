import pandas as pd

from cbb.ingest.odds_api import flatten_snapshot, historical_cost
from cbb.ingest.sbr import parse_line, split_spread_total


def test_parse_line_variants():
    assert parse_line("NL") is None
    assert parse_line("pk") == 0.0
    assert parse_line("PK") == 0.0
    assert parse_line("pk-111") == 0.0
    assert parse_line("9.5-109") == 9.5
    assert parse_line(143.5) == 143.5
    assert parse_line(float("nan")) is None


def test_split_spread_total_home_favorite():
    # Oakland @ Xavier: total on visitor row, 16 on Xavier row
    assert split_spread_total(143.5, 16) == (-16, 143.5)


def test_split_spread_total_away_favorite():
    assert split_spread_total(6.5, 139.5) == (6.5, 139.5)


def test_split_spread_total_one_missing():
    assert split_spread_total("NL", 20) == (-20, None)
    assert split_spread_total("NL", 134) == (None, 134)
    assert split_spread_total("pk", 140) == (0.0, 140)


def test_historical_cost():
    assert historical_cost(["spreads"], ["pinnacle"]) == 10
    assert historical_cost(["spreads", "totals"], ["b"] * 10) == 20
    assert historical_cost(["spreads", "totals"], ["b"] * 11) == 40


def test_flatten_snapshot():
    snap = {
        "timestamp": "2025-01-10T23:55:00Z",
        "data": [
            {
                "id": "e1",
                "commence_time": "2025-01-11T00:00:00Z",
                "home_team": "Duke Blue Devils",
                "away_team": "Gonzaga Bulldogs",
                "bookmakers": [
                    {
                        "key": "pinnacle",
                        "last_update": "2025-01-10T23:54:00Z",
                        "markets": [
                            {
                                "key": "spreads",
                                "outcomes": [
                                    {"name": "Duke Blue Devils", "price": -105, "point": 8.0},
                                    {"name": "Gonzaga Bulldogs", "price": -105, "point": -8.0},
                                ],
                            }
                        ],
                    }
                ],
            }
        ],
    }
    df = flatten_snapshot(snap)
    assert len(df) == 2
    assert set(df.point) == {8.0, -8.0}
    assert df.snapshot_ts.iloc[0] == pd.Timestamp("2025-01-10T23:55:00Z")
