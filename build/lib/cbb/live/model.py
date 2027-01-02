"""Team ratings from Pinnacle closing spreads (the validated v1 model).

Each closing line is an equation: home_rating - away_rating + HCA = home margin
the market expects (= -closing spread). Solve for every team at once with a
ridge regression; a game 40 days old counts half as much. Only games that have
already started are used, so a rating never sees the future.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.linear_model import Ridge

HALF_LIFE_DAYS = 40
ALPHA = 0.1  # tuned on 2008-21 archive; confirmed on 2025-26 (see reports)
MIN_GAMES = 300
CLOSE_MAX_HOURS = 6  # a 'close' must be a Pinnacle line seen within 6h of tip


@dataclass
class Ratings:
    team: pd.Series   # points vs an average D-I team, neutral floor
    hca: float
    n_games: int
    as_of: pd.Timestamp

    def home_margin(self, home: str, away: str, neutral: bool = False) -> float:
        if home not in self.team.index or away not in self.team.index:
            return float("nan")
        return float(self.team[home] - self.team[away] + (0.0 if neutral else self.hca))


def pinnacle_closes(lines: pd.DataFrame, games: pd.DataFrame | None = None) -> pd.DataFrame:
    p = lines[(lines.book == "pinnacle") & lines.last_spread.notna()].copy()
    p = p[(p.commence_time - p.last_ts) <= pd.Timedelta(hours=CLOSE_MAX_HOURS)]
    p = p.rename(columns={"last_spread": "close"})[["event_id", "commence_time", "home_team", "away_team", "close"]]
    p["neutral"] = False
    if games is not None and len(games):
        nmap = games.dropna(subset=["event_id"]).set_index("event_id").neutral.astype(bool)
        p["neutral"] = p.event_id.map(nmap).fillna(False).astype(bool)
    return p.drop_duplicates("event_id")


def fit(closes: pd.DataFrame, as_of: pd.Timestamp) -> Ratings | None:
    c = closes[closes.commence_time < as_of]
    if len(c) < MIN_GAMES:
        return None
    teams = pd.Index(sorted(set(c.home_team) | set(c.away_team)))
    n, k = len(c), len(teams)
    X = sparse.csr_matrix(
        (np.column_stack([np.ones(n), -np.ones(n), (~c.neutral.values).astype(float)]).ravel(),
         (np.repeat(np.arange(n), 3),
          np.column_stack([teams.get_indexer(c.home_team), teams.get_indexer(c.away_team), np.full(n, k)]).ravel())),
        shape=(n, k + 1))
    age_days = (as_of - c.commence_time).dt.total_seconds().values / 86400
    w = 0.5 ** (age_days / HALF_LIFE_DAYS)
    m = Ridge(alpha=ALPHA, fit_intercept=False).fit(X, -c.close.values, sample_weight=w)
    return Ratings(pd.Series(m.coef_[:-1], index=teams), float(m.coef_[-1]), n, as_of)
