# Sports-Book

Model for NCAA men's basketball spreads. The goal is to beat the opener and
measure success by closing-line value (CLV) against a sharp close (Pinnacle/Circa).
Background: `reports/How Vegas sets college basketball spreads.md`.

## Setup

    uv venv .venv && uv pip install --python .venv/bin/python -e ".[dev]"
    .venv/bin/python -m pytest -q

## Data

- `python -m cbb.ingest.sbr`: free 2007-08 to 2020-21 open/close spreads and
  totals (sportsbookreviewsonline archive) -> `data/processed/sbr_games.parquet`
- `cbb.ingest.odds_api`: The Odds API client (historical snapshots from
  June 2020, incl. Pinnacle and Circa). Key goes in the `x-api-key` header
  (injected by the cloud proxy, or set `ODDS_API_KEY` locally). Responses are
  cached under `data/raw/odds_api/` so no snapshot is paid for twice.

`data/` is gitignored.
