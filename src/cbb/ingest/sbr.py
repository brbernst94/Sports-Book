"""Historical NCAAB odds from the free sportsbookreviewsonline.com archive.

Covers 2007-08 through 2020-21 (the archive is frozen). Each season file has
two rows per game (visitor then home, or two "N" rows for neutral sites). The
Open/Close columns mix spreads and totals: in each pair, the larger number is
the total and the smaller is the spread, listed on the favorite's row.

Output is one row per game, spreads from the home team's perspective
(negative = home favored), matching the usual sportsbook convention.
"""

from __future__ import annotations

import time
from pathlib import Path

import pandas as pd
import requests

from cbb.paths import RAW_DIR, PROCESSED_DIR

BASE_URL = (
    "https://www.sportsbookreviewsonline.com/wp-content/uploads/"
    "sportsbookreviewsonline_com_737/ncaa-basketball-{start}-{end2}.xlsx"
)
FIRST_SEASON_START = 2007
LAST_SEASON_START = 2020
# The site serves 404 to non-browser user agents.
_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/130.0 Safari/537.36"
    )
}

SBR_RAW = RAW_DIR / "sbr"

# Only used when one side of the pair has no number: spreads above this
# are implausible, totals below it are implausible.
_SPREAD_TOTAL_CUTOFF = 70.0


# Same team, different spellings across seasons. Keeps ratings from splitting.
TEAM_ALIASES = {
    "IndianaU": "Indiana",
    "MinnesotaU": "Minnesota",
    "MichiganSt.": "MichiganState",
    "OhioSt.": "OhioState",
    "IllinoisSt.": "IllinoisState",
    "NCCharlotte": "CharlotteU",
    "Charlotte": "CharlotteU",
    "NorthernColorado": "No.Colorado",
    "SouthDakotaSt": "SouthDakotaState",
    "MississippiState": "MississippiSt",
    "TennesseeSt.": "TennesseeState",
    # Small-conference (SWAC / MEAC / NEC) variants
    "AlabamaAM": "AlabamaA&M",
    "CentralConnecticut": "CentralConn",
    "ChicagoState": "ChicagoSt",
    "ChicagoSt.": "ChicagoSt",
    "CoppinSt.": "CoppinState",
    "FairleighDickinson": "FairDickinson",
    "FloridaAM": "FloridaA&M",
    "JacksonSt.": "JacksonState",
    "LiuBrooklyn": "LongIsland",
    "mdeasternshore": "MDEasternShore",
    "MississippiValleyState": "MissValleySt",
    "morganstate": "MorganState",
    "NorfolkState": "NorfolkSt",
    "NorthCarolinaAT": "N.CarolinaA&T",
    "N.CarolinaAT": "N.CarolinaA&T",
    "PrairieViewAM": "PrairieViewA&M",
    "SouthCarolinaState": "SoCarolinaSt",
    "socarolinast": "SoCarolinaSt",
}

# ESPN team location -> canonical archive name (for conference lookups).
ESPN_TO_SBR = {
    "Alabama A&M": "AlabamaA&M", "Alabama State": "AlabamaState", "Alcorn State": "AlcornState",
    "Arkansas-Pine Bluff": "ArkPineBluff", "Bethune-Cookman": "BethuneCookman", "Bryant": "Bryant",
    "Central Connecticut": "CentralConn", "Chicago State": "ChicagoSt", "Coppin State": "CoppinState",
    "Delaware State": "DelawareState", "Fairleigh Dickinson": "FairDickinson", "Florida A&M": "FloridaA&M",
    "Grambling": "Grambling", "Hampton": "Hampton", "Howard": "Howard", "Jackson State": "JacksonState",
    "Long Island University": "LongIsland", "Maryland Eastern Shore": "MDEasternShore",
    "Merrimack": "Merrimack", "Mississippi Valley State": "MissValleySt", "Monmouth": "Monmouth",
    "Morgan State": "MorganState", "Mount St. Mary's": "MountStMarys", "Norfolk State": "NorfolkSt",
    "North Carolina A&T": "N.CarolinaA&T", "North Carolina Central": "NorthCarolinaCentral",
    "Prairie View A&M": "PrairieViewA&M", "Quinnipiac": "Quinnipiac", "Robert Morris": "RobertMorris",
    "Sacred Heart": "SacredHeart", "Saint Francis": "St.FrancisPA", "St. Francis Brooklyn": "St.FrancisNY",
    "Savannah State": "SavannahState", "South Carolina State": "SoCarolinaSt", "Southern": "Southern",
    "Texas Southern": "TexasSouthern", "Wagner": "Wagner",
}


def canonical_team(name: str) -> str:
    name = str(name).strip()
    if name.startswith("zzzz"):
        name = name[4:]
    return TEAM_ALIASES.get(name, name)


def season_filename(start_year: int) -> str:
    return f"ncaa-basketball-{start_year}-{str(start_year + 1)[-2:]}.xlsx"


def download(start_years: range | None = None, dest: Path = SBR_RAW) -> list[Path]:
    """Download season files that aren't already on disk."""
    dest.mkdir(parents=True, exist_ok=True)
    years = start_years or range(FIRST_SEASON_START, LAST_SEASON_START + 1)
    out = []
    for y in years:
        path = dest / season_filename(y)
        if not path.exists():
            url = BASE_URL.format(start=y, end2=str(y + 1)[-2:])
            r = requests.get(url, headers=_HEADERS, timeout=60)
            r.raise_for_status()
            path.write_bytes(r.content)
            time.sleep(1)
        out.append(path)
    return out


def parse_line(value) -> float | None:
    """Parse an SBR Open/Close/2H cell to a number, or None for no line.

    Handles 'NL', 'pk'/'PK'/'p', and juice suffixes like '9.5-109'.
    """
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    s = str(value).strip().lower()
    if s in {"", "nl", "-"}:
        return None
    if s.startswith("p"):  # 'pk', 'p', 'pk-111'
        return 0.0
    # '9.5-109' -> 9.5 ; also tolerate '½'
    s = s.replace("½", ".5")
    head = s.split("-")[0] if not s.startswith("-") else s
    try:
        return float(head)
    except ValueError:
        return None


def split_spread_total(away_val, home_val) -> tuple[float | None, float | None]:
    """Return (home_spread, total) from a game's two Open or Close cells.

    home_spread is negative when the home (second-listed) team is favored.
    """
    a, h = parse_line(away_val), parse_line(home_val)
    if a is not None and h is not None:
        if a == h == 0.0:
            return 0.0, None
        if h < a:  # spread on home row -> home favored
            return -h, a
        return a, h  # spread on away row -> away favored
    if a is None and h is None:
        return None, None
    v, home_side = (h, True) if a is None else (a, False)
    if v >= _SPREAD_TOTAL_CUTOFF:
        return None, v
    return (-v if home_side else v), None


def _parse_ml(value) -> float | None:
    v = parse_line(value)
    # parse_line maps 'pk' to 0, which is not a valid moneyline
    return None if v in (None, 0.0) else v


def parse_season(path: Path) -> pd.DataFrame:
    start_year = int(path.stem.split("-")[2])
    df = pd.read_excel(path)
    df.columns = ["date", "rot", "vh", "team", "h1", "h2", "final",
                  "open", "close", "ml", "h2_line"]
    away = df.iloc[0::2].reset_index(drop=True)
    home = df.iloc[1::2].reset_index(drop=True)
    if len(away) != len(home):
        raise ValueError(f"{path.name}: odd number of rows")

    rows = []
    for a, h in zip(away.itertuples(index=False), home.itertuples(index=False)):
        a_d, h_d = a._asdict(), h._asdict()
        mmdd = int(a_d["date"])
        month, day = divmod(mmdd, 100)
        year = start_year if month >= 7 else start_year + 1
        open_spread, open_total = split_spread_total(a_d["open"], h_d["open"])
        close_spread, close_total = split_spread_total(a_d["close"], h_d["close"])
        h2_spread, h2_total = split_spread_total(a_d["h2_line"], h_d["h2_line"])
        rows.append(
            {
                "season": start_year + 1,
                "date": pd.Timestamp(year=year, month=month, day=day),
                "rot_away": int(a_d["rot"]),
                "rot_home": int(h_d["rot"]),
                "away_team": canonical_team(a_d["team"]),
                "home_team": canonical_team(h_d["team"]),
                "neutral": str(h_d["vh"]).strip().upper() == "N",
                "away_h1": a_d["h1"],
                "home_h1": h_d["h1"],
                "away_score": a_d["final"],
                "home_score": h_d["final"],
                "open_spread_home": open_spread,
                "close_spread_home": close_spread,
                "open_total": open_total,
                "close_total": close_total,
                "h2_spread_home": h2_spread,
                "h2_total": h2_total,
                "away_ml": _parse_ml(a_d["ml"]),
                "home_ml": _parse_ml(h_d["ml"]),
                "source": "sbr",
            }
        )
    out = pd.DataFrame(rows)
    out["home_margin"] = out["home_score"] - out["away_score"]
    out["total_points"] = out["home_score"] + out["away_score"]
    return out


def build(dest: Path = PROCESSED_DIR / "sbr_games.parquet") -> pd.DataFrame:
    paths = download()
    games = pd.concat([parse_season(p) for p in paths], ignore_index=True)
    dest.parent.mkdir(parents=True, exist_ok=True)
    games.to_parquet(dest, index=False)
    return games


if __name__ == "__main__":
    g = build()
    print(f"{len(g):,} games, seasons {g.season.min()}-{g.season.max()}")
