# Market Dynamics and Closing-Line Efficiency in NCAA D-I Men's Basketball Spreads

Scope note: notes compiled December 9, 2026. NFL/NBA/soccer evidence is labeled as such. Several key academic papers (Krieger & Fodor 2013; Berkowitz, Depken & Gandar 2015) were available only as abstracts. ScienceDirect, ResearchGate, Towards Data Science and Harvard DASH full texts returned 403/429 errors. Where a finding comes from a search-result snippet and not from a fetched page, it is marked "(snippet only)".

---

## 1. Market structure: market-making books vs. retail (US-regulated) books

### Takeaway
Since about 2020, practitioners have described the CBB market as two tiers. Offshore and Las Vegas market makers (Pinnacle, BetCRIS, Circa) take sharp action into their numbers and set the price. Most US retail books (DraftKings, FanDuel, BetMGM and others) follow those prices and manage risk by limiting individual winning accounts. By 2026, exchange and prediction-market venues (Kalshi, ProphetX) also quote CBB with much lower margins and often post earlier than Pinnacle.

### Cited Findings
- BetCRIS and Pinnacle are the offshore market leaders in CBB. They let sharp bettors bet "into their numbers before any other book on the planet opens." Many US books copy these openers instead of employing top-tier oddsmakers of their own. Circa Sports is the exception: it pays for a strong bookmaking team and posts stronger lines earlier than most operators (Matt Cox, May 19, 2020). — [Three-Man-Weave, "The College Basketball Betting Market: State of the State"](https://www.three-man-weave.com/3mw/the-college-basketball-betting-market)
- The same article calls the "risk mitigation" model (trail the sharp books, turn away winners) the retail model. It names William Hill as a book that bans deep-pocketed sharps and says others are moving toward the same model. Bettors tagged as advantage players can eventually be refused service. — [Three-Man-Weave](https://www.three-man-weave.com/3mw/the-college-basketball-betting-market)
- Rolling Stone reports that some US sportsbooks move their odds "on air," i.e., copy another (often offshore) book's lines. FanDuel admitted to limiting players. DraftKings defended limiting but said it does not profile players as winners or losers (snippet only). — [Rolling Stone](https://www.rollingstone.com/culture/culture-sports/sports-betting-law-draftkings-fanduel-1235158334/)
- **How retail books limit winners (CBS News, updated Oct 26, 2026):**
  - DraftKings' 2023 SEC filing describes "restricting and managing betting limits at the individual customer level" based on customer profiles and risk level.
  - Pro bettor Mike Manning was limited to $25 per bet at DraftKings. At BetMGM he went from betting $1,000–$5,000 per game to $5.
  - Another bettor showed a 49-cent maximum at DraftKings on an NBA Cup bet.
  - Winning bettors are "often capped under $20, and sometimes under 50 cents."
  - FanDuel cited "an assessment of your overall wagering patterns and their impact on our long-term risk position." DraftKings cited "internal risk management purposes."
  - Source: [CBS News via Yahoo, "Betting companies cap winners while lavishing losers with rewards"](https://www.yahoo.com/news/us/articles/betting-companies-cap-winners-while-124120041.html)
- **Prevalence:**
  - The Massachusetts Gaming Commission found 0.64% of MA betting accounts restricted. Winners' limits tended to decrease while losers' limits increased.
  - Massachusetts was the first state to require operators to notify limited bettors and state why.
  - DraftKings says customer-specific limits apply to "less than 0.15% of accounts."
  - Source: [CBS News via Yahoo](https://www.yahoo.com/news/us/articles/betting-companies-cap-winners-while-124120041.html)
- **Circa NCAA Tournament openers:** In 2021 Circa took $10,000 limits on sides for each of the 32 first-round NCAA Tournament games at open, i.e., it took large sharp bets immediately (2021 data). — [Las Vegas Sun](https://lasvegassun.com/blogs/talking-points/2021/mar/14/ncaa-tournament-opening-lines-las-vegas-circa-bets/)
- Market-making books treat sharp bettors as price discovery, while retail books depend on recreational losses and limit sharps (affiliate/secondary sources, snippet only). — [Bodog](https://bodog.com/sports-betting/why-sportsbooks-limit-winning-bettors); [Wagerbird](https://wagerbird.com/learn/market-makers-and-sharp-books)
- Pinnacle does not accept US bettors (snippet only). — [Lakeshore Edge](https://www.lakeshore-edge.com/why-pinnacle)
- **2026 CBB odds-feed snapshot.** The data vendor OddsPapi replayed the February 7, 2026 slate.
  - **Books per game:**
    - Northern Iowa v Bradley (MVC): 157 books, 146 on the moneyline.
    - Auburn v Alabama (SEC): 156 books.
    - NC A&T v Campbell (CAA): 142 books.
    - Morgan St v UMES (MEAC): 124 books.
  - **Distinct prices:** The 146 moneyline quotes on Auburn v Alabama collapsed to 44 distinct price pairs, which suggests heavy line-sharing and copying.
  - **Margins:**
    - Median margin was 5.21%–5.65% across all four fixtures.
    - The tightest moneylines were Prophet Exchange (1.21%–2.00%) and Kalshi (0.99%–2.98%).
    - Pinnacle ranked only 14th–17th by margin on the three larger boards, at 3.84%–3.96%.
  - **Posting times:**
    - DraftKings posted Auburn v Alabama 44.3 h before tip and FanDuel 44.2 h. Pinnacle posted only 7.7 h before tip, at 13:15 UTC on game day.
    - Kalshi opened all four games more than 52 h out.
  - Source: [OddsPapi blog, Oct 19, 2026](https://oddspapi.io/blog/college-basketball-odds-api/)

### Inferences
- The classic view is that Pinnacle/BetCRIS/Circa open and US books copy. The 2026 OddsPapi snapshot complicates it: DK and FD posted a high-profile SEC game about 44 h before tip, while Pinnacle's full-limit board went up the morning of the game. Likely the "first price" is now often a retail or prediction-market number with low limits, and the market-making books' morning board (with real limits) is where sharp price discovery happens. This rests on one vendor's one-day sample. It should be checked against our own odds-history data before modeling around it.
- For a model aiming to beat the close, the practical benchmark is the market-maker close: Pinnacle, Circa, and possibly low-vig exchanges such as Kalshi and ProphetX. Retail closes are largely derivative of it.
- A winning bettor at retail books should expect fast limiting, to well under $100 and often under $25 per bet. Edge in CBB has to be harvested via market makers, exchanges and prediction markets, or across many retail accounts.

### Gaps
- No quantitative source on copy latency: how many seconds or minutes after a Pinnacle/Circa move retail books follow in CBB.
- I found no 2025–2026 source on BetCRIS's or Bookmaker.eu's current role in CBB origination, nor on ESPN Bet/theScore or Caesars specifically.
- I found no Unabated (Captain Jack Andrews / Rufus Peabody), Spanky, or Krackomberger material specific to CBB market structure within the tool budget.

---

## 2. How lines move: steam, sharp money, limits from open to tip

### Takeaway
CBB limits are much lower than NFL/NBA, especially for small conferences: Pinnacle's small-conference spread limits were about one-sixth of full-board limits in a Feb 2026 snapshot. So each sharp bet moves low-profile lines more, and large moves in those games are more likely to carry information. Line movement in Power-6 games grew through about 2017 and then leveled off, which practitioners attribute to books limiting sharps.

### Cited Findings
- **Pinnacle CBB limits, Feb 7, 2026 (units as reported by the vendor; currency not specified):**
  - **Full board (28 fixtures):** posted 13:02–13:37 UTC. Moneyline base limits 1,500–3,211. Main-spread base limits 1,590–5,353.
  - **Small-conference board** (MEAC, SWAC, Southland, Big South, ASUN, NEC; 9 fixtures): posted more than 2 hours later (15:25–15:57 UTC). Moneyline base limits 250–272. Spread base limits 525–555.
  - Pinnacle accepts roughly one-twelfth of the moneyline stake and one-sixth of the spread stake on small-conference games.
  - **Examples:** Wake Forest v Louisville, Marquette v Butler and Quinnipiac v Niagara each had a 3,000 base. Grambling St v Alabama St and SE Louisiana v Houston Christian each had 250.
  - Auburn v Alabama's closing home-leg limit was 4,354. Pinnacle scales up the non-base leg as the price shortens.
  - Source: [OddsPapi blog](https://oddspapi.io/blog/college-basketball-odds-api/)
- Circa reportedly starts with low four-figure limits early in the week that climb closer to game time. Pinnacle NBA limits rise toward tip-off as liquidity deepens (NBA; affiliate/secondary, snippet only, no primary source). — [AgentBets, Pinnacle review](https://agentbets.ai/offshore-sportsbooks/pinnacle/); [AgentBets, best books for sharps](https://agentbets.ai/sharp-betting/best-sportsbooks-for-sharps/)
- Mid-major and lower-tier conference games carry meaningfully smaller limits and wider dispersion across books. Top-25 and primetime CBB games approach NBA regular-season liquidity, and CBB moneylines have the lowest limits of any CBB market (affiliate guides, snippet only). — [OddsIndex CBB guide](https://oddsindex.com/guides/college-basketball-betting-guide); [Wagerbird](https://wagerbird.com/learn/ncaamb-betting-fundamentals)
- Three factors drive line movement: precision of the opening line, precision of bettors' handicapping, and oddsmakers' willingness to move.
  - Average line movement per Power-6 game rose from 2008 through 2017, then leveled off 2017–2020. The author attributes the rise to sharps attacking soft lines and the plateau to books limiting sharp action, which compresses movement. The chart values were not given in text.
  - Low-major conferences are "prone to massive overnight line moves."
  - Before 2019, lines for 9 of 32 conferences (including SWAC and MEAC) were not posted until conference or NCAA tournament play.
  - Source: [Three-Man-Weave](https://www.three-man-weave.com/3mw/the-college-basketball-betting-market)
- Krieger & Fodor (2013, *J. of Economics and Business* 68:70–82, DOI 10.1016/j.jeconbus.2013.04.002): line movements in low-profile CBB games are significantly more likely to reflect information than noise. Low-profile means no power-conference team in the game. Their conclusion: substantial price changes in markets with fewer ordinary traders are more likely information and less likely noise. — [IDEAS/RePEc](https://ideas.repec.org/a/eee/jebusi/v68y2013icp70-82.html)
- **Reverse line movement:** One guide treats movement of 1.5+ points as significant in CBB. Another says reverse line movement is much noisier in lower-volume markets like mid-major CBB and is more often liability management than a sharp signal. The sources conflict (affiliate content, snippet only). — [The Best Bet on Sports](https://www.thebestbetonsports.com/blog/sharp-money-reverse-line-movement-betting-guide); [SafestBettingSites](https://www.safestbettingsites.com/ncaa-basketball/strategy)
- NBA analog: Gandar et al. (1998) examined NBA spread changes from open to close and concluded that informed traders are influential in that market (snippet only, via citation in search results). — [Scilit, "Informed Traders and Price Variations in the Betting Market for Professional Basketball Games"](https://scilit.com/publications/bc99913ef382ff4dbb1d10ec879ddfc9)

### Inferences
- A single max bet at a market maker plausibly moves a small-conference CBB line much more than a high-profile one: limits are about one-sixth as large, and books know informed money is a larger share of handle there (Krieger & Fodor). That makes early low-profile moves more informative, consistent with Krieger & Fodor.
- For model evaluation, a moving line in a low-major game is a stronger signal that the opener was wrong than the same move in a Power-6 TV game. Weighting line moves by game profile may be a useful feature.

### Gaps
- I found no source quantifying points moved per sharp bet in CBB (e.g., "a $X bet at Circa moves a SWAC side by 0.5"), nor typical steam magnitudes.
- I found no primary source (book-published) for 2026 Circa CBB limit schedules or for how limits scale by hours-to-tip in CBB. The Pinnacle numbers above are one day's snapshot.
- I found no verified NFL comparison numbers for limits within budget. Affiliate claims that identified sharps face $200–$1,000 limits at major books are unverified.

---

## 3. Timing of movement and late-arriving information

### Takeaway
I found no study measuring what fraction of CBB open-to-close movement happens early vs. late. The evidence suggests openers are most exploitable, especially early in the season, and that open-to-close moves shrink as the season progresses. Injury and lineup information in CBB arrives late and inconsistently: reports are mandatory only in power conferences and, as of 2026, in the NCAA Tournament.

### Cited Findings
- **TeamRankings, 5 seasons of CBB opening lines** (John Ezekowitz, Feb 16, 2012):
  - The variance of opening-line misses is largest at a team's first game of the season. It falls through the season and levels off around game 14, when conference play begins.
  - Average absolute open-to-close line moves shrink consistently as the season progresses.
  - Lines are sharpest near the end of conference play; early February is the toughest stretch for bettors.
  - An earlier HSAC analysis using closing lines found the miss SD did not shrink much over the season. That implies the closing market corrects early-season opener errors.
  - Source: [TeamRankings blog](https://www.teamrankings.com/blog/ncaa-basketball/vegas-opening-line-data-insights-february-tightens-up)
- **Action Network PRO CBB projections, first five weeks of 2026-27** (Tanner McGrath, Dec 7, 2026):
  - "Betting into openers is better." Unders bet at open beat the close about 70% of the time with nearly 2 points of CLV and about 4% expected ROI.
  - The market is likely inefficient in early-season CBB because of hard-to-price, transfer-heavy rosters.
  - "The correlation between CLV and results in early-season CBB has never been wider."
  - Source: [Yahoo Sports / Action Network](https://sports.yahoo.com/mens-college-basketball/articles/mcgrath-early-returns-action-pro-150008502.html)
- Low-major conferences are "prone to massive overnight line moves." — [Three-Man-Weave](https://www.three-man-weave.com/3mw/the-college-basketball-betting-market)
- **Injury reporting:**
  - The ACC, Big East, Big Ten, Big 12 and SEC already required player availability reports during conference play.
  - The NCAA piloted mandatory availability reports for the 2026 men's and women's D-I tournaments. Reports were due the night before games, with a game-day update; sources conflict on 2 hours vs. 90 minutes before tip.
  - Players are presumed available unless listed "questionable" or "out." Violations can bring penalties for the institution and head coach.
  - The NCAA said it would not extend reporting to other championships in 2025-26 while evaluating the pilot.
  - Sources: [CBS Sports](https://www.cbssports.com/college-basketball/news/ncaa-tournament-injury-reports/); [Legal Sports Report](https://www.legalsportsreport.com/245543/ncaa-to-mandate-injury-reports-for-march-madness-amid-betting-integrity-push/); [NCAA media center](https://www.ncaa.org/news/media-center-ncaa-releases-penalty-and-process-details-for-march-madness-player-availability-reports/); [Covers](https://www.covers.com/industry/ncaa-details-procedures-and-penalties-regarding-march-madness-availability-reporting-march-5-2026)
- **NBA prediction-market analog (2026 arXiv):** the mean Brier score falls from 0.204 at 24 hours before the game to 0.199 at close. Information continues to be priced in during the final day (NBA, not CBB; snippet only). — [arXiv 2606.07811](https://arxiv.org/pdf/2606.07811)

### Inferences
- Openers carry most of the exploitable error in early-season CBB (November–December). Closing lines absorb most of it, so model edges measured against the opener will overstate edge against the close.
- For non-power-conference games, there is no mandatory injury report, so late lineup news (e.g., a star sitting) reaches the market through informal channels near tip. This is a plausible source of late sharp moves and a risk for any model bet early.
- A model that bets openers should be evaluated by CLV specifically, because the early-season results-to-CLV relationship is noisy (McGrath).

### Gaps
- No quantitative breakdown of CBB line movement by time window (e.g., % of total open-to-close movement in the first hour after open, overnight, or the last 2 hours).
- No study isolating overnight (low-limit) openers from full-limit morning lines.
- No data on how often CBB lines move on late lineup news, or the average size of such moves.

---

## 4. Closing-line efficiency: accuracy of CBB closing spreads, and open vs. close

### Takeaway
CBB spread markets are close to efficient on average. The actual margin minus the spread has an SD of roughly 10–10.6 points, with a theoretical floor of about 9.5 points. Academic work finds closing lines more accurate than openers, with the improvement concentrated in low-profile games. Documented biases (heavy favorites, home teams) are small and of disputed exploitability.

### Cited Findings
- **SD of margin around the spread:**
  - A spread-to-moneyline calculator uses SD = 10.6 points for CBB (snippet only). — [Boyd's Bets calculator](https://www.boydsbets.com/spread-to-moneyline-calculator/)
  - A 2020 analysis puts the SD of final margin around expectation at "just about exactly 10 points" (snippet only; full page returned 403). — [The Only Colors, "The Variance of College Basketball"](https://www.theonlycolors.com/2020/4/27/21226073/the-variance-of-college-basketball-how-big-is-it-and-where-does-it-come-from)
  - Ezekowitz estimates the SD of line misses "probably can't get much smaller than 9.5 points" because of inherent randomness. — [TeamRankings](https://www.teamrankings.com/blog/ncaa-basketball/vegas-opening-line-data-insights-february-tightens-up)
- **Open vs. close MAE:** One self-built CBB model write-up reported opening-line MAE of about 8.48 points vs. closing-line MAE of about 8.41. This is a small improvement from a non-peer-reviewed, single-author analysis (snippet only; page returned 403). — [Towards Data Science, "Guide to Building a College Basketball ML Model in Python"](https://towardsdatascience.com/guide-to-building-a-college-basketball-machine-learning-model-in-python-1c70b83acb51/)
- **Krieger & Fodor (2013):** using sportsbook data reportedly spanning 2003–2011, closing lines are more accurate than opening lines in CBB. This result is driven by low-profile games (no power-conference team), which the authors argue disproportionately attract expert bettors (snippet of abstract; sample years not verified on a fetched page). — [ScienceDirect abstract](https://www.sciencedirect.com/science/article/abs/pii/S0148619513000295); [IDEAS/RePEc](https://ideas.repec.org/a/eee/jebusi/v68y2013icp70-82.html)
- **Paul & Weinbach (2005), "Market efficiency and NCAA college basketball gambling":**
  - The overall NCAA basketball market is efficient, with favorite/underdog cover rates near 50% overall and across spread thresholds.
  - Efficiency is higher in games with more pre-game information available.
  - (snippet only) — [ResearchGate](https://www.researchgate.net/publication/226135869_Market_efficiency_and_NCAA_college_basketball_gambling)
- **NCAA Tournament 1996–2019:** the market operates efficiently, with "very little in the way of detectable bias based on seeding" or conference. — [Springer, J. of Economics and Finance (2020), "Efficiency in the madness?"](https://link.springer.com/article/10.1007/s12197-020-09507-7)
- **Documented anomalies (snippet only):**
  - Wolfers (2006) found heavy CBB favorites win but fail to cover at a statistically higher rate than expected. He interpreted this as consistent with point shaving.
  - Other work reports sportsbooks underestimating home teams.
  - Source: [ResearchGate, Colquitt et al., "Testing Efficiency Across Markets"](https://www.researchgate.net/publication/4762897_Testing_Efficiency_Across_Markets_Evidence_from_the_NCAA_Basketball_Betting_Market)
- **Pinnacle/Circa closes:** closing lines are said to be within 0.5–1 percentage point of true probability across thousands of events (secondary guide; no methodology given; snippet only). — [Compare n' Bet](https://comparenbet.org/guide-market-efficiency)
- **Soccer/NFL analog:** Buchdahl regards Pinnacle closing odds as a reasonable measure of true probability on average in highly liquid markets (EPL, NFL). His analysis used Pinnacle closes in major European football leagues; Brier and RPS scores were used to rank books, but no numbers were given in the summary. — [Pinnacle Odds Dropper summary of Buchdahl](https://www.pinnacleoddsdropper.com/blog/closing-line-value--clv-demystified-by-expert-joseph-buchdahl)
- **NBA analog:** Gandar, Zuber & Dare (2000) found closing NBA totals more accurate forecasts than opening totals (snippet only). — [J. of Sports Economics, DOI 10.1177/152700250000100205](https://doi.org/10.1177/152700250000100205)

### Inferences
- With an SD floor of about 9.5 and observed SDs of about 10–10.6, a CBB model's RMSE against actual margins can at best be modestly below the closing line's. Measuring "beat the close" through margin RMSE alone will be very noisy. CLV is the more sensitive test.
- The open-to-close MAE improvement in the one self-built comparison (about 0.07 points, 8.48 to 8.41) is small on average. The Krieger & Fodor result suggests it is concentrated in low-profile games, so the average understates the correction where it matters.

### Gaps
- I could not retrieve full-text numbers (MAE, RMSE, sample sizes) from Krieger & Fodor (2013) or other papers quantifying the open-to-close accuracy gain in CBB.
- I found no study of Pinnacle- or Circa-specific CBB closing-line calibration (e.g., cover rate by closing spread bucket at the sharp books). TeamRankings publishes ATS records by closing spread, but sample sizes per number are small. — [TeamRankings betIQ](https://betiq.teamrankings.com/college-basketball/betting-trends/by-closing-line/spread-records/)
- Wolfers (2006) effect sizes were not verified on a fetched page.

---

## 5. Closing Line Value: why it is the benchmark, how to measure it, and sample sizes

### Takeaway
CLV, measured against a de-vigged sharp close (Pinnacle as standard), is the accepted skill metric. Its per-bet noise is about one-tenth that of P&L, so it can reveal skill in tens to hundreds of bets where results need thousands. In CBB, 0.7 points of average CLV corresponded to only about 51.9% expected win rate in Action Network's 2026 tracking. That is below the 52.38% break-even at -110, so average CLV needs to be roughly 0.9+ points to profit at standard juice.

### Cited Findings
- **Definition and de-vigging:**
  - CLV (decimal) = odds taken ÷ fair closing odds.
  - Pinnacle closes must be de-vigged. The equal-margin method is called "rather crude and frankly inaccurate." Odds-ratio, logarithmic and Shin methods account for favorite-longshot bias.
  - Example: taking 2.10 when fair odds are 2.00 gives +5% expected value.
  - Source: [Pinnacle Odds Dropper, "CLV demystified by Joseph Buchdahl"](https://www.pinnacleoddsdropper.com/blog/closing-line-value--clv-demystified-by-expert-joseph-buchdahl)
- **Noise:**
  - Even-money unit-stake P&L has an SD of about 1.00 per bet. CLV has an SD of about 0.1.
  - An even-money bettor with 5% EV needs "several thousand bets" before chance can be ruled out on results. Consistently beating the close can show significance in "perhaps as few as just 50" bets.
  - Buchdahl's "Wisdom of the Crowd" system: over nearly 20,000 bets, actual profit over turnover was 3.4% vs. 4.0% expected from CLV.
  - In a soccer sample, 756 of 952 (about 79%) of +EV bets identified from Pinnacle prices saw price shortening or no movement afterward (average shortening 3.94%).
  - Sources: [Pinnacle Odds Dropper / Buchdahl](https://www.pinnacleoddsdropper.com/blog/closing-line-value--clv-demystified-by-expert-joseph-buchdahl); see also [Buchdahl interview, Trademate](https://www.tradematesports.com/en/blog/interview-betting-expert-joseph-buchdahl/)
- **CBB-specific CLV evidence** (Action Network PRO projections, Dec 7, 2026). The benchmark is the Pinnacle close ("the gold standard"); CLV is the points difference between the line taken and the close.
  - **Overall:** 776 wagers (858 units) on 3+ point model edges. About 61% beat the close, with average CLV of about 0.7 points.
  - **Expected vs. actual:** expected win rate was 51.9% (about -10.5 expected units, -1.2% expected ROI). Actual results roughly matched.
  - **Sides:** underdogs beat the close 68% of the time with nearly 1 point of CLV. Favorites beat it 56% of the time with under 0.5 points.
  - **Totals:** unders beat the close 66% with over 1 point of CLV. Overs barely beat it and results were poor.
  - **Edge size:** side edges of 5+ points beat the close over 90% of the time, averaging about 1.4 points of CLV (n=34). Larger model edges produced more CLV.
  - Source: [Yahoo Sports / Action Network](https://sports.yahoo.com/mens-college-basketball/articles/mcgrath-early-returns-action-pro-150008502.html)
- **Anecdote:** a Pregame forum bettor reported beating the CBB closing line by 0.31 points per game over a season (anecdotal). — [Pregame forums](https://pregame.com/pregame-forums/f/cbb/851852/have-i-been-unlucky-this-season-closing-line-value/2042553)

### Inferences
These are my calculations, not sourced figures.
- **Break-even win rates:**
  - At -110: 110/210 = **52.38%**.
  - At -105 (reduced juice): 105/205 = 51.22%.
  - At -102: about 50.5%.
- **Point-to-probability conversion.** Assume margin minus closing spread is normally distributed with SD ≈ 10.5 (between the sourced 10.0 and 10.6). The cover-probability change per point of spread is the normal density at the spread:
  - Near pick'em: about 1/(10.5·√(2π)) ≈ **3.8 percentage points per point**, so a half-point is about 1.9 pp.
  - At a 5-point spread: about 3.4 pp per point.
  - At a 10-point spread: about 2.4 pp per point (half-point about 1.2 pp).
  - At a 20-point spread: about 0.6 pp per point.
  - CBB margins are integers and cluster somewhat on one-possession numbers (3, 4, 5, 6). Exact half-point values around key numbers should be estimated empirically from push frequencies (e.g., TeamRankings records by closing spread). CBB key-number clustering is generally described as much weaker than the NFL's ([PredictEm key numbers](https://www.predictem.com/college-basketball/tips/key-numbers/), snippet only).
- **Consistency check:** McGrath's 0.7 points CLV implying a 51.9% expected win rate means about 2.7 pp per point. That fits the normal approximation averaged over a mix of spreads. By the same rate, about 0.9 points of average CLV against the no-vig close is needed to reach 52.38% at -110.
- **Bets needed to prove skill on results alone** (2σ, binomial SD ≈ 0.5/√n):
  - 55% true win rate vs. 52.38%: about 1,450 bets.
  - 54%: about 3,800 bets.
  - 53%: about 26,000 bets.
  - Using CLV with about one-tenth the per-bet SD cuts this by roughly 100×, so a few dozen to a few hundred bets suffice for a consistent edge, per Buchdahl.
- **Recommended benchmark for this project:** de-vigged Pinnacle close (with Circa as a cross-check), with CLV measured in both points and fair-probability terms. Report the share of bets beating the close and the average CLV in points, split by side/total, favorite/underdog, and conference tier.

### Gaps
- No published CBB-specific table of half-point values or push probabilities by spread number was retrieved.
- No CBB-specific study of the CLV-to-ROI correlation beyond the Action Network tracking.

---

## 6. Efficiency of low-profile (small-conference) vs. high-profile games

### Takeaway
The evidence is mixed but consistent with a nuanced picture. Low-profile games have lower limits, later and thinner markets, and bigger moves. Their openers are more error-prone, yet informed bettors dominate them, so the close corrects more there. Softer openers, not necessarily softer closes, are where low-profile opportunity lies.

### Cited Findings
- In low-profile CBB games (no power-conference team), line movements are significantly more likely to reflect information. Closing lines are more accurate than openers, driven by those games, which "disproportionately attract expert gamblers." — [IDEAS/RePEc, Krieger & Fodor 2013](https://ideas.repec.org/a/eee/jebusi/v68y2013icp70-82.html); [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0148619513000295) (snippet)
- Paul & Weinbach (2005) found higher efficiency in games with more pre-game information available (snippet only). — [ResearchGate](https://www.researchgate.net/publication/226135869_Market_efficiency_and_NCAA_college_basketball_gambling)
- Pinnacle's Feb 2026 small-conference board (MEAC, SWAC, Southland, Big South, ASUN, NEC) posted more than 2 hours after the full board, with about one-sixth of the spread limits. Low-profile games also opened closer to tip at the median book: 13–15 h vs. 44 h for Auburn v Alabama.
  - However, the mid-major MVC board "matched the SEC board book for book" (157 vs. 156 books), and median margins barely differed (5.21%–5.65%).
  - Source: [OddsPapi](https://oddspapi.io/blog/college-basketball-odds-api/)
- Low-majors are "prone to massive overnight line moves." Some low-major conferences had no posted lines until conference/NCAA tournament play before 2019. — [Three-Man-Weave](https://www.three-man-weave.com/3mw/the-college-basketball-betting-market)
- Mid-major lines are described as highly sensitive to sharp money, with early movement often signaling opportunity. Another source says RLM in these markets is noisier and is often liability management. The two conflict (affiliate content, snippet only). — [OddsIndex](https://oddsindex.com/guides/college-basketball-betting-guide); [The Best Bet on Sports](https://www.thebestbetonsports.com/blog/sharp-money-reverse-line-movement-betting-guide)

### Inferences
- Do not assume small-conference closing lines are soft. The academic evidence says the close in these games is where informed money concentrates. The edge is in beating the opener or early number, at low limits, before sharps move it.
- Because limits are about one-sixth as large, the capacity (dollars deployable) of any small-conference edge is small, even at market makers.

### Gaps
- No study directly comparing closing-line accuracy (SD or MAE of margin minus close) between power-conference/nationally televised games and low-major games. I found no TV-vs-non-TV breakdown.

---

## 7. Totals vs. sides efficiency in CBB

### Takeaway
There is limited direct evidence. Totals lines carry information that improves side-line accuracy (Berkowitz, Depken & Gandar 2015). In Action Network's early 2026-27 tracking, model edges on unders generated the most CLV, which hints that totals (especially early-season unders) may be softer than sides at open.

### Cited Findings
- Berkowitz, Depken & Gandar (2015), *J. of Financial Markets* 25:16–32 (DOI 10.1016/j.finmar.2015.06.003):
  - In CBB, offering a totals line improves the accuracy of the sides line, consistent with totals providing information to uninformed bettors.
  - The moneyline is a "redundant security" with no effect on sides-line accuracy.
  - Source: [IDEAS/RePEc](https://ideas.repec.org/a/eee/finmar/v25y2015icp16-32.html)
- **Action Network 2026-27 early season:**
  - Unders on 3+ point edges beat the Pinnacle close 66% of the time with over 1 point of average CLV.
  - Unders bet at open beat the close about 70% with nearly 2 points of CLV and 4% expected ROI.
  - Overs barely beat the close and lost.
  - Source: [Yahoo Sports / Action Network](https://sports.yahoo.com/mens-college-basketball/articles/mcgrath-early-returns-action-pro-150008502.html)
- Pinnacle's hold on basketball totals is about 1.8% vs. about 5% at recreational apps (betting-blog claim, unverified, snippet only). — [GamblingTips247](https://gamblingtips247.com/articles/veiled-vig-cracking-college-basketball-totals-through-sharp-line-shopping/)
- One study using survival analysis concluded both CBB point-spread and totals markets are statistically inefficient. A long-shot-bias study reported a simple strategy winning 56.72% against closing totals lines (snippet only; which paper produced which result was not verified). — [Academia.edu, "Betting on long shots in NCAA basketball games"](https://www.academia.edu/9349880/Betting_on_long_shots_in_NCAA_basketball_games_and_implications_for_skew_loving_behavior); [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S1544612304000273)

### Inferences
- The Berkowitz et al. result implies sides and totals are jointly priced. A model that prices both consistently (team total = (total ± spread)/2) can use disagreement between the market's side and total as a signal.
- The under-CLV result is one model's 5-week sample and may reflect early-season pace and efficiency uncertainty with heavy roster turnover. It should be treated as a hypothesis to test.

### Gaps
- No rigorous comparative study of CBB totals vs. sides closing-line accuracy, i.e., the SD of actual total minus the closing total vs. the SD of actual margin minus the closing spread.
- The 56.72% totals-strategy claim could not be attributed to a specific verified paper. Treat it as unverified.
- Limits for CBB totals vs. sides at market makers were not found.
