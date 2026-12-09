"""Conference membership by season from ESPN's public core API (cached)."""
import json
from pathlib import Path
import requests

CORE = "https://sports.core.api.espn.com/v2/sports/basketball/leagues/mens-college-basketball"
CACHE = Path("data/raw/espn/conf_membership.json")
CONFS = {"MEAC": 16, "NEC": 19, "SWAC": 26}


def membership(seasons=range(2008, 2027), confs=CONFS) -> dict:
    data = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    names = data.setdefault("_team_names", {})
    for conf, gid in confs.items():
        for yr in seasons:
            key = f"{conf}:{yr}"
            if key in data:
                continue
            r = requests.get(f"{CORE}/seasons/{yr}/types/2/groups/{gid}/teams", params={"limit": 50}, timeout=30).json()
            ids = [it["$ref"].split("/teams/")[1].split("?")[0] for it in r.get("items", [])]
            data[key] = ids
            for tid in ids:
                if tid not in names:
                    t = requests.get(f"{CORE}/seasons/{yr}/teams/{tid}", timeout=30).json()
                    names[tid] = t.get("location") or t.get("displayName")
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(data, indent=1))
    return data


if __name__ == "__main__":
    d = membership()
    for k, v in d.items():
        if k != "_team_names" and k.endswith(("2008", "2020", "2026")):
            print(k, len(v), sorted(d["_team_names"][i] for i in v))
