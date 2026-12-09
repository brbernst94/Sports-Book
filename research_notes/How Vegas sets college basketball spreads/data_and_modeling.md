# Data Sources and Modeling Approaches for a College Basketball (NCAA D-I Men's) Spread Model Built to Beat the Closing Line

Research date: 2026-12-09. Prices and availability were checked against live pages where possible; where only third-party or dated sources were found, that is flagged. Section order follows the key questions in the assignment.

## Q1. Historical odds data: openers, closers and line history (sources, years covered, cost, Pinnacle/Circa closers)

### Takeaway
No single cheap source gives clean, multi-book, timestamped CBB line history going back a long way. The practical stack is:
- **2007-08 to 2021-22:** the free SBR (sportsbookreviewsonline) Excel archive of open/close spreads and totals, now frozen.
- **June 2020 onward:** The Odds API's paid historical snapshots ($30–$249/mo). These include a `pinnacle` feed (EU region) and a `circasports` feed (US region, paid only), so they are the most accessible route to Pinnacle-style closing lines.
- **Current season:** free ESPN or CBBD lines, or a commercial feed (SportsDataIO, OpticOdds, Unabated) for richer multi-book movement.

Pinnacle's own API closed to the public on July 23, 2025.

### Cited Findings

**The Odds API (the-odds-api.com)**
- Historical odds for featured markets (moneyline, spreads, totals) start June 6, 2020. Snapshots were taken every 10 minutes, then every 5 minutes from September 2022. Other markets (props, halves) start May 3, 2023. — [The Odds API historical data page](https://the-odds-api.com/historical-odds-data/)
- The NCAAB page says featured-market history is available "from mid-2020" and that historical data needs a paid plan. — [The Odds API NCAAB page](https://the-odds-api.com/sports/ncaab-odds.html)
- A separate NCAA basketball page says "late 2020", which conflicts with the dates above. — [The Odds API NCAA basketball page](https://the-odds-api.com/sports-odds-data/ncaa-basketball-odds.html)
- Cost of historical calls: 10 credits per region per market on the historical odds endpoint, and 10 credits per region per market per event on the historical event-odds endpoint. — [The Odds API historical data page](https://the-odds-api.com/historical-odds-data/)
- Plans as of Dec 2026:

  | Plan | Price per month | Credits per month | Historical odds |
  |---|---|---|---|
  | Starter | Free | 500 | No (historical is "available on paid usage plans") |
  | 20K | $30 | 20,000 | Yes |
  | 100K | $59 | 100,000 | Yes |
  | 5M | $119 | 5M | Yes |
  | 15M | $249 | 15M | Yes |

  — [The Odds API home/pricing](https://the-odds-api.com/)
- Bookmaker keys:
  - `pinnacle` is in the **EU** region, with the note "Odds are from public website which may incur a delay."
  - `circasports` is in the **US** region and is "Only available on paid subscriptions."
  - Also listed: `lowvig`, `betonlineag`, `bovada`, `draftkings`, `fanduel`, `betmgm`, `williamhill_us` (Caesars), and the exchanges `betfair_ex_eu` and `matchbook`.

  — [The Odds API bookmaker list](https://the-odds-api.com/sports-odds-data/bookmaker-apis.html)

**SBR / sportsbookreviewsonline archive (free)**
- Excel files cover 15 seasons, 2007-08 through 2021-22. They include "moneylines, 2nd half lines, opening and closing point spreads and totals."
- The page states that "NCAA basketball scores and odds archives will not be updated."
- The sportsbook behind the numbers is not named.

— [SBR Online NCAAB odds archive](https://www.sportsbookreviewsonline.com/scoresoddsarchives/ncaabasketball/ncaabasketballoddsarchives.htm)

**Pinnacle API**
- Pinnacle's notice: "Access to Pinnacle API suite has been closed for the general public since July 23rd, 2025."
- It now offers "bespoke data services for select high value bettors & commercial partnerships" and also supports academic and pre-game handicapping projects. Requests go to api@pinnacle.com.

— [Pinnacle API documentation (GitHub)](https://github.com/pinnacleapi/pinnacleapi-documentation)
- Third-party resellers ("PinnFeed", "PinnOdds" and others) now re-serve Pinnacle prices. At least one says it does not replicate the historical archives of the original API. — [odds-api.io blog on Pinnacle API shutdown](https://odds-api.io/blog/pinnacle-api-shutdown-alternatives); [sportsapis.dev Pinnacle API page](https://sportsapis.dev/pinnacle-api)

**ESPN (free, undocumented)**
- One open-source CBB model pulls opening and closing spreads and totals from the "ESPN core odds API" and game data from the ESPN scoreboard API.
- Its author reports data problems: ESPN sometimes swaps home and away on opening spreads, and some openers post before the previous night's games have finished.

— [psyduck-model README (Codeberg)](https://codeberg.org/mck10/psyduck-model)

**CollegeBasketballData.com (CBBD)**
- The API exposes `GET /lines` and `GET /lines/providers`. — [cbbd-python client (GitHub)](https://github.com/CFBD/cbbd-python)
- A package listing says basketball lines run from 2013 onward. This is unconfirmed; it comes from a search-result summary, not the official docs. — [PyPI cbbd](https://pypi.org/project/cbbd/1.20.2/)

**SportsDataIO**
- Its odds archive has "historical betting lines for all major sports from 2019 onwards, with props and futures from 2020."
- Line-movement availability "varies by year, bookmaker, and market."
- Delivery is by API, S3 bulk or custom delivery. Pricing goes through sales.

— [SportsDataIO historical odds](https://sportsdata.io/historical-odds)

**OddsPortal**
- Claims NCAA scores and odds back to 2008/09. The site is free to browse, but its terms and scraping restrictions were not checked. — [OddsPortal NCAA](https://www.oddsportal.com/basketball/usa/ncaa/)

**Bet Labs / Sports Insights (Action Network)**
- CBB data starts with the 2004-05 season. — [BetMGM blog citing Bet Labs](https://sports.betmgm.com/en/blog/ncaab/how-often-do-college-basketball-favorites-cover-spread-bm06/)
- Advanced systems are offered to Sports Insights subscribers through Bet Labs. — [Action Network](https://www.actionnetwork.com/ncaab/college-basketball-betting-data-feb-9-public-florida-tennessee)
- No current price was found.

**TeamRankings**
- Has opening and closing point spreads for 84,540 games since the 2008 season. — [TeamRankings odds movement](https://www.teamrankings.com/ncb/odds-movement/ats/results)
- This is a useful benchmark dataset for analysis, but not a bulk download.

**Big Data Ball**
- Sells NCAAB spreadsheets of box scores together with opening and closing odds. Price and license were not verified. — [BigDataBall NCAAB](https://www.bigdataball.com/datasets/ncaa/cbb/)

**Unabated**
- The "Unabated Line" is described as a proprietary vig-free consensus built from a sport-specific blend of sharp market-making books. — [sportsapis.dev Unabated review](https://sportsapis.dev/apis/unabated)
- A competitor's comparison page reports that API access is "sales-gated at a reported $3,000/mo for personal use." The same page says the odds screen blends Bookmaker, Circa and 3et, plus a "Sharp Book P" feed that approximates Pinnacle. Treat both claims as unverified, since the source is a competitor. — [SportsGameOdds vs Unabated](https://sportsgameodds.com/compare/unabated)

**Killersports / SDQL**
- NCAAB first-half data was queryable on killersports.com as of an August 2024 bug report. — [SportsDataBase Google group](https://groups.google.com/g/SportsDataBase)
- An older (circa 2010) forum thread suggests opening-line and line-movement data were not offered at that time. — [SBR forum SDQL thread](https://www.sportsbookreview.com/forum/handicapper-think-tank/1879441-sdql-help)

### Inferences
- **Cheapest route to a "sharp close" back to 2020:** The Odds API historical endpoint with the EU region (`pinnacle`) plus the US region (`circasports`, `lowvig`, `betonlineag`). Pull the last snapshot before tip-off as the close and the first snapshot as a proxy opener.
  - Rough cost (my own arithmetic): each historical call is 10 credits × regions × markets. Pulling spreads and totals for 2 regions at one snapshot per slate costs about 40 credits.
  - Pulling every 5-minute snapshot over a full season would need the 5M or 15M plan.
- **Caveat on Pinnacle data:** the `pinnacle` feed comes from Pinnacle's public website with a delay. It may not carry every low-major game, and "first snapshot seen" is not necessarily the true opener at Pinnacle or CRIS.
- **Pre-2020 data:** the SBR archive gives open/close back to 2007-08 from an unnamed book, which is good enough for "close" benchmarks. It is not true multi-book, timestamped line history.
- **Leakage risk with ESPN data:** for anything built on ESPN odds, check side alignment (home/away swaps). Also confirm that an "opener" was actually available when your model's ratings would have been computed.

### Gaps
- I did not verify current pricing for these sources:
  - OddsJam historical data
  - OpticOdds
  - Action Network PRO
  - Don Best, which was historically the industry line screen; its current public availability is unknown
  - Covers' archive
  - Bet Labs subscriptions
- I could not confirm a Kaggle dataset with CBB closing spreads.
- I could not confirm when The Odds API's `pinnacle` and `circasports` NCAAB coverage actually begins, or how complete it is.
- CBBD's line providers and coverage years should be checked against the official docs or the `/lines/providers` endpoint.

## Q2. Game, team and player data (KenPom, Barttorvik, cbbdata, hoopR, CBBD, Sports Reference, EvanMiya, Kaggle) and licensing

### Takeaway
Free data covers most of what a model needs:
- **Barttorvik bulk files and daily "time machine" rating snapshots (from 2011).** These point-in-time ratings are essential for leakage-free backtests.
- **hoopR / sportsdataverse ESPN play-by-play for 2006–2026.**
- **CBBD API** for plays, substitutions, lineups, ratings and lines.
- **Kaggle March Mania box scores (2003+) and Massey ordinals.**

KenPom is paid (an API tier is advertised at $95/yr) and its data should not be scraped. Sports Reference prohibits building competing databases and AI training on its data.

### Cited Findings

**Barttorvik bulk files (free)**
- A community-documented list of endpoints:
  - `YEAR_team_results.csv` and `.json` (team season stats)
  - `YEAR_results.csv` (game predictions and results back to 2015)
  - `YEAR_super_sked.csv` and `.json` (detailed game-level schedule)
  - `/timemachine/team_results/YYYYMMDD_team_results.json.gz` (daily rating snapshots; the earliest season is 2011, per the author)
  - `getadvstats.php?year=YYYY&csv=1` (player stats)
  - `getgamestats.php?year=YYYY&csv=1` (game stats)
  - `YEAR_rpm.json` (returning possession minutes, back to 2017)
- The site owner asks people to contact him before working with T-Rank data and blocks scraping that hurts site performance. No data license is stated.

— [AdamCWisports "Sacred Data"](https://adamcwisports.blogspot.com/p/data.html)

**cbbdata (Andrew Weatherman; successor to toRvik)**
- Free API key, obtained through the R package.
- Provides:
  - box scores, game four factors and player game logs
  - Barttorvik day-by-day ratings via `cbd_torvik_ratings_archive`
  - KenPom day-by-day ratings via `cbd_kenpom_ratings_archive`, which needs an active KenPom subscription with a matching email
  - NET and resume data
- "Our database is updated every 15 minutes during the season."
- The README carries no deprecation notice.

— [cbbdata GitHub](https://github.com/andreweatherman/cbbdata/)
- **Conflict:** a search-result snippet attributed to hoopR documentation said the api.cbbdata.com service is "defunct" and that hoopR now wraps barttorvik.com directly. The hoopR README I fetched does not say this. Check before depending on cbbdata.

**hoopR (sportsdataverse)**
- Provides "Men's college basketball full play-by-play seasons (2006-2026)" from ESPN, with shot locations when available.
- Function families: `kp_*` (KenPom scraping, needs a subscription), `torvik_*`, `ncaa_mbb_*`, and `cbbd_*` (CollegeBasketballData).
- Bulk loaders `load_mbb_*()` read from the sportsdataverse-data release repos.

— [hoopR README (CRAN mirror)](https://stat.ethz.ch/CRAN/web/packages/hoopR/readme/README.html)

**CollegeBasketballData.com API**
- Base URL `api.collegebasketballdata.com`, Bearer-token auth.
- Endpoints relevant to modeling:
  - games and box scores (`get_game_teams`, `get_game_players`)
  - plays (by date, team, player or tournament)
  - **substitutions** (by game, player or team), which are needed to build stints and lineups for RAPM
  - **lineups** (`/lineups/game/{gameId}`, `/lineups/team`)
  - ratings (`/ratings/adjusted`, `/ratings/elo`, `/ratings/srs`)
  - recruiting and transfer portal (`/recruiting/portal`)
  - venues (`/venues`) and broadcasts (`/games/media`)
  - lines (`/lines`)

— [cbbd-python (GitHub)](https://github.com/CFBD/cbbd-python)
- It is operated by Rad Sports Analytics LLC, which also runs CollegeFootballData. Tiers "primarily determine the shared API quota pool," and there is no separate commercial API tier. — [CFBD/CBBD terms](https://collegefootballdata.com/terms)
- The CFBD tiers page lists Free at 1k calls/month and a $30/month tier at 500k calls/month. Whether the basketball tiers are identical was not confirmed. — [CFBD API tiers](https://collegefootballdata.com/api-tiers)

**KenPom**
- An API registration page is titled "Purchase API Access for $95.00/year (web access included)." — [KenPom API registration](https://kenpom.com/register-api.php). The page returned 403 to my fetcher, so the price comes from the page title as seen in search.
- Web-only subscription price conflicts: $24.95/year per [College Football Network](https://collegefootballnetwork.com/mens-college-basketball/what-is-kenpom-how-it-works-why-it-matters/), versus $20 in KenPom's own first-season announcement ([KenPom blog](https://kenpom.com/blog/wp-json/wp/v2/posts/486)), which is dated.
- One open-source modeler excludes KenPom because "no API and terms forbid scraping." — [psyduck-model](https://codeberg.org/mck10/psyduck-model). This predates or ignores the API tier.
- kenpompy and hoopR's `kp_*` functions need a subscription. — [kenpompy docs](https://kenpompy.readthedocs.io/en/latest/)

**Sports Reference (CBB Reference) terms**
- No use of site content for "training, fine-tuning, prompting, or instructing artificial intelligence models."
- No creating "any database, archive, or other data store that competes with or constitutes a material substitute."
- No aggressive spidering.
- Some licenses "completely preclude any redistribution."
- Custom data requests start at a $5,000 minimum.

— [Sports Reference data use policy](https://www.sports-reference.com/data_use.html)

**Kaggle March Machine Learning Mania**
- Third-party project docs say the competition data includes:
  - detailed box-score results for 2003–2026 (FGM, FGA, FGM3, FGA3, FTM, FTA, OR, DR, Ast, TO, Stl, Blk)
  - compact results
  - Massey ordinals for 2003–2026; one source says 56 ranking systems, another uses 8
- Kaggle updates the data periodically, not daily.

— [ncaa-predictions.pages.dev data](https://ncaa-predictions.pages.dev/data); [ncaa-predictions model](https://ncaa-predictions.pages.dev/model/); [pilkwangkim MMLM walkthrough](https://pilkwangkim.github.io/posts/MMLM/)

**EvanMiya.com**
- Bayesian Performance Rating (BPR) is described as "the best all-encompassing player value metric in college basketball." The site also offers team ratings, game predictions and bracket simulations.
- No pricing or methodology was found on the About page.

— [EvanMiya blog About](https://blog.evanmiya.com/about)

**SportsDataIO**
- Sells a commercial CBB feed (scores, box scores, odds). — [SportsDataIO CBB API](https://sportsdata.io/ncaa-college-basketball-api); [CBB confirmed coverage](https://sportsdata.io/cbb-confirmed-coverage)

### Inferences
- **Core point-in-time stack (free):**
  - Barttorvik time-machine snapshots, or cbbdata's Torvik/KenPom ratings archives, for pre-game ratings
  - hoopR/ESPN or CBBD for box scores and play-by-play
  - CBBD substitutions and lineups for player and lineup models
  - CBBD venues and neutral-site flags, or ESPN's neutral flag
- **Player-level models:** CBBD's substitution and lineup endpoints are the most direct free route to stint-level RAPM. hoopR's ESPN play-by-play can be used instead but needs substitution parsing.
- **Licensing posture:** a personal betting model built on scraped Sports Reference or KenPom data is a terms-of-use risk. Prefer the KenPom API tier, CBBD (paid tier if volume needs it), and Barttorvik bulk files with the author's permission.

### Gaps
- Not confirmed: current pricing and data access for EvanMiya, ShotQuality, Synergy and Haslametrics. Synergy is typically team- or media-licensed, but I found no source.
- Not confirmed: KenPom's written terms of service on scraping and redistribution (its pages returned 403).
- Not confirmed: whether api.cbbdata.com is still running in the 2026-27 season.
- Not confirmed: the official Kaggle data dictionary and date ranges.
- Not confirmed: NCAA.com stats API terms.

## Q3. Injury and lineup news sources for CBB

### Takeaway
No comprehensive, structured D-I injury feed exists in the sources I found. Coverage is a patchwork:
- RotoWire's CBB news and @RotoWireCBB on X
- the RotoGrinders injury grid
- ESPN's injuries page
- local beat writers who break the news first

This thinness is itself a recognized source of edge, especially in low-profile games.

### Cited Findings
- RotoWire publishes event-based CBB injury reports (power-conference tournaments, March Madness rounds) that it updates "in real-time throughout the day," and points readers to @RotoWireCBB on X. — [RotoWire CBB injuries, conference tournaments](https://www.rotowire.com/cbasketball/article/college-basketball-injuries-power-conference-tournaments-107441); [RotoWire Sweet 16 injuries](https://www.rotowire.com/cbasketball/article/college-basketball-injuries-march-madness-sweet-sixteen-update-108887)
- RotoGrinders keeps a running CBB injury grid (player, status, date). — [RotoGrinders CBB injury report](https://rotogrinders.com/grids/college-basketball-injury-report-4005888)
- ESPN has a men's CBB injuries page; the cached version appeared stale. — [ESPN NCB injuries](https://africa.espn.com/ncb/injuries/index.html)
- Example of how news breaks: a Houston Chronicle beat writer reported a player's knee injury, and aggregators followed. — [Sportskeeda CBB injury report](https://sportskeeda.com/college-basketball/news-college-basketball-injury-report-february-27-latest-kevin-mccullar-jr-ramon-walker-jr)
- Academic evidence: line moves in low-profile CBB games (no power-conference team) are "significantly more likely to be the result of information realization." — [Krieger & Fodor (2013), J. Economics and Business](https://ideas.repec.org/a/eee/jebusi/v68y2013icp70-82.html)
- A practitioner note: some injuries are "fully baked into the number" while fresher ones create line value. — [StatSharp](https://statsharp.kit.com/posts/opening-round-betting-edge-report)

### Inferences
- **Best way to handle injuries:** a player-value model (BPR- or RAPM-style minutes × player rating) that turns an absence into a points adjustment quickly. Combine it with:
  - an X/Bluesky list of beat writers for the conferences you bet
  - postgame box-score checks of minutes played, to spot absences that were never announced
- **Backtesting injuries:** you must reconstruct what was known at bet time. Using actual minutes played in historical games is leakage.

### Gaps
- No source quantified injury-news latency or market reaction in CBB.
- No source documented a paid structured injury API for all D-I teams.

## Q4. Modeling approaches (efficiency ratings, Elo, regression, Bayesian, gradient boosting, player-based, residual-vs-market, totals)

### Takeaway
The public baseline is a tempo-free, opponent-adjusted efficiency model (KenPom or Torvik) with home-court advantage. Even well-built versions of it lose to the close:
- One documented walk-forward test found MAE of 9.05 for the model versus 8.87 for the closing line, over 11,507 games.

Realistic paths to an edge:
- more accurate inputs (point-in-time ratings, player availability, preseason priors);
- modeling the residual relative to the market line;
- betting early, when the model is compared with openers rather than closers.

ATS-classification ML (predicting "cover" directly) reports weak AUC (0.54–0.58).

### Cited Findings

**KenPom methodology**
- Adjusted efficiency corrects for opponent quality, site and date, with recent games weighted more.
- Possessions are estimated as FGA − OR + TO + 0.475×FTA.
- Each game's adjusted offense multiplies raw offensive efficiency by the national average and divides by the opponent's adjusted defense. A newer version evaluates each side against the national average on the date of the game.
- Win probability uses a Pythagorean formula with exponent 10.25 (since 2012).
- An older version used a flat 3.75-point home-court advantage.

— [KenPom ratings explanation](https://kenpom.com/blog/ratings-explanation/); [KenPom ratings methodology](https://kenpom.com/blog/ratings-methodology/); [KenPom glossary](https://kenpom.com/blog/ratings-glossary/). Gathered from search snippets because the pages returned 403; some details may be dated.

**psyduck-model (open source, documented backtest)**
- Prediction: `K_b × (pts_home − pts_away) + HCA_b`, using Torvik adjusted offense, adjusted defense and tempo taken from the day before each game.
- Fitted values by month:

  | Month bucket | K | HCA (points) |
  |---|---|---|
  | November | 1.155 | 3.80 |
  | December | 1.142 | 3.55 |
  | January onward | 0.992 | 2.84 |

- Walk-forward test on 2025–2026, 11,507 games:

  | Measure | Result |
  |---|---|
  | Spread MAE, model | 9.05 |
  | Spread MAE, closing line | 8.87 |
  | Spread MAE, opening line | 8.94 |
  | Spread MAE, null model | 11.53 |

- Biggest gap to the close is in November (9.73 vs 9.41), when ratings still rely heavily on the preseason prior.
- Rejected ideas: a per-game-type totals bias (failed out of sample) and games-played buckets (no gain over month buckets).

— [psyduck-model README](https://codeberg.org/mck10/psyduck-model)

**ATS classification**
- An ML tutorial predicting covers reports AUC "between 0.54 and 0.58" and calls the model barely passable; accuracy was about 52–54%. — [AlphaPy NCAAB tutorial](https://alphapy.readthedocs.io/en/stable/tutorials/ncaab.html)

**Linear regression on point spreads**
- A Medium/TDS article models point spreads with linear regression and evaluates fit (variance explained), not performance against the close. — [Towards Data Science on Medium](https://medium.com/data-science/using-linear-regression-to-model-point-spreads-in-college-basketball-f7da5811c3da)

**CBBD ratings**
- Exposes adjusted efficiency, Elo and SRS ratings, which are useful as baseline or ensemble features. — [cbbd-python](https://github.com/CFBD/cbbd-python)

**Player-based ratings**
- EvanMiya's BPR is a player-value metric used for team ratings and game predictions. Methodology was not confirmed in the sources I fetched. — [EvanMiya About](https://blog.evanmiya.com/about)

**Totals**
- A former sportsbook lines manager: "The hardest thing for books to beat are totals." Superbook oddsmaker Ed Salmons notes that officiating crews vary nationally and affect CBB totals. — [Covers](https://www.covers.com/ncaab/the-one-bet-sportsbooks-dont-want-you-to-make)
- In psyduck's backtest, totals with an edge of 3+ against the close went 49.3% (−5.8% ROI). — [psyduck-model](https://codeberg.org/mck10/psyduck-model)

### Inferences
- **Suggested model architecture:**
  1. **Layer 1: point-in-time team ratings.** Opponent-adjusted offensive and defensive efficiency and tempo, fit with ridge regression or a Bayesian hierarchical model with a preseason prior that decays through the season. Preseason priors can come from returning minutes (Torvik `rpm.json`), recruiting and transfer data (CBBD `/recruiting/portal`), and the prior year's rating.
  2. **Layer 2: player-availability adjustment.** A RAPM- or BPR-style player rating × expected minutes.
  3. **Layer 3: context.** Home-court advantage by venue and month, neutral sites, rest and travel.
- **Predicted margin:** HCA + K × (expected points difference).
- **Predicted total:** expected possessions × (OE_home + OE_away) / 100.
- **Residual vs. the market:** fit a second-stage model (ridge regression or gradient boosting) on (model − market line). Use the opener as a feature and test against the close, or regress final margin on both the model and the line, to learn how much weight your model deserves beyond the market.
- **Margin regression over cover classification:** convert predicted margin minus line to a cover probability with a normal or t distribution, or an empirical CDF.
  - My own approximation: if the close's MAE is about 8.9 and errors are roughly normal, the SD of margin around the line is about 11 points. Each point of true edge near zero is then worth roughly 3.5 percentage points of cover probability.
- **Month-specific calibration:** psyduck's results show home-court advantage shrinks after December and rating-to-margin scaling (K) is larger early in the season.

### Gaps
- I found no public primary write-ups from Torvik or EvanMiya on exact methodology (Torvik's GameScript recency weighting, or BPR's Bayesian RAPM prior). These were not fetched.
- I found no peer-reviewed Bayesian hierarchical or gradient-boosting CBB spread model with a closing-line benchmark.
- No Elo-variant performance figures against the CBB close were found.

## Q5. Evaluation: why closing lines, CLV, backtesting without leakage, sample sizes, metrics

### Takeaway
The CBB closing line is close to efficient, so it is the right benchmark:
- Across about 84.5k games since 2008, opening favorites covered the close 49.9% of the time.
- Cover rates against the close stay near 50% whatever the size of the line move.
- Academic tests cannot reject efficiency.

Evaluate in this order:
1. Model MAE/RMSE versus the closing line's MAE.
2. CLV at the time and price you could actually bet.
3. ATS% with confidence intervals.

Expect to need well over 1,000 bets before ATS results become informative.

### Cited Findings

**Market efficiency**
- TeamRankings: of 84,540 games with opening and closing spreads since 2008, the opening favorite went 41385-41623-1532 (49.9%) against the close. Cover rates by line-move bucket sit mostly between 47% and 52% in buckets with more than 1,000 games. — [TeamRankings odds movement](https://www.teamrankings.com/ncb/odds-movement/ats/results)
- Paul & Weinbach (2005), NCAA basketball 1996-97 to 2003-04: "market efficiency cannot be rejected" in the overall sample. — [J. Economics and Finance via RePEc](https://ideas.repec.org/a/spr/jecfin/v29y2005i3p403-408.html)
- Hickman (2020), NCAA tournament: "fairly efficient," with an ACC under-cover anomaly. — [Efficiency in the madness (Univ. of Idaho)](https://verso.uidaho.edu/esploro/outputs/journalArticle/Efficiency-in-the-madness-examining-the/996651783101851)

**Closing-line benchmark numbers**
- MAE: closing line 8.87, opening line 8.94, null model 11.53. — [psyduck-model](https://codeberg.org/mck10/psyduck-model)
- ATS against the close in the same backtest:

  | Model edge | Record | Win % | ROI | Notes |
  |---|---|---|---|---|
  | 2+ points | 2306-2267 | 50.4% | −3.7% | |
  | 4–6 points | 518-431 | 54.6% | +4.2% | "Not significant" against 52.4% break-even |
  | 6+ points vs. the open | 107-70 | 60.5% | +15.4% | Only 177 bets, so not significant |

  — [psyduck-model](https://codeberg.org/mck10/psyduck-model)

**CLV**
- *The Logic of Sports Betting* (Miller & Davidow) defines CLV as comparing your price with "the price available at market maker books when the market closed." The book also argues that line movement after you bet "reflects something of a consensus of all the serious bettors." — [Legal Sports Report excerpt](https://www.legalsportsreport.com/33079/the-logic-of-sports-betting-market-agreement-and-resistance/)
- The excerpt's coverage suggests that average CLV of at least half the hold means a bettor is probably on the right track. This comes from a search summary of the excerpt; confirm the wording in the book.
- In thin markets, CLV can be less meaningful because the close is formed by fewer sharp participants. — [Udemy "Beyond the Odds" course summary](https://www.udemy.com/course/beyond-the-odds/); [PredictEm CLV in CBB](https://www.predictem.com/college-basketball/tips/closing-line-value/)

**Sample size**
- One betting page says confirming a true 55% bettor at −110 with 95% confidence takes about 1,200–1,400 bets, and a 53% bettor needs far more. This is a low-quality source. — [comparenbet sample-size guide](https://comparenbet.pages.dev/guide-sample-size-significance)

**Leakage examples**
- ESPN opening lines can post before the previous night's games end, so a rating that includes those games was not available when the opener was posted. — [psyduck-model](https://codeberg.org/mck10/psyduck-model)
- Torvik time-machine daily snapshots (from 2011) and cbbdata's daily ratings archives let you use the ratings that existed before each game. — [AdamCWisports](https://adamcwisports.blogspot.com/p/data.html); [cbbdata](https://github.com/andreweatherman/cbbdata/)

### Inferences
- **Break-even math (computed by me):**
  - At −110: 110/210 = 52.38%.
  - At −105: 105/205 = 51.22%.
- **Sample size (computed by me, binomial test):** the number of bets needed for the observed win rate to sit 1.96 standard errors above 52.38%:

  | True win rate | Bets needed |
  |---|---|
  | 55% | about 1,390 |
  | 54% | about 3,600 |
  | 53.5% | about 7,600 |

  This matches the order of magnitude of the third-party estimate above.
- **Why use CLV:** it is a lower-variance check that confirms an edge far faster than ATS%, provided the close comes from a market-maker book (Pinnacle or Circa via The Odds API).
- **Recommended evaluation protocol:**
  - Walk-forward by date: refit only on games before the bet date.
  - Use only snapshot ratings from before the game.
  - Simulate bets against the line available at your intended bet time (opener plus N minutes, or the morning line), not against the close.
  - Report:
    - MAE and RMSE versus the close
    - mean CLV in points and in no-vig probability
    - Brier score and log loss for cover probability
    - ATS% with a Wilson confidence interval
    - ROI after the actual vig
  - Split results by month and by conference tier.

### Gaps
- I did not find Joseph Buchdahl's or Pinnacle's own articles on CLV and sample size. The search returned no pinnacle.com pages; these would be stronger primary sources.
- I found no published figure on how often CBB closing lines at Pinnacle beat those at Circa, or the reverse.

## Q6. Sharp and professional bettor accounts of how CBB is beaten, and where edges remain

### Takeaway
Practitioner and academic sources agree on where edges remain:
1. **Openers.** Low-limit openers at the market-making books (historically CRIS and Pinnacle, now also Circa) get sharpened quickly, and many US books copy them.
2. **Low-profile and mid-major games.** They have smaller limits, larger overnight moves, and line moves driven more by information.
3. **Early season (November).** Ratings rely mostly on priors.
4. **Injury and news speed.**
5. **Totals**, which practitioners describe as harder for books to price.

Books respond by limiting winners.

### Cited Findings

**Three-Man-Weave market overview (Matt Cox, May 19, 2020)**
- CRIS and Pinnacle "allow anyone to bet into their numbers before any other book on the planet opens." After early betting sharpens their numbers, other books post lines "using CRIS and Pinnacle as guideposts."
- Many US books run a "risk mitigation" model, copy openers, and may refuse action from bettors with consistent winning records.
- Circa "paid top dollar for a blue-chip bookmaking team."
- Low-major lines are "prone to massive overnight line moves."
- Average line movement per Power-6 game rose from 2008 through 2017, then levelled off. The author attributes this to books limiting sharp action.

— [Three-Man-Weave](https://www.three-man-weave.com/3mw/the-college-basketball-betting-market)

**Other evidence**
- Krieger & Fodor (2013): line moves in low-profile CBB games are more likely information-driven than noise. — [RePEc](https://ideas.repec.org/a/eee/jebusi/v68y2013icp70-82.html)
- Covers: savvy handicappers specialize in specific conferences to gain an edge over oddsmakers managing hundreds of matchups. — [Covers handicapping guide](https://www.covers.com/ncaab/how-to-handicap-college-basketball-betting-odds-college-basketball-odds-march-madness-betting-ncaab-betting-odds-ncaa-tournament-bracket)
- Mid-major lines carry smaller limits, and prices can differ "by several points" between books. This is an affiliate source, so lower credibility. — [DeucesCracked early-season guide](https://www.deucescracked.com/blog/college-basketball-betting-guide-early-season-edges-2026)
- psyduck's largest gap to the close is in November (9.73 vs 9.41). — [psyduck-model](https://codeberg.org/mck10/psyduck-model)

**Unabated and associates**
- Rufus Peabody is described as "one of the most successful professional sports bettors" and an Unabated founder. The podcast found covered football and golf, not CBB. — [Football Analytics Show podcast](https://chartable.com/podcasts/the-football-analytics-show-by-the-power-rank-and-ed-feng/episodes/177950029-rufus-peabody-on-college-football-futures-golf-betting)
- Captain Jack Andrews (Unabated) has appeared on several podcasts about market inefficiencies, Unabated's tools and exchanges. — [Gambling With an Edge](https://www.lasvegasadvisor.com/gambling-with-an-edge/podcast-captain-jack-andrews-and-rufus-peabody/); [Business of Betting e236](https://businessofbetting.podbean.com/e/e236-captain-jack-andrews-from-unabated-1746101241)
- An Unabated Podcast episode with former Las Vegas bookmaker Aaron Kessler covers the challenges of booking college basketball. — [Unabated Podcast (Metacast)](https://metacast.app/podcast/the-unabated-podcast/YurUrqfe)

**Model-based public bettor**
- ShotQuality's Justin Perri is listed with a 173-130 (57.1%) CBB season record. This is a self-reported or platform-reported track record. — [SportsLine Justin Perri](https://www.sportsline.com/experts/51211711/justin-perri/)

### Inferences
- **Speed to openers:**
  - Have the model's line ready before openers post, typically the night before or early morning.
  - Compare it against the first Circa, Pinnacle or offshore numbers, and against the slower US retail books that copy them.
  - The psyduck result of 60.5% against the open versus about 50% against the close, on a small sample, is consistent with this.
- **Conference specialization plus a player-availability model** is the most commonly cited route for low-majors. The trade-off is low limits.

### Gaps
- I could not find primary sources (interviews or transcripts) for "Spanky" (Gadoon Kyrollos) or for specific CBB-focused sharps describing their methods.
- I could not find a Voulgaris-style adaptation to CBB.
- I could not find Pinnacle's own articles on CBB margins and limits.
- I found no current (2025–26) data on CRIS's role. The Three-Man-Weave piece is from 2020 and the market structure may have changed (Circa's growth, Pinnacle closing its API).

## Q7. Bankroll, staking, vig, line shopping, account limits, and US legal notes

### Takeaway
- Bet fractional Kelly (25–50%) on edges measured against a no-vig sharp price.
- The vig sets a hard floor: 52.38% to break even at −110, 51.22% at −105.
- Line shopping and reduced-juice books (for example `lowvig`) materially lower the bar.
- Expect US retail books to limit winning accounts.
- College-specific state rules vary: Oregon bans college betting, several states bar in-state college teams, and roughly 15 states ban college player props.

### Cited Findings

**Staking**
- Fractional Kelly (for example 25% or 50%) reduces variance. Full Kelly over-bets when edge estimates are inflated, and most professionals use 25% Kelly or less. Affiliate-level sources. — [bettingexpert Kelly](https://bettingexpert.com/academy/advanced-betting-theory/kelly-criterion-explained); [TopEndSports Kelly calculator](https://www.topendsports.com/sports-betting/tools/kelly-criterion-calculator/)
- Academic treatment of Kelly in betting. — [Beggy (2023), Wharton](https://wsb.wharton.upenn.edu/wp-content/uploads/2023/05/Beggy_2023__Betting_Kelly.pdf)
- Pinnacle's no-vig line (after stripping its 2–3% margin) is treated as the industry benchmark for "fair." A large apparent edge against it usually means the model's probability estimate is wrong. — [OddsPapi Kelly article](https://oddspapi.io/blog/?p=2898)

**Market makers versus retail books, and account limits**
- *The Logic of Sports Betting* (summary): market makers welcome sharp action and take high limits at low hold; retail books keep limits low for suspected professionals. The specific limit figures come from an unverified AI summary. — [befreed summary](https://www.befreed.ai/book/the-logic-of-sports-betting-by-ed-miller); [LSR excerpt](https://www.legalsportsreport.com/33079/)
- US risk-mitigation books may refuse action from bettors with consistent winning records. — [Three-Man-Weave](https://www.three-man-weave.com/3mw/the-college-basketball-betting-market)

**US legal notes (verify with each state regulator)**
- Oregon bans all college sports betting.
- Illinois bars wagers on in-state teams.
- Several states (New Jersey, New Hampshire, Rhode Island) bar props on in-state teams.
- Roughly 15 states, including Maryland, Ohio, Louisiana, New York, Pennsylvania and Virginia, ban all college player props.
- Sources conflict on Colorado, Iowa and Connecticut.

— [Maryland Matters (Oct 2026)](https://marylandmatters.org/2026/10/13/more-than-a-dozen-states-ban-this-kind-of-sports-wager-except-when-they-dont/); [Action Network CBB prop rules by state](https://www.actionnetwork.com/ncaab/college-basketball-player-prop-rules-by-state); [Legal Sports Report March Madness rules](https://www.legalsportsreport.com/228009/state-by-state-breakdown-of-march-madness-betting-rules/); [CBS Sports state-by-state](https://www.cbssports.com/betting/news/u-s-sports-betting-where-all-50-states-stand-on-legalizing-online-sports-betting-sites-proposed-legislation)

### Inferences
- **Kelly sizing at −110 (computed by me, using b = 0.909):**

  | Win probability | Full Kelly stake | Quarter Kelly stake |
  |---|---|---|
  | 55% | about 5.5% of bankroll | about 1.4% |
  | 53% | about 1.3% | about 0.3% |

  These numbers show how thin CBB edges translate into small stakes.
- **Line shopping:** a half-point improvement is worth roughly 1.5–2 percentage points of cover probability near the mode of the margin distribution. This uses my earlier approximation of an SD of about 11 points. Across a season, shopping can matter as much as the model's edge.
- **Workflow implication of account limits:** the closing line from a market maker is both the benchmark and, at Circa or offshore market makers, possibly the only place sizable CBB action is taken.

### Gaps
- No primary Pinnacle article on Kelly was retrieved.
- No source documented current CBB limits by book (for example, Circa or Pinnacle limits on low-major sides).
- State-by-state rules change frequently; the list above is a snapshot with conflicting sources.

## Q8. Open-source projects and published write-ups with reported results (credibility notes)

### Takeaway
Few public CBB models benchmark against the closing line. The most transparent, psyduck-model, openly reports that it does not beat the close. Vendor and "case study" claims of 55–62% ATS are unaudited and should be discounted.

### Cited Findings

**psyduck-model (Codeberg)**
- Walk-forward over 2025–2026 with 11,507 games; MAE 9.05 versus 8.87 for the close.
- "The model does not beat the closing line." "Treat model gaps as starting points, not edges."
- High credibility: transparent and self-critical.

— [psyduck-model](https://codeberg.org/mck10/psyduck-model)

**AlphaPy NCAAB tutorial**
- ATS classifier with AUC of 0.54–0.58 and 52–54% accuracy. No closing-line benchmark. — [AlphaPy docs](https://alphapy.readthedocs.io/en/stable/tutorials/ncaab.html)

**GitHub "ncaa" topic**
- Includes a neural-net point-spread project last updated in 2020, with no closing-line results. — [GitHub topic ncaa](https://github.com/topics/ncaa?l=html)

**Vendor and self-reported claims**

| Claim | Source | Credibility |
|---|---|---|
| Closing-line spread favorites returned +6.32% ROI across 510 bets | [Dimers CBB model results](https://www.dimers.com/cbb/news/dimers-ncaab-model-results-the-best-spots-to-attack-heading-into-march-madness-2026) | Self-reported by the vendor |
| Top CBB over/under model plays hit 54.5% over seven seasons | [TeamRankings BetIQ results](https://betiq.teamrankings.com/picks/results-history/) | Vendor claim |
| 62% on spread picks over two seasons | [Contra case study](https://contra.com/p/kgRWWQRb-machine-learning-for-sports-betting-ncaa-college-basketball) | Low: no method or code |

**Kaggle March Mania write-ups**
- These target tournament win probability (log loss), not spreads. One describes finishing 21st in 2026. — [thomaslarock.com](https://thomaslarock.com/2026/04/fail-better-then-finish-21st/); [arXiv 2603.10916](https://arxiv.org/abs/2603.10916)

### Inferences
- The credible public evidence is that a plain efficiency model gets within about 0.2 points of MAE of the close but does not beat it. Any edge must come from features the market prices slowly (injuries and availability, early-season priors, low-profile games) or from timing (betting openers).
- Treat any reported ATS% as unproven without a stated closing-line benchmark, the bet-time line, and more than 1,000 bets.

### Gaps
- No public GitHub or Substack CBB model with audited positive CLV against Pinnacle or Circa closes was found.
- Medium/Substack modeler write-ups with full methodology were not located beyond the TDS regression piece.
