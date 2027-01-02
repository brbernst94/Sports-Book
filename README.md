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

## Website (Railway)

`src/cbb/web` is an invite-only picks site: each user picks their books, sees the card at those books,
and logs bets ("I bet this"), which then move to their own graded history. A background job pulls lines
and rebuilds the board hourly at :05; users can hit Refresh (no new pull if lines are under 10 minutes old).

Deploy: Railway → New Project → Deploy from GitHub repo, then
- add a Volume mounted at `/data` (the ledger, the database and the board live there; `CBB_HOME=/data`),
- set variables `ODDS_API_KEY` and `SETUP_CODE` (the code for the first, admin, sign-up),
- Settings → Networking → Generate Domain.

Sign up with the setup code, then invite people from the Admin page. Admin → Import history takes a
one-time code for uploading `ledger/lines`, `ledger/games.csv` and `ledger/bets.csv` to `/api/import`.
Run locally: `pip install -e ".[web]"` then `CBB_HOME=/some/dir uvicorn cbb.web.app:app`.
