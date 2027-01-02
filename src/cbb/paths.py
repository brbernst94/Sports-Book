import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# Where live data lives: the repo by default, a mounted volume in production (CBB_HOME=/data on Railway).
HOME = Path(os.environ.get("CBB_HOME", ROOT))
DATA_DIR = HOME / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
