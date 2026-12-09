# Public NCAA D-I men's basketball rating/prediction models and how they relate to betting lines

Research notes, current as of 2026-12-09. Access caveats: kenpom.com (all blog pages and the WordPress JSON API) and thepredictiontracker.com returned HTTP 403 to the fetch tool, and web.archive.org could not be fetched. KenPom and Prediction Tracker details below therefore come from search-engine excerpts of those pages or from secondary sources, and are marked that way. ESPN pages rendered empty, so ESPN content is also from search excerpts.

## Q1. How each system works and how it turns ratings into a predicted game margin

### Takeaway
The four main public models are KenPom, Torvik, Haslametrics and EvanMiya. Three of them (KenPom, Torvik, Haslametrics) are team-level, opponent-adjusted efficiency models (points per 100 possessions plus tempo). They differ mainly in recency weighting, blowout and garbage-time handling, and preseason priors. EvanMiya is the outlier: it builds team strength from player-level Bayesian RAPM (BPR) and adjusts for injuries. All of them predict a game the same basic way: expected points per possession for each side × expected possessions, plus a home-court term. The newest notable public system, Silver Bulletin's COOPER (March 2026), is Elo-based instead.

### Cited Findings

**KenPom (Ken Pomeroy)**
- First published in 2003. Built on a Pythagorean-expectation framework with adjustments. As of 2011, per Nate Silver/NYT, it picked winners 73% of the time, 2 percentage points better than RPI — [Wikipedia](https://en.wikipedia.org/wiki/Pomeroy_College_Basketball_Ratings)
- 2016 methodology update (post dated Oct 4, 2016). The "Pyth" column was replaced by AdjEM (adjusted efficiency margin = AdjO − AdjD), and SOS and conference measures moved to the new additive scale. Pomeroy said the old method of averaging opponents' ratings made SOS far too sensitive to small differences at the bottom (e.g., playing the #350 vs. #351 team) — [KenPom, "Ratings methodology update" (via search excerpt)](https://kenpom.com/blog/ratings-methodology-update/)
- The same post says the ratings used a **flat 3.75-point home-court advantage (HCA)** for every game. Pomeroy called this "probably a bit high": it was the value that best calibrated predictions over the past 15 seasons, while HCA had been on "a subtle decline." He named site-specific HCA a priority for the next season — [KenPom (via search excerpt)](https://kenpom.com/blog/ratings-methodology-update/)
- The older "Ratings Explanation" page applies HCA multiplicatively rather than in points: +1.4% to the home team's offensive efficiency and the visitor's defensive efficiency, and −1.4% to the opposite parameters — [KenPom Ratings Explanation (via search excerpt)](https://kenpom.com/blog/ratings-explanation/)
- Adjustment mechanics as described secondhand: each game's raw offensive efficiency × national average ÷ opponent's AdjD, then averaged with more weight on recent games. Possessions ≈ FGA − OReb + TO + 0.475×FTA. The same source says log5 on Pythagorean win% (exponent 10.25) is used for win probability. **Grokipedia is unreliable**: several of its citations do not support its claims, and it appears to mix in Torvik-style details — [Grokipedia](https://grokipedia.com/page/pomeroy_college_basketball_ratings)
- **Preseason prior decay:** the preseason rating's weight falls through the season and **goes to zero after a team's 27th D-I game**. The FAQ, quoted secondhand, says the weighting was set by historical testing so the prior neither holds a team back nor props it up. Other outlets give a calendar endpoint instead: NCAA.com says "Jan. 23" (2021-22), and the Daily Hoosier says "well into January" — [NCAA.com](https://www.ncaa.com/news/basketball-men/article/2021-12-31/mens-college-basketball-national-championship-history-heres-where-recent); [Daily Hoosier](https://www.thedailyhoosier.com/popular-college-basketball-advanced-statistical-site-kenpom-publishes-2024-25-rankings/); [KenPom FAQ](https://kenpom.com/blog/pomeroy-ratings-faq/)
- HCA estimated from point spreads (KenPom's "Mining point spread data"): the season-average HCA implied by lines fell from **3.68 (2014) to 3.23 (2017), then 3.30 (2018)** — [KenPom (via search excerpt)](https://kenpom.com/blog/mining-point-spread-data-home-court-advantage/)
- Site-specific HCA post: the 2002–2009 average was 3.75 points, with a national decline since — [KenPom (via search excerpt)](https://kenpom.com/blog/how-to-measure-home-court-advantage/). A secondary source says Pomeroy publishes per-team HCA values each season, computed from net scoring margins over each team's last 60 conference games — [Hoot State](https://www.hootstate.com/p/kennesaw-state-home-court)
- Simple practitioner conversion: neutral-court spread ≈ ΔAdjEM × 0.68, i.e., about 68 possessions per game (a 10-point AdjEM gap ≈ 6.8 points). The author says this is for visualizing matchups, not for beating the market, and that "point spreads are better" — [Figure It Out Sports Betting](https://figureitoutsportsbetting.substack.com/p/how-to-turn-free-kenpom-efficiency)
- Four Factors and Luck: Luck = actual record minus the record expected from efficiency margin. It does not feed the core rating — [Grokipedia (low reliability)](https://grokipedia.com/page/pomeroy_college_basketball_ratings)

**Bart Torvik T-Rank (barttorvik.com)**
- Per-game adjustment: Game AdjOE = PPP_off / (Opp AdjDE / avg PPP), and Game AdjDE = PPP_def / (Opp AdjOE / avg PPP). Venue scales the opponent figure by **1.4%** (×0.986 on the road, ×1.014 at home). Worked example: scoring 110 against a 90.0 AdjDE opponent rates 122.2 neutral, 124.0 road, 120.5 home. The process iterates to convergence (~150 passes late in the season). Season AdjOE and AdjDE are weighted averages of the game values — [T-Rank FAQ](http://adamcwisports.blogspot.com/p/every-possession-counts.html)
- **Barthag** = Pythagorean expectation with **exponent 11.5** (probability of beating an average D-I team). Head-to-head win probability uses log5 on two Barthags. A 2022 comment says win probability comes directly from venue-adjusted efficiencies via each team's Pythagorean expectation — [T-Rank FAQ](http://adamcwisports.blogspot.com/p/every-possession-counts.html)
- **Game prediction** (2019 comment): expected PPP for each team = its AdjOE scaled by the opponent's AdjDE relative to average. Expected possessions = adjusted tempos combined the same multiplicative way. Expected points = PPP × possessions. Bart noted the cover probability at the posted spread is ~50% — [T-Rank FAQ](http://adamcwisports.blogspot.com/p/every-possession-counts.html)
- **Recency:** games from the last 40 days count 100%. Weight then drops 1% per day until day 80, and games older than 80 days count 60% — [T-Rank FAQ](http://adamcwisports.blogspot.com/p/every-possession-counts.html); confirmed by [Covers (updated Jul 28, 2026)](https://www.covers.com/ncaab/what-are-torvik-ratings)
- **Blowout discount:** applies when the margin is >10 and the Barthag gap exceeds a threshold. For margins ≥20, the discount = (higher Barthag − lower Barthag − 0.5) × 2. Example: .800 vs .200 with a 20-point win → the game counts 80% — [T-Rank FAQ](http://adamcwisports.blogspot.com/p/every-possession-counts.html)
- **GameScript +/-** (2018): a play-by-play measure of a team's average lead or deficit. It is "locked" once the game is no longer in question, to strip garbage-time distortion — [T-Rank FAQ](http://adamcwisports.blogspot.com/p/every-possession-counts.html)
- **Preseason prior** is phased out once a team has played 13 *adjusted* games, which is typically 15–16 real games because of down-weighting. Bart has sometimes manually changed the preseason component mid-season for major injuries (2022 comment) — [T-Rank FAQ](http://adamcwisports.blogspot.com/p/every-possession-counts.html)
- **Injuries are not factored** into the ratings — [T-Rank FAQ](http://adamcwisports.blogspot.com/p/every-possession-counts.html). The PRPG! player metric (Points over Replacement Per adjusted Game) can be used to estimate a missing player's impact by hand. The site also allows custom date-range filtering of ratings — [Covers](https://www.covers.com/ncaab/what-are-torvik-ratings)
- Site history: began in 2014-15, with earlier seasons rerun retroactively. Bart Torvik is a lawyer, and the ratings were first created around 2008 — [T-Rank FAQ](http://adamcwisports.blogspot.com/p/every-possession-counts.html); [Covers](https://www.covers.com/ncaab/what-are-torvik-ratings)

**Haslametrics (Erik Haslam)**
- Haslam is an electrical engineer from Wisconsin, and the site dates from 2014. He explicitly rejects Dean Oliver's Four Factors and regression on single-team, single-season samples. Instead he models **shot volume, shot location and shot success** (3PT / mid-range / near-proximity), with a "Prox" scale from 1.0 (all close shots) to 3.0 (all threes). He also tracks FT rate, points within 10 s of a steal, points within 5 s of an offensive rebound, and trips upcourt — [Haslametrics About](https://haslametrics.com/about.php)
- **Garbage time:** play-by-play is used for >90% of games. Data after a game becomes "analytically final" (unpublished formula) is excluded, which removes bench minutes when the lead is out of reach — [Haslametrics About](https://haslametrics.com/about.php)
- The default ratings are time-dependent (recent games weighted more; decay rate unpublished). Momentum metrics compare the last 4–8 games with the full season. Preseason baselines (since 2020-21) use program prestige, last season's ratings, returning players, transfers, recruiting and coaching changes. No HCA point value or prediction formula is published — [Haslametrics About](https://haslametrics.com/about.php)

**EvanMiya (Evan Miyakawa) — BPR**
- **BPR** (post of Oct 20, 2025) is Bayesian RAPM. Expected points per possession = intercept (~104 pts/100 poss + HCA when applicable) + Σ(offensive BPR of the 5 offensive players) − Σ(defensive BPR of the 5 defenders). It uses Bayesian linear regression with player-specific prior means and variances. Each player's **Box BPR** (a college-specific box plus-minus trained on 4-year RAPM) is the prior mean; box stats carry an equivalent R² of ~66% on offense and ~59% on defense, and "more than half" of the final weight for most players. The preseason prior keeps ~15% of the weight by season's end. Separate preseason models exist for transfers and returners (added 2025). Data goes back to 2009-10. Scale: +4 ≈ average high-major starter, +7 ≈ top-50 player, >+10 ≈ best player in the country — [EvanMiya BPR](https://blog.evanmiya.com/p/bayesian-performance-rating)
- **Game predictions:** baseline offensive and defensive efficiency, plus a 2023-24 overhaul adding an opponent-competition adjustment, an opponent-tempo adjustment, recent form and a consistency term (which mainly affects uncertainty). They also include HCA, expected possessions from estimated tempo, and **adjustments for currently injured players** in near-term games. Preseason projections are built from player-level impact projections — [EvanMiya Game Predictions Strategy (updated Oct 30, 2025)](https://blog.evanmiya.com/i/138347906/backtesting)

**ESPN BPI (brief)**
- Forward-looking neutral-court margin and win probability. Inputs: all D-I scores, site, pace, opponent strength, and **whether any of a team's top-5 minutes players was missing**. Games missing a key player are down-weighted in proportion to that player's minutes. It also uses **rest days, travel distance and altitude**, and down-weights outlier games. Preseason BPI uses player and coach inputs, with recruiting grades standing in for departed players — [ESPN BPI explained](https://www.espn.com/mens-college-basketball/story/_/id/7561413/bpi-college-basketball-power-index-explained); [ESPN BPI & SOR](https://www.espn.com/blog/statsinfo/post/_/id/125994/bpi-and-strength-of-record-what-are-they-and-how-are-they-derived) (both via search excerpts)

**COOPER (Silver Bulletin / Nate Silver, Mar 10, 2026; newest notable public system)**
- Elo-based and "profoundly Bayesian." Margin of victory enters **linearly with no diminishing returns**, plus a win bonus worth 6 points of margin measured against the pre-game win probability. K = 55, rising to as much as 110 early in the season and declining until about game 15. Each game's weight is inversely proportional to its projected SD, so close games, conference games and NCAA tournament games count more. Priors come from the AP and Coaches polls, the prior year-end rating and conference strength, with 30% reversion to the conference mean in the offseason. **Team-specific HCA** carries over fully between seasons (Purdue ≈ +2 above the D-I average). Travel = 5 × miles^(1/3) Elo. Conversion: **28.5 Elo per point** of margin for men. Margin distribution is **fat-tailed**, with a larger SD in lopsided and low-stakes games — [Silver Bulletin](https://www.natesilver.net/p/introducing-cooper-silver-bulletins)
- Regular-season COOPER does not model injuries; only the tournament forecast does, using SOS-adjusted Win Shares, with top players worth 7–10 points vs. replacement. The tournament composite = 5/8 COOPER + 3/8 Pomeroy, with KenPom rescaled to COOPER's mean and SD. The only accuracy claim: picks winners ~1% more often than its predecessor (SBCB). No MAE/ATS/Vegas comparison is given — [Silver Bulletin](https://www.natesilver.net/p/introducing-cooper-silver-bulletins)

**Other newer / ML-style public efforts**
- ShotQuality uses computer-vision and player-location data to grade shot selection rather than makes; its betting content mostly calls for regression toward expected shooting. The only ATS evidence found is promotional: "14-0 ATS in the 2021 NCAA Tournament second round" — [HoopsHQ author page](https://www.hoopshq.com/author/justinperri/page/3); [RotoGrinders](https://rotogrinders.com/grids/shotquality-advanced-analytics-prop-betting-model-4080623)
- Hobbyist ML: a 2020-era LightGBM walkthrough reported model MAE 9.09 vs. **closing-line MAE 8.41** on its test set — [Towards Data Science](https://towardsdatascience.com/guide-to-building-a-college-basketball-machine-learning-model-in-python-1c70b83acb51/). Open-source repos aim to benchmark against closing lines but report no verified results. One reports 0 eligible games for lack of timestamped closing quotes — [GitHub coreyw7/CBB-predictor](https://github.com/coreyw7/CBB-predictor); [GitHub paapa-kusi/cbb-pregame-forecast](https://github.com/paapa-kusi/cbb-pregame-forecast)

### Inferences
- Approximate KenPom/Torvik game formula (multiplicative form, consistent with Torvik's documented method):
  - Poss = AdjT_A × AdjT_B / avgT
  - PPP_A = AdjO_A × AdjD_B / avgEff, and PPP_B = AdjO_B × AdjD_A / avgEff
  - Margin = (PPP_A − PPP_B) × Poss / 100 ± HCA
  - The user's additive shorthand, (AdjEM_A − AdjEM_B) × Poss / 100 + HCA, is close to this except in extreme mismatches. KenPom's 2016 move to an additive AdjEM scale suggests its internal prediction may now be additive. That is unconfirmed (see Gaps).
- The systems differ most in exactly the places a market-beating model would exploit:
  - Torvik: 40/80-day recency taper plus blowout discount.
  - KenPom: slow prior decay (to game 27) and comparatively mild recency weighting.
  - Haslametrics: hard truncation of garbage time plus a shot-location model.
  - EvanMiya: player-level ratings, so it responds immediately to injuries and lineup changes.
  - COOPER: Elo with linear MOV.
  This variety is why blends beat any single model (see Q2).
- COOPER's travel term: 1,000 miles → 5 × 10 = 50 Elo ≈ 1.75 points at 28.5 Elo/pt; 500 miles ≈ 1.4 points. This is my arithmetic from its published parameters.

### Gaps
- The exact current KenPom prediction formula, the SD used for win probability (often quoted as ~11 points; a 2022 Torvik FAQ commenter asked about 11 and Bart did not confirm it), the current default HCA and the recency-weighting schedule could not be verified, because kenpom.com returned 403. KenPom's HCA after 2018 is not sourced here; it moved to per-team values at some point (Hoot State).
- A KenPom blog excerpt reportedly says the score-margin correlation (in a garbage-time context) reaches zero "by 18 points," but I could not pin down the URL or context.
- Sagarin (including the "Predictor"), Massey, Dunkel, TeamRankings and NCAA NET: no methodology source was retrieved this session. Unverified background, not sourced here: NET has since 2020-21 used a Team Value Index plus adjusted net efficiency, Sagarin publishes several rating variants, and Massey uses least-squares/Bayesian margin ratings. These should be verified before use.
- Haslametrics' HCA value, decay rate and prediction formula are unpublished.

## Q2. How accurate are public systems straight-up, by MAE, and ATS vs. the closing line?

### Takeaway
On the evidence found, the market line has the lowest error, but the best public models are within a few tenths of a point of it. KenPom and EvanMiya are essentially tied, and Torvik is slightly behind. A blend of models beats each one alone. No audited, multi-season source shows any public model beating the *closing* spread ATS at a profitable rate. The ATS claims that exist are small-sample, graded against the opener, or self-reported.

### Cited Findings
- **The Prediction Tracker (Todd Beck)**, NCAA basketball page, season label and as-of date unclear from the excerpt: "Line" MAE ≈ **8.98** (bias ≈ +0.23), "Opening Line" MAE ≈ **9.02** with 72.9% straight-up. DRatings, ESPN BPI and TeamRankings sit at roughly **9.1–9.2** MAE. Definitions: MAE = average |prediction − actual|, and bias = average signed difference — [Prediction Tracker bbresults (via search excerpt; direct fetch 403)](https://www.thepredictiontracker.com/bbresults.php)
- Another undated Prediction Tracker excerpt reports Pi-Ratings MAE 8.84, Massey 9.29 and Computer Adjusted Line 9.36, with no closing line shown. The excerpt does not make clear whether this table is basketball or an early-season snapshot, so **treat it as unverified** — [Prediction Tracker (via search excerpt)](https://www.thepredictiontracker.com/bbresults.php)
- An analysis of Prediction Tracker across sports found the *average of computer predictions* had lower absolute error than the closing line. The author attributed this to line movement from one-sided betting. The study is not CBB-specific — [jstoetz analysis](http://jstoetz.com/prediction-tracker.html)
- **EvanMiya "CBB Supercomputers Square Off"** (Oct 6, 2026), the best recent head-to-head: >17,000 games over 2023-24, 2024-25 and 2025-26 where all three models logged pre-game predictions.
  - **KenPom narrowly best on MAE.** EvanMiya is 0.004 behind (~23 points of total error per season), with a slight RMSE edge.
  - **Torvik trails KenPom by ~400 points of total absolute error per season.**
  - RMSE ≈ 11.4. Baselines: "every game even" RMSE = 15.6; HCA only ≈ 14.7.
  - Models explained ~41% of spread variance in 2025-26.
  - EvanMiya's home bias is only +0.067 pts/game.
  - **Optimal blend: 45% EvanMiya / 35% KenPom / 20% Torvik.** The blend beat every single model, and out-of-sample (fit on 2 seasons, test on the 3rd) gave similar weights.
  - Haslametrics was excluded for lack of historical logs. **No comparison to Vegas lines.**
  — [EvanMiya blog](https://blog.evanmiya.com/p/which-cbb-supercomputer-should-you)
- **Big Ten 2024-25 regular season (n = 180)**, vs. a Vegas line posted ~24 h before tip (not strictly the close):

  | Metric | KenPom | Torvik | Vegas |
  |---|---|---|---|
  | SD of error | 12.30 | 12.27 | **12.22** |
  | Sum of absolute errors | 1,715.9 (MAE ≈ 9.53) | 1,729.0 (≈ 9.61) | **1,699 (≈ 9.44)** |
  | r² vs. actual | 0.161 | 0.168 | **0.170** |
  | Regression slope | 0.895 | 0.855 | 0.964 |

  ATS: **KenPom 98-82 (54.4%), Torvik 91-89 (50.6%)**. Model vs. line: KenPom r² = 0.94 (slope 0.924), Torvik r² = 0.92 (slope 0.852). Over 2004–2025 (n ≈ 83,000), the SD of final margin around the spread was **10.34** — [Dr. Green and White blog](https://drgreenandwhite.blogspot.com/2025/05/kenpom-versus-torvik.html); [Spartans Illustrated](https://spartansillustrated.com/articles/dr-green-and-white-s-basketball-analysis-kenpom-versus-torvik)
- Straight-up: opening Vegas line 72.7% winners vs. KenPom 72.2% and Sagarin 72.3% (season not specified in the excerpt) — [Talisman Red](https://talismanred.com/ratings/hoops/explanation.shtml)
- **EvanMiya self-reported backtest** since 2020-21: predictions regenerated day by day, graded against lines at game start (Caesars/DraftKings, effectively closing), with **no historical injury adjustments**.
  - "Best bets" (confidence ≥ 1.0) average ~**+33 units/season** at −110 (break-even 52.4%).
  - **65.2% of best bets fall in the first 30 days of the season**, and most are underdogs.
  - Spread predictions performed much better than totals.
  - Exact win% and sample sizes appear only in images.
  — [EvanMiya Game Predictions Strategy](https://blog.evanmiya.com/i/138347906/backtesting)
- TeamRankings' official picks went **52.1% ATS** over all games (2020 FAQ) — [TeamRankings](https://www.teamrankings.com/blog/ncaa-basketball/betting-predictions-faq)
- Low-quality claims to discount:
  - "KenPom ~60% ATS," with no sample — [PointSpreads](https://pointspreads.com/guides/kenpom-betting-system-guide/)
  - A "71% ATS" KenPom fade signal, graded against the **opener** — (search excerpt; [GitHub smileytr25/NCAA](https://github.com/smileytr25/NCAA))
  - A vendor's "62% on spreads," unverified — (search excerpt; [Contra](https://contra.com/p/kgRWWQRb-machine-learning-for-sports-betting-ncaa-college-basketball))

### Inferences
- The market line's MAE advantage over top public models looks like roughly 0.1–0.2 points per game: Prediction Tracker ~8.98 vs. ~9.1–9.2, and Big Ten ~9.44 vs. ~9.53/9.61. KenPom's edge over Torvik works out to ~0.07 pts MAE per game (400 points ÷ ~5,700 games/season).
- Regression slopes of actual margin on predicted margin below 1 (KenPom 0.895, Torvik 0.855 vs. Vegas 0.964) suggest the raw model spreads are slightly too extreme. Shrinking model margins toward zero, or toward the line, should cut error, especially for Torvik. This is from one 180-game sample, so validate on a large dataset.
- With the SD of (margin − spread) at ~10.3–11.4, a 1-point edge vs. the close is worth only ~3–4 percentage points of cover probability. A public model that sits within ~1 point of the close on most games cannot be profitable without pinpointing where the market is wrong.
- EvanMiya's concentration of edges in the first 30 days fits the view that public-model value, if any, sits in the early season, when priors and roster turnover dominate. It is self-reported and needs independent verification.

### Gaps
- I could not retrieve the full Prediction Tracker CBB tables (403): per-system ATS%, MAE, MSE and game counts for KenPom ("Pomeroy"), Sagarin, Massey, Torvik, Haslametrics, BPI, Dunkel, TeamRankings, and "Line" vs. "Opening Line" by season. Fetch https://www.thepredictiontracker.com/bbresults.php manually (it also has prior-year archives).
- I found no independent, multi-season audit of KenPom/Torvik/Haslametrics/EvanMiya ATS against true closing lines.
- I found no MAE comparison of BPI/Sagarin/Massey vs. KenPom for 2024-2026 beyond the Prediction Tracker excerpt.

## Q3. Do books use these models, and have public-model edges been arbitraged away?

### Takeaway
Yes, qualitatively. Oddsmakers and the betting market openly treat KenPom (and Sagarin) as major inputs, especially for totals. Early lines that strayed from Pomeroy's numbers were bet back toward them. The consensus, including from a leading Vegas oddsmaker, is that the market now incorporates these numbers and is better than any one of them. Evidence that books mechanically set openers from KenPom or Torvik is anecdotal.

### Cited Findings
- ESPN Chalk feature (c. March 2017):
  - Westgate SuperBook oddsmaker **Ed Salmons** called Pomeroy the single biggest influencer of the CBB betting market in the last decade "and probably ever," and said he uses the site often. He also said: **"His stuff is great, but the market is still better."**
  - A syndicate-affiliated pro called Pomeroy's influence "profound," especially for **totals**. When offshore books posted early totals, bettors raced to move them toward Pomeroy's projections, and oddsmakers increasingly used his projections to set totals.
  - The article says the edge from betting Pomeroy's numbers against the market "appears to have been reduced or even eliminated altogether."
  - Pomeroy himself does not gamble.
  — [ESPN (via search excerpts; page rendered empty)](https://www.espn.com/chalk/story/_/id/19045118/college-basketball-how-ken-pomeroy-former-weatherman-changed-cbb-betting-market)
- Ken Pomeroy and Jeff Sagarin "have a massive influence on the college basketball betting markets; both in relation to sides and totals" — [GamingToday](https://www.gamingtoday.com/news/tips-on-how-to-beat-ncaa-basketball-totals/)
- Claims that books "actually use KenPom to come up with opening lines" come from a tipster site (~2019) with no sourcing — [TheOddsBreakers](https://theoddsbreakers.com/kenpom/). A Grokipedia claim that Salmons' openers rarely differ from KenPom by more than a possession is unsourced and unreliable — [Grokipedia](https://grokipedia.com/page/pomeroy_college_basketball_ratings)
- Model-to-line agreement is very high: r² of KenPom spreads vs. Vegas lines = 0.94 and Torvik = 0.92 (Big Ten 2024-25) — [Dr. Green and White](https://drgreenandwhite.blogspot.com/2025/05/kenpom-versus-torvik.html). A Dec 2026 game preview describes oddsmakers and the analytics models as seeing a game "through nearly identical lenses" — [Pack Insider](https://packinsider.com/2026/12/01/nc-state-south-carolina-basketball-betting-odds-predictions-2026/)
- Public models disagree with each other on totals. Example: for Florida vs. Houston, KenPom's projected total was 2.5 over the market and Torvik's 2.5 under — [Sports Betting Dime](https://www.sportsbettingdime.com/news/college-basketball/final-florida-vs-houston-odds-score-predictions-how-to-watch/)
- The Big Ten analyst concludes that Vegas is the best predictor and that Torvik's main use is **forecasting where Vegas lines will be**, rather than beating them — [Spartans Illustrated](https://spartansillustrated.com/articles/dr-green-and-white-s-basketball-analysis-kenpom-versus-torvik)
- Sharp bettors reportedly use Torvik "constantly"; Covers says neither Torvik nor KenPom is a standalone betting system — [Covers](https://www.covers.com/ncaab/what-are-torvik-ratings)
- Silver Bulletin's own tournament forecast blends in KenPom at 3/8 weight, so other public models now incorporate KenPom directly — [Silver Bulletin](https://www.natesilver.net/p/introducing-cooper-silver-bulletins)

### Inferences
- Because KenPom, Torvik and BPI are free or cheap and the market correlates with them at r² ≈ 0.92–0.94, any information they hold is almost certainly priced into closing lines. Residual value is more likely in:
  - *timing*: betting soon after lines open, before they move toward the consensus model number, which is closing-line value rather than outcome prediction;
  - information the models structurally lack, such as injuries, lineups and garbage-time-free efficiency.
- Totals appear to have been the market KenPom moved most historically. Model disagreement on totals (±2.5 points) also suggests totals remain less "consensus-anchored" than sides.

### Gaps
- I found no quantitative study (e.g., an event study) of lines moving after daily KenPom/Torvik updates, and no current (2024-2026) sportsbook statement on how CBB openers are built.
- I could not retrieve the date and full text of the ESPN article. The ID and content (the Arizona–Saint Mary's tournament example) are consistent with March 2017.

## Q4. Known weaknesses of public models vs. the market

### Takeaway
The documented weak spots are:
- early-season priors and transfer-portal roster churn;
- no injury or lineup information in KenPom and Torvik;
- inconsistent treatment of garbage time and blowouts;
- luck-driven inputs, especially opponent 3P% and close-game outcomes;
- a declining, venue-specific HCA that a flat constant misprices;
- slightly over-extreme margins (regression slopes < 1).
Each is a candidate feature or correction for a model aimed at the close.

### Cited Findings
- **Priors and early season:** KenPom's prior persists until about game 27 — [KenPom FAQ via Daily Hoosier](https://www.thedailyhoosier.com/popular-college-basketball-advanced-statistical-site-kenpom-publishes-2024-25-rankings/). Torvik's prior lasts ~13 adjusted (15–16 real) games — [T-Rank FAQ](http://adamcwisports.blogspot.com/p/every-possession-counts.html). EvanMiya's prior keeps ~15% weight at season's end — [EvanMiya BPR](https://blog.evanmiya.com/p/bayesian-performance-rating). COOPER's K-factor is doubled early and declines to game ~15 — [Silver Bulletin](https://www.natesilver.net/p/introducing-cooper-silver-bulletins). EvanMiya's best bets cluster in the first 30 days (65.2%) — [EvanMiya](https://blog.evanmiya.com/i/138347906/backtesting)
- **Preseason ranking accuracy varies by year:** KenPom was clearly best in 2023-24, tied with EvanMiya in 2024-25, and EvanMiya led in 2025-26. No stable blend was found for preseason ranks — [EvanMiya](https://blog.evanmiya.com/p/which-cbb-supercomputer-should-you)
- **Transfer portal:** a one-author Elo study (Dec 2026) found a +1 SD team portal rating associated with ~+17 Elo gained in the first month beyond preseason Elo and recruiting, possibly partly double-counted — [Beyond the Score](https://beyondthescoresports.substack.com/p/what-has-changed-in-one-month-of). EvanMiya added separate transfer vs. returner preseason models in 2025 because transfers lean more on box stats — [EvanMiya BPR](https://blog.evanmiya.com/p/bayesian-performance-rating)
- **Injuries:** T-Rank does not factor them in — [T-Rank FAQ](http://adamcwisports.blogspot.com/p/every-possession-counts.html). Regular-season COOPER does not model them — [Silver Bulletin](https://www.natesilver.net/p/introducing-cooper-silver-bulletins). BPI and EvanMiya do — [ESPN BPI](https://www.espn.com/mens-college-basketball/story/_/id/7561413/bpi-college-basketball-power-index-explained); [EvanMiya](https://blog.evanmiya.com/i/138347906/backtesting)
- **Garbage time and blowouts:** handled differently by each system.
  - Torvik: GameScript lock plus blowout discount — [T-Rank FAQ](http://adamcwisports.blogspot.com/p/every-possession-counts.html)
  - Haslametrics: excludes post-"analytically final" data — [Haslametrics](https://haslametrics.com/about.php)
  - COOPER: deliberately linear MOV with no diminishing returns — [Silver Bulletin](https://www.natesilver.net/p/introducing-cooper-silver-bulletins)
- **Opponent 3P% is mostly luck:** Pomeroy found weak year-to-year correlation in 3P% allowed. Defenses control *volume* of opponent threes (which correlates half-to-half) far more than *percentage* — [vuhoops summary](https://www.vuhoops.com/2013/11/28/5154062/playing-the-lottery); [SI / Luke Winn 2012](https://www.si.com/more-sports/2012/05/14/defending-three). A 2013 follow-up found some real signal (19 teams beyond 3 SD) but said variance explains much of the top results — [KenPom "One last post on 3P% defense"](https://kenpom.com/blog/one-last-post-on-3p-defense/). In March 2026 Pomeroy attributed Purdue's poor defensive numbers partly to luck, since opponents shot 44.9% from three in its eight losses — [Defector](https://defector.com/march-madnesss-phony-rules-were-made-to-be-broken)
- **Close-game luck:** KenPom's Luck stat measures record vs. efficiency-expected record — [Grokipedia (low reliability)](https://grokipedia.com/page/pomeroy_college_basketball_ratings). Torvik notes that teams like Saint Mary's and Rutgers ranked high on per-possession play despite close-game bad luck (2023) — [T-Rank FAQ](http://adamcwisports.blogspot.com/p/every-possession-counts.html)
- **HCA drift:**
  - The flat 3.75 was "probably a bit high" — [KenPom](https://kenpom.com/blog/ratings-methodology-update/)
  - Spread-implied HCA was 3.23–3.30 in 2017–18 — [KenPom](https://kenpom.com/blog/mining-point-spread-data-home-court-advantage/)
  - In 2020-21 (limited fans) home teams won 57.3%, the lowest since 1996-97 — [CBS Sports](https://www.cbssports.com/college-basketball/news/how-the-home-court-advantage-in-college-basketball-is-shrinking-this-season-due-to-fewer-fans-at-games)
  - A less-established 2026 source puts home win rates at 60–64% in 2024–26 vs. 64–68% in 2000–2019, with books using ~3.5–4.5 points — [Olympus Bets (low reliability)](https://app.olympus-bets.com/guides/home-court-advantage)
- **Over-extreme margins:** regression slopes of actual on predicted were KenPom 0.895 and Torvik 0.855, vs. Vegas 0.964 — [Dr. Green and White](https://drgreenandwhite.blogspot.com/2025/05/kenpom-versus-torvik.html)
- **Tempo assumptions:** EvanMiya added an "opponent tempo adjustment," i.e., teams perform differently at different paces — [EvanMiya](https://blog.evanmiya.com/i/138347906/backtesting). COOPER's exchange rate varies with projected pace — [Silver Bulletin](https://www.natesilver.net/p/introducing-cooper-silver-bulletins)
- **Tournament favorites:** NCAA tournament spreads are often shaded against favorites — [SI 2022](https://www.si.com/betting/2022/03/15/march-madness-top-seeds-against-the-spread)

### Inferences
- A model targeting the close should:
  - regress opponent 3P% (and probably own 3P%) toward expectation, using attempt rates rather than makes, as Haslametrics' shot-location and ShotQuality-style approaches do;
  - use team- or venue-specific HCA of about 3–3.5 points on average, not 3.75 or more;
  - strip garbage time;
  - shrink predicted margins;
  - build early-season priors from player-level returning and transfer production.
  These are exactly the dimensions where the major public models disagree.

### Gaps
- I found no published quantification of how much each weakness costs vs. the close: for example, MAE by month, MAE in games with key injuries, or error by team-turnover level.

## Q5. What adjustments do sharp bettors make on top of public ratings?

### Takeaway
The sourced evidence points to these overlays:
1. Player-level injury and availability adjustments (PRPG, BPR, BPI-style down-weighting of games a player missed);
2. blending several models;
3. regressing luck-prone shooting;
4. rest, travel and altitude;
5. venue-specific HCA;
6. measuring success by closing-line value rather than win rate.
Disagreement with the market should be treated as a flag to investigate, not as an automatic bet.

### Cited Findings
- **Blending:** 45/35/20 EvanMiya/KenPom/Torvik beat each component, out of sample as well — [EvanMiya](https://blog.evanmiya.com/p/which-cbb-supercomputer-should-you). Silver Bulletin blends COOPER 5/8 with KenPom 3/8, rescaling KenPom's mean and SD first — [Silver Bulletin](https://www.natesilver.net/p/introducing-cooper-silver-bulletins). A hobbyist converts ShotQuality metrics into a rating and averages it with KenPom — (search excerpt; [Substack](https://mrussauthentic.substack.com/p/college-basketball-betting-the-windows))
- **Injuries and players:**
  - PRPG! estimates how much a missing player hurts a team — [Covers](https://www.covers.com/ncaab/what-are-torvik-ratings)
  - Top players are worth 7–10 points of margin vs. replacement — [Silver Bulletin](https://www.natesilver.net/p/introducing-cooper-silver-bulletins)
  - BPI down-weights games in which a top-5-minutes player was missing, in proportion to his minutes — [ESPN BPI](https://www.espn.com/mens-college-basketball/story/_/id/7561413/bpi-college-basketball-power-index-explained)
  - EvanMiya adjusts near-term predictions for currently injured players — [EvanMiya](https://blog.evanmiya.com/i/138347906/backtesting)
- **Rest, travel, altitude:** BPI includes days of rest, travel-distance difference and high-altitude effects — [ESPN BPI](https://www.espn.com/mens-college-basketball/story/_/id/7561413/bpi-college-basketball-power-index-explained). COOPER uses travel = 5 × miles^(1/3) Elo and says the effect has shrunk over time — [Silver Bulletin](https://www.natesilver.net/p/introducing-cooper-silver-bulletins)
- **Model vs. line disagreement:** when KenPom's spread differed from the final Vegas line by ≥2 points, the underdog won, covered or pushed 64% of the time. This is a single-season study (c. 2017-18) — [Bleacher Report](https://bleacherreport.com/articles/2823180-dont-destroy-your-march-madness-brackets-bets-by-trusting-these-numbers)
- **CLV as the validation metric:** an open-source CBB mispricing screener (KenPom/Torvik vs. lines) measures closing-line value, i.e., points the line moves toward the play before tip. It treats consistently positive average CLV as the most reliable sign of real value — [GitHub wheehawk/CBB_Mispricing](https://github.com/wheehawk/CBB_Mispricing)
- **Shot-quality regression:** ShotQuality-based betting content projects positive and negative regression for teams whose shooting results diverge from shot quality — (search excerpt; [HoopsHQ](https://www.hoopshq.com/?p=4867))
- **Torvik custom date ranges** ("Today's games with these ratings," schedule_mod) let bettors re-run predictions on only recent games, e.g., after a lineup change — [T-Rank FAQ](http://adamcwisports.blogspot.com/p/every-possession-counts.html)

### Inferences
- The overlay with the strongest support is player availability. KenPom and Torvik ignore it, and a single star can swing 7–10 points, so the market's speed in pricing injury news (not the base rating) is where the battle is fought.
- The Bleacher Report "≥2-point disagreement → dog 64%" finding is consistent with the market being right and the model being stale: the line moved for information the model lacked, and the underdog covered. A model's disagreement with the close should therefore be audited by category (injury news, early season, venue) before it is trusted.

### Gaps
- I found no sourced, quantified description of professional syndicates' specific overlays. Matchup factors (e.g., 3PA-rate vs. 3PA-allowed interactions), referee effects and lookahead/letdown spots are discussed anecdotally in betting media, but no rigorous sourced numbers were found in this session.
- I found no public data on how fast CBB lines react to injury news, or on how large the typical opener-to-close move is in CBB.
