# Known Inefficiencies and Biases in NCAA Men's Basketball Spread and Totals Markets

Legend used throughout: **[A]** = academic or peer-reviewed or working paper with a stated sample; **[P]** = practitioner or industry data (Bet Labs/Action Network, VSiN, TeamRankings, Sports Insights, Covers), usually back-fit and not out-of-sample tested; **[F]** = folklore, oddsmaker quotes or vendor claims with no data. Break-even ATS at -110 is 52.38%. Research date: December 2026. Many primary PDFs were paywalled or returned 403/503. Where only an abstract was read, the note says so.

## 1. Baseline: how efficient is the CBB closing spread, and where are the structural biases (big favorites/underdogs, home dogs, road favorites)?

### Takeaway
Every large-sample academic test finds the CBB closing spread efficient overall. In the full market the favorite covers about 50.0% of the time. The one repeated academic anomaly is at the extreme tail: big favorites (12+ points, especially 20+) cover slightly less than 50%, and underdogs at those prices cover slightly more. The edge is about 1.5–2 percentage points, which is not enough to beat -110 vig on its own. Practitioner data through 2025-26 still shows the pattern, most strongly for neutral-site and non-power-conference big favorites early in the season.

### Cited Findings
- [A] Wolfers (2006, *AER P&P*). Sample: 44,120 D-I games, 1989-90 to 2004-05 (lines from VegasInsider and Covers; only about 60% of games had usable lines). The favorite beat the spread in **50.01%** of games. Strong favorites (more than 12 points, n = 9,244) covered only **48.37%**, a statistically significant deviation. Forecast errors (margin minus spread) are about normal with mean 0 and **SD 10.9 points**. Strong favorites (especially strong home favorites) actually win outright *more* often than the spread implies. — [Wolfers 2006 PDF](https://www.stat.berkeley.edu/~aldous/157/Papers/PointShaving.pdf)
- [A] Paul & Weinbach (2005, *J. Economics & Finance* 29(3):403-408). Sample: 1996-97 to 2003-04. Market efficiency cannot be rejected overall. For favorites of **20 or more**, betting the underdog rejects the fair-bet null. The authors note that big favorites win more often than efficiency implies, and they discuss NCAA tournament (seeding) incentives as a possible cause. Abstract only. — [IDEAS/RePEc](https://ideas.repec.org/a/spr/jecfin/v29y2005i3p403-408.html)
- [A] Colquitt, Godwin & Caudill (2001, *J. Business Finance & Accounting* 28(1-2):231-248) treat intra-conference games as separate markets and find them "efficient given the information available in those markets." The test was whether differences in information across conferences produce different efficiency. Abstract only. — [IDEAS](https://ideas.repec.org/a/bla/jbfnac/v28y2001i1-2p231-248.html); [Semantic Scholar](https://www.semanticscholar.org/paper/Testing-Efficiency-Across-Markets:-Evidence-from-Colquitt-Godwin/14f048c4969eb4a688c81fc80e25bd336828f4d7)
- [A] Berkowitz, Depken & Gandar (2018, *Financial Review* 53(1):185-204), "Exploiting the 'Win But Does Not Cover' Phenomenon." They hedge with an underdog ATS bet plus a favorite moneyline bet, and both win when the favorite wins without covering. Their minimum-variance portfolio returned **0.34% per game** on average and was positive in **5 of 7** seasons. The anomaly is real but economically tiny. — [IDEAS](https://ideas.repec.org/a/bla/finrev/v53y2018i1p185-204.html)
- [P] TeamRankings closing-spread table (season filter 2003-04 to 2025-26; counts are for that exact closing number). At **-20**, favorites went 194-211-11 (**47.9%**) and +20 underdogs went 210-195-11 (**51.9%**, n = 416). Home favorites at -20 were 173-174-10 (49.9%) and road favorites 9-13-1. At -15, favorites covered 49.8% (n = 1,004). At -10, 49.3% (n = 2,194). At -5, 50.8% (n = 3,750). At -1, 50.0% (n = 4,074). Overall the close is near 50% at every number. — [TeamRankings BetIQ closing spread records](https://betiq.teamrankings.com/college-basketball/betting-trends/by-closing-line/spread-records/)
- [P] VSiN (Makinen, published Nov 19, 2026), Nov/Dec neutral-court games since 2016:
  - Favorites of 15+: 188-16 SU but **87-114 ATS (43.3%)**.
  - The same favorites off a loss: 13-28-1 ATS (31.7%).
  - Non-power-conference favorites of 9+: 141-185-8 ATS (43.3%).
  - Underdogs of 15+ on 3+ game losing streaks: 27-9 ATS (start date not given).
  - Power-conference favorites of 5.5 or less: 228-192-5 ATS (54.3%).
  - Favorites priced -3 to -5.5: 575-489-22 ATS (54%) over the last 10+ seasons.
  — [VSiN early-season neutral-court systems](https://vsin.com/college-basketball/college-basketball-betting-systems-for-early-season-neutral-court-games/)
- [P] DraftKings splits for the full 2024-25 season (5,701 games): double-digit **road underdogs** that drew majority bets went **79-57 ATS (58.1%, +12% ROI, n = 136)**. — [VSiN 2025-26 Betting Splits Systems](https://vsin.com/college-basketball/2025-26-college-basketball-betting-splits-systems/)
- [P] theScore lists home-underdog ATS rates of **56% in the Big 12 and 63% in the Big Ten** and says home dogs were also profitable in the Pac-12 and SEC. The sample period and size were not visible. — [theScore](https://thescore.com/ncaab/news/2839041)
- [A] A betting-market inefficiency study on arXiv (1910.08858) reports that randomized bets across leagues, NCAAB included, return about **-4.4% ROI**. This is the vig baseline any model must clear. — [arXiv 1910.08858](https://arxiv.org/pdf/1910.08858)

### Inferences
- The "big favorite under-covers" effect has appeared in three separate eras: 1989-2005 (Wolfers), 1996-2004 (Paul & Weinbach) and 2003-2026 (TeamRankings). It is the most durable structural anomaly in CBB spreads. Its size, about 48% favorite cover or 52% dog cover, sits right at break-even. It is a useful **prior or feature** (for example, shrink the model's margin toward the spread for 15+ favorites), not a standalone system.
- The likely mechanism is endgame behavior: blowout favorites empty their benches and run the clock, and trailing dogs foul and launch threes (see Section 2). This means a model built on full-game efficiency margins will **overstate big-favorite margins** unless it includes garbage-time compression. A margin model should use a compressive transform at large spreads.
- The Nov/Dec neutral-court 15+ favorite trend (43.3% ATS since 2016) is the strongest recent practitioner version. These are often buy games at multi-team events. Treat it as a hypothesis to backtest, because it was selected after the fact by a handicapper.
- Road big favorites (9-13 at -20) and neutral-site big favorites appear worse than home big favorites (49.9% at -20). This fits Wolfers' note that strong *home* favorites win outright more than expected. The cell sizes are tiny.

### Gaps
- I found no peer-reviewed study after 2018 that re-tests the big-favorite effect on 2018-2026 sharp closing lines (Pinnacle or Circa). The TeamRankings data is consensus closing lines, not sharp closes.
- I found no rigorous study of home underdogs or road favorites as a general category in CBB. The theScore figures have no stated sample.

## 2. Point-shaving literature (Wolfers 2006 and rebuttals) and its implications for big favorites

### Takeaway
Wolfers' "too many strong favorites win but fail to cover" pattern is real in the data. The later literature mostly explains it with innocent game-strategy and market mechanics, not corruption. For a model, the takeaway is that the outcome distribution around big spreads is **asymmetric**: there is excess mass just below the spread for 12+ favorites. A normal(spread, 10.9) cover model will be miscalibrated there.

### Cited Findings
- [A] Wolfers (2006). Among favorites of 12 or more, **46.2%** won but did not cover, against **40.7%** in the comparison range (margins just above the spread). The standard error of each estimate is about 0.5 percentage points. This implies point shaving turned roughly 3% of covering strong favorites into non-covers. Wolfers' rough estimate is that about **6% of strong favorites** shaved, about **1% of all games, or roughly 500 games** across the 16-year sample. He acknowledges the pattern "might equally reflect selective manipulation by coaches of playing time for star players." — [Wolfers 2006 PDF](https://www.stat.berkeley.edu/~aldous/157/Papers/PointShaving.pdf)
- [A] Bernhardt & Heston (2010, *Economic Inquiry* 48(1):14-25). They use line movements and games **with no betting line**, where shaving is implausible (non-elite D-I games with spreads imputed from Sagarin ratings). Those games show **similar** patterns. They conclude the data are "better explained" by teams strategically maximizing win probability. — [EconPapers abstract](https://econpapers.repec.org/RePEc:bla:ecinqu:v:48:y:2010:i:1:p:14-25); [U. Illinois news release](https://news.illinois.edu/researchers-dispute-study-pointing-to-college-basketball-point-shaving/); [Sagarin-imputation detail, J. Sports Analytics review](https://doi.org/10.3233%2FJSA-150011)
- [A] Gregory (working paper) finds the Wolfers patterns in subsets of games where gambling malfeasance is unlikely on prior grounds. He notes the forensic method is sensitive to institutional features. — [Gregory PDF](https://users.ssc.wisc.edu/~jmgregory/Gregory_pointshaving.pdf)
- [A] Borghesi, Paul & Weinbach (2010, *J. Prediction Markets* 4(2):15-22), "Totals Markets as Evidence Against Widespread Point Shaving." Totals outcomes land "just under" more often than "just over" in several sports. They attribute this to bettors preferring overs, which leads books to shade totals up. Because bettors also prefer favorites, books shade spreads toward favorites, which creates "win/no-cover" excess without any corruption. Abstract only, no numbers. — [IDEAS](https://ideas.repec.org/a/buc/jpredm/v4y2010i2p15-22.html)
- [A] A 2013 reconciliation study (*Int'l J. Sport Finance* 8(3):175-191) concludes that on average outcomes are consistent with no point shaving, and that the effect disappears in the more closely watched NCAA tournament games. Search snippet only, not verified in full text. — [EconPapers](https://econpapers.repec.org/RePEc:jsf:intjsf:v:8:y:2013:i:3:p:175-191)
- [P/News] A University of Maryland release (Oct 30, 2025) linked the Bernhardt & Heston work to a 2025 FBI gambling probe that it described as involving 30+ arrests and alleged college basketball point shaving. — [UMD Smith School](https://rhsmith.umd.edu/news/past-study-point-shaving-gives-context-fbi-gambling-probe)

### Inferences
- With or without corruption, the cover distribution for big favorites has excess mass at "win by slightly less than the spread." Model cover probability with an **empirical, spread-conditional residual distribution**, not a symmetric normal.
- The 2025 probe is a live integrity risk in low-profile games: thin betting markets with low-paid players. In practice it is more a risk factor (unexplained sharp moves in obscure games) than an edge.

### Gaps
- The full numbers from the 2013 IJSF reconciliation study and the Gregory paper were not extracted.
- I found no post-2015 replication of the Wolfers distribution test on modern lines.

## 3. Public-team bias (blue bloods, ranked teams, national TV) and contrarian or betting-splits evidence

### Takeaway
Bettor preference for favorites, overs and popular teams is well documented in the academic literature, mostly in football. Evidence that CBB blue bloods are systematically overpriced ATS over long periods is **not** found. Ranked teams cover about 49.7%. Modern splits data (2024-25) shows the betting majority loses about 6% ROI, which is about vig. Blindly fading the public therefore yields only about 50.5% ATS. Narrow subsets (neutral courts, postseason, big dogs in March) show larger fade edges, but they are small and data-mined.

### Cited Findings
- [P] DraftKings splits for 2024-25 (5,701 games, VSiN):
  - Majority handle on spreads: **2,733-2,787 ATS (49.5%, -6.0% ROI)**.
  - Majority bets on spreads: 49.5%.
  - Majority on moneylines: -2.3% ROI (handle) and -0.6% (bets).
  - Home teams with 60%+ of bets: **47.7% ATS** (n = 2,242 decided, -9.9% ROI).
  - Neutral-court handle majorities: **47.5% ATS** (722 games).
  - Postseason handle majorities: **190-225 ATS (45.8%)**.
  - Thursday spread majorities: 47.6%.
  - Majorities did worse Nov-Jan (-7.5% ROI on spreads) than Feb onward (-3.6%).
  — [VSiN 2025-26 Betting Splits Systems](https://vsin.com/college-basketball/2025-26-college-basketball-betting-splits-systems/)
- [P] Sports Insights (Mar 17, 2008), four seasons in a database of 12,000+ games. In March/April, teams getting **<40% of bets and more than 10-point underdogs** went **60% ATS, about +30 units** (about 7 units a season). The author warns the effect may decay. — [Bleacher Report repost of SportsInsights](https://bleacherreport.com/articles/13369-college-basketball-betting-against-the-public)
- [P] The public's March Madness ATS record was **35-29-1 in 2026, 29-38 in 2025 and 33-34 in 2024**. This is not consistently losing. — [SportsBettingDime public trends](https://www.sportsbettingdime.com/college-basketball/public-betting-trends/)
- [P] Ranked teams in the regular season since 2005: **4,570-4,621-174 (49.7%) ATS**. The figure came from an Action Network ranked-teams article seen in search snippets; the page returned 403 and was not read directly. — [Action Network (ranked teams system)](https://www.actionnetwork.com/ncaab/college-basketball-betting-system-ranked-teams-opening-games)
- [A] Weinbach & Paul (2009, *Int'l Gambling Studies* 9(1):55-66), college **football** totals: the over bias is significant **only for nationally televised major-network games**, consistent with bettors preferring to watch high-scoring games. This is football, not CBB, but the mechanism applies. — [IDEAS](https://ideas.repec.org/a/taf/intgms/v9y2009i1p55-66.html)
- [A] Humphreys, Paul & Weinbach (2014, *Eastern Economic Journal* 40(4):518-534). They studied 2,548 games (Hilton) and 1,681 games (Mirage) in the 2007 CBB season using survival analysis. Spread changes **do not track betting-volume imbalances**, which rejects the "balanced book" model. Books take positions instead of balancing action. — [IDEAS](https://ideas.repec.org/a/pal/easeco/v40y2014i4p518-534.html); [EconPapers](https://econpapers.repec.org/RePEc:pal:easeco:v:40:y:2014:i:4:p:518-534)
- [F] Covers (2023), quoting an unnamed oddsmaker: TV games with "big teams" are "a lot easier to handle" because they get more attention and limit. Ed Salmons (Las Vegas SuperBook) says that in the regular season "the sharps are probably over 90 percent of your [NCAAB] handle." — [Covers](https://www.covers.com/ncaab/the-one-bet-sportsbooks-dont-want-you-to-make)
- [P] Duke went 25-14 ATS and Kansas 15-19 ATS in 2024-25. These are single-season results that tell us nothing about bias. — [theScore](https://www.thescore.com/ncaab/news/1931180) (search snippet)

### Inferences
- Because regular-season CBB handle is mostly sharp (Salmons' "over 90%" claim, which is not verified), public bias should be **weakest in regular-season games and strongest in March, on neutral courts and in TV games**. The splits data agrees: postseason and neutral-site majorities did worst.
- Humphreys/Paul/Weinbach suggests books may knowingly shade popular sides. If so, a "popular team" feature (ranked, blue blood, national TV, March) could add a small amount to a model. Expect at most 1-2 points of ATS win rate, and verify on sharp closes.
- The splits results come from one season of DraftKings data, before vig and with many subsets tested. Apply heavy shrinkage.

### Gaps
- I found no multi-season, peer-reviewed or large-sample study of blue-blood (Duke, Kentucky, Kansas, UNC) ATS performance or closing-line bias.
- I found no CBB-specific academic test of national-TV spread bias. The TV evidence is from football totals.

## 4. Early-season (Nov/Dec) mispricing, preseason ratings, coaching and roster turnover (transfer-portal era)

### Takeaway
There is academic evidence, through 2022, that lines are **less accurate in the first few weeks of the season** for teams with coaching changes and, to a lesser extent, high player turnover. The market corrects within weeks. Practitioners agree November is the softest period, but books respond with low limits, especially on totals. Preseason priors (KenPom-style) carry real predictive weight into late December.

### Cited Findings
- [A] Hickman & Metz (2025, *Applied Economics* 57(31):4506-4522), seasons 2009-2022. **Coaching changes**, and to a lesser extent **increased player turnover**, reduce line accuracy and increase line movement. These effects are generally evident "only for the first few weeks of the season." Conference-affiliation changes were also tested. Abstract only; effect sizes not extracted. — [EconPapers](https://econpapers.repec.org/RePEc:taf:applec:v:57:y:2025:i:31:p:4506-4522); [Taylor & Francis](https://www.tandfonline.com/doi/abs/10.1080/00036846.2024.2364077)
- [A] Horowitz (*J. Gambling Business & Economics* 5(3), 2011, posted 2013), 2009/10 season, 169 colleges. The spread variance that lines do not explain (idiosyncratic risk) is tied to **team-specific and conference-specific information and consistency-of-play** factors. — [JGBE](https://www.ubplj.org/index.php/jgbe/article/view/572)
- [P/F] KenPom blog: in 2010 the preseason rating was worth a little less than five games of data. By Christmas 2011 it was worth about **2-3 games**. Ten or so games rarely give an accurate picture, and the system would be more volatile without the preseason prior. On Substack, Pomeroy says that after **10 games there is only about a 22% chance** of an accurate representation and after **35 games about 39%**. — [KenPom "Preseason ratings: why weight?"](https://kenpom.com/blog/preseason-ratings-why-weight/); [KenPom Substack](https://kenpom.substack.com/p/lets-talk-about-fau) (search snippet)
- [P] VSiN Nov/Dec neutral-court systems (Nov 19, 2026): 15+ favorites 43.3% ATS since 2016. Teams that won by 10+ the prior day and are now favored or small dogs: 89-67-1 ATS (57.1%), with unders 91-64. Teams off 7+ days as double-digit favorites: 22-41-1 ATS. — [VSiN](https://vsin.com/college-basketball/college-basketball-betting-systems-for-early-season-neutral-court-games/)
- [P] In 2024-25 the betting majority did worse in Nov-Jan (spreads -7.5% ROI, totals -5.8%) than from February on (spreads -3.6%, totals -0.9%). Recreational bettors are most wrong early. — [VSiN splits](https://vsin.com/college-basketball/2025-26-college-basketball-betting-splits-systems/)
- [F] Scott Kaminsky (former sportsbook lines manager) on early totals: "in the beginnings, the players have the edge." Books use very low limits on early-season CBB totals, and early totals can move by double digits before tip. Non-conference stats are skewed and level out by conference play. — [Covers (updated Nov 6, 2023)](https://www.covers.com/ncaab/the-one-bet-sportsbooks-dont-want-you-to-make)
- [P] (Football analog) The prior season's top 10 is overvalued at the start of the next college **football** season, and betting against them won significantly more than half the time (*Atlantic Economic Journal*, 2019). I found no CBB equivalent. — [Springer](https://link.springer.com/10.1007/s11293-019-09611-y); [IDEAS](https://ideas.repec.org/a/kap/atlecj/v47y2019i1d10.1007_s11293-019-09611-y.html)

### Inferences
- The best-supported early-season edge is **information-processing speed on roster and coaching change**. A model with better preseason priors could beat early lines: returning-minutes-weighted player ratings, transfer-portal player values and coaching-change adjustments. Hickman & Metz shows the market takes "a few weeks" to adjust.
- The transfer-portal era (2021 onward, with immediate eligibility) has raised roster turnover, which should make this window larger. Hickman & Metz runs only to 2022, so whether books have since built portal-aware priors is unknown.
- Low early-season limits mean any November edge is **capacity-constrained**. The model may beat the close but not scale.

### Gaps
- I found no study specific to the transfer-portal era (2021-2026) that measures early-season line error against roster continuity.
- I found no quantitative test of whether AP preseason rank causes CBB spread bias.

## 5. Conference tournaments and the NCAA Tournament (seeding, Cinderellas, first-round lines, public money in March)

### Takeaway
Academic work finds NCAA tournament spreads **essentially efficient**: Hickman (2020) finds little seed bias over 1996-2019. The exception is a persistent **ACC under-cover**, especially in the first round. Douglas (2014) claims seeding-committee bias the market does not fully remove. Practitioner data shows a long-run 12-over-5 ATS edge of about 54% and strong tournament **under** tendencies. Fatigue-based conference-tournament angles have decayed since 2015.

### Cited Findings
- [A] Hickman (2020, *J. Economics & Finance* 44(3):611-626), NCAA tournament 1996-2019. The market operates "at an efficient level" with very little seed-based bias. The most notable anomaly: **ACC teams cover less than an efficient market implies, particularly in the opening round**. — [IDEAS](https://ideas.repec.org/a/spr/jecfin/v44y2020i3d10.1007_s12197-020-09507-7.html); [U. Idaho record](https://verso.uidaho.edu/esploro/outputs/journalArticle/Efficiency-in-the-madness-examining-the/996651783101851)
- [A] Douglas (2014, *J. Economic Insight* 40(2)), about a decade of data. The selection committee shows seeding bias, and the betting market does not eliminate all of it, "seem[ing] to allow for profit opportunities." Specific seeds and returns are behind a paywall. — [JoEI](https://journalofeconomicinsight.com/index.php/joei/article/view/53)
- [A] "Seeds, spreads, and synchronicity in the Big Dance betting market," using 1996-2009 tournament data, concludes the lines are consistent with an efficient market. Authors not verified. — [ResearchGate](https://www.researchgate.net/publication/245528711_Seeds_spreads_and_synchronicity_in_the_Big_Dance_betting_market)
- [P] FOX Sports Research: since 1985, **12-seeds are 76-65-3 ATS vs 5-seeds** in the first round (53.9%), and 12-7-1 ATS over the five tournaments before publication (publication year not confirmed). Action Network separately: 12-seeds 21-31 SU, 29-22-1 ATS (window not stated). — [FOX Sports](https://foxsports.com/stories/college-basketball/ncaa-tournament-odds-march-madness-first-round-betting-trends-and-more); [Action Network](https://www.actionnetwork.com/ncaab/ncaa-tournament-betting-trends-12-seeds-vs-5-seeds-against-the-spread-round-of-64)
- [P] Bet Labs: teams that pull off a double-digit-seed upset went **4-20 SU and 8-16 ATS** in their next game since 2005. Double-digit favorites were 11-3 ATS in early-round games (date not shown). Blindly betting tournament underdogs on the **moneyline** has been the worst postseason bet in sports over 20 years, while small dogs (+100 to +200) were roughly break-even. This is a moneyline favorite-longshot bias. — [Action Network/Yardbarker primer](https://www.yardbarker.com/college_basketball/articles/march_madness_betting_trends_stats_notes_action_network_betting_primer/s1_17354_43602469); [Action Network ML dogs](https://www.actionnetwork.com/ncaab/ncaa-tournament-underdogs-have-been-the-worst-moneyline-bet-in-postseason-sports) (search snippets; pages returned 403)
- [P] Tournament totals:
  - Round of 64 went **27-9 to the under in 2023 (75%)**, the best tournament-under rate in 30 years.
  - First-round totals of **149 or higher** went 21-10 under (67.7%) over the last five tournaments.
  - **First-half** Round of 64 unders since 2018: 123-97-3 (55.9%).
  — [Action Network](https://www.actionnetwork.com/ncaab/ncaa-tournament-unders-the-important-trend-bettors-need-to-know); [VSiN first-round analytics](https://vsin.com/college-basketball/march-madness-first-round-analytics-report/) (search snippets)
- [P] Conference tournaments:
  - All games since 2005: under **1,791-1,666-49 (51.8%)**.
  - Finals with totals of 140 or less: under **119-72-6 (62%)**.
  - The "tired legs" (third game in three days) under angle "crushed from 2009-15 but has only been profitable in one season since." Bet Labs concludes the market now accounts for fatigue.
  - VSiN: favorites off a bye 219-191 ATS (53.4%) over five seasons. Conference-tournament dogs coming off a win in which they allowed 55 or fewer points: 43-77 ATS (35.8%) since 2020.
  — [Action Network fatigue](https://www.actionnetwork.com/ncaab/do-tired-legs-actually-lead-to-conference-tournament-unders); [Action Network conf-tourney systems](https://www.actionnetwork.com/ncaab/college-basketball-conference-tournament-betting-2019-systems-picks-trends); [VSiN Power Five conf-tourney trends](https://vsin.com/college-basketball/college-basketball-power-five-conference-tournament-betting-trends/) (search snippets)
- [P] 2024-25 postseason (conference tournaments, NCAA, NIT, CBI and others): handle majority on spreads **190-225 ATS (45.8%)**, while bet-count majority on moneylines was +9.7% ROI. — [VSiN splits](https://vsin.com/college-basketball/2025-26-college-basketball-betting-splits-systems/)
- [P] The four teams with the longest travel into the Round of 64 covered 39% since 2014 (small sample). — [Action Network travel](https://www.actionnetwork.com/ncaab/march-madness-betting-predictions-how-to-incorporate-travel-time-into-your-picks) (search snippet)

### Inferences
- The tournament is the **most heavily bet and most efficient** CBB window by academic tests. The likely remaining edges are (a) public overbetting of brand and conference names (the ACC result), (b) tournament unders and first-half unders, plausibly because neutral, unfamiliar arenas and higher defensive intensity lower shooting and the public prefers overs, and (c) fading the public on neutral sites.
- The fatigue angle shows **classic decay after publication**: profitable 2009-15, then gone. Expect similar decay for any widely published March trend.
- The 5-vs-12 edge over 40 years is about 54% on roughly 140 games, which is statistically weak (about 1 SD).

### Gaps
- Full Douglas (2014) results on which seeds are mispriced were not available.
- I found no academic study of conference-tournament spreads.
- The long-run full-game first-round under record since 2005 was not found.

## 6. Small-conference and low-volume games (mid-majors, SWAC/MEAC)

### Takeaway
Structurally, low-major lines are posted later, at lower limits, by fewer sharp market-makers. They move more overnight and are less reliable as a "true price" benchmark. These are the conditions where a good model has the most room. Direct academic ATS evidence that low-major closes are biased is thin.

### Cited Findings
- [P] Three-Man-Weave (Matt Cox, May 19, 2020):
  - Openers are set by offshore CRIS (BetCris) and Pinnacle, and many U.S. books copy them.
  - Before 2019, **SWAC and MEAC teams didn't get lines until tournament play**, and full-season lines for 9 of 32 conferences were only recently posted.
  - Low-major games are prone to large overnight moves.
  - The average open-to-close move in Power-6 games **rose 2008-2017 and then leveled off**. The author attributes this mainly to books limiting sharps, not to better openers.
  — [Three-Man-Weave "State of the State"](https://www.three-man-weave.com/3mw/the-college-basketball-betting-market)
- [A] Bernhardt & Heston used the fact that many non-elite D-I games historically had **no betting line at all**. Wolfers notes only about 60% of 1989-2005 games had usable lines. — [EconPapers](https://econpapers.repec.org/RePEc:bla:ecinqu:v:48:y:2010:i:1:p:14-25); [Wolfers 2006](https://www.stat.berkeley.edu/~aldous/157/Papers/PointShaving.pdf)
- [F] Vendor claim (OddsPapi): Pinnacle posts small-conference boards **2+ hours after** others. Treating Pinnacle's close as truth weights a "250-limit SWAC line" the same as a "3,000-limit Big East line." For thin markets the vendor suggests a de-vigged consensus. No data is cited. — [OddsPapi blog](https://oddspapi.io/blog/?p=4902)
- [F] Covers: books once skipped small-conference games but now post 350+ teams, which makes them hard to cover well. — [Covers](https://www.covers.com/ncaab/the-one-bet-sportsbooks-dont-want-you-to-make)
- [P] VSiN Nov/Dec neutral courts since 2016: **non-power-conference favorites of 9+ went 43.3% ATS** (141-185-8). — [VSiN](https://vsin.com/college-basketball/college-basketball-betting-systems-for-early-season-neutral-court-games/)
- [P] Action Network runs a regular "small-school spreads sharps are smashing" feature, which shows sharp attention on mid-major openers. — [Action Network](https://actionnetwork.com/ncaab/college-basketball-odds-picks-3-small-school-spreads-sharps-are-smashing-nov-15)

### Inferences
- For a "beat the close" target, low-major games are where **CLV is easiest to obtain**, because openers are soft and move a lot. They are also where the close is the **noisiest yardstick**, because of low limits. Evaluate the model with CLV against a sharp close where one exists, and separately against outcomes for low-majors.
- Low limits cap bet size, so the edge is likely real but small in dollars.

### Gaps
- I found no study comparing closing-line accuracy (e.g., RMSE of margin minus spread) by conference tier in recent seasons. This should be computed directly from data.
- I found no data on actual limits by conference at major books.

## 7. Situational spots: home-court advantage, rest, back-to-backs, travel, time zones, lookahead/letdown, revenge, altitude

### Takeaway
Rigorous CBB-specific evidence is sparse. Home-court advantage is about 3 points on average but varies widely by venue (-2 to +9), and books apply about 3.0 generically. Venue-specific HCA is the most defensible situational modeling input. Travel effects appear priced into tournament lines. The "late-season underdog with a 1-hour time-zone deficit" finding is from **college football** and is often misattributed to basketball. Most other spots are practitioner trends.

### Cited Findings
- [P] VSiN "True Home Court Advantage" (Feb 2, 2025), home games from 2022-23 through Jan 27, 2025, all 364 teams:
  - About **3.3 points non-conference and 2.9 in conference play**. "Most bookmakers will assign an average of about 3.0 points."
  - Team extremes: Alabama +9.2, Bradley +8.5, Houston +8.1; Loyola-MD -2.2, Pacific -1.6. Seventeen teams were negative.
  - Conference HCA: Big 12 +5.34 (highest), Patriot +0.82 (lowest).
  — [VSiN](https://vsin.com/college-basketball/determining-college-basketballs-true-home-court-advantage/)
- [A, student thesis] Williams (2025, Allegheny College), 327 NCAA tournament games 2008-2012. There is little statistical evidence linking travel variables to lines or outcomes. Mileage was insignificant and time zones only weakly significant in one model, and the author concludes the market appears to price travel in. This is not peer-reviewed. — [Allegheny DSpace](https://dspace.allegheny.edu/entities/publication/9c5c4a25-1ddf-448d-9aae-887f20e61155)
- [A] Coleman (2017, *J. Sports Economics* 18(4):388-425), **college football**: the market inaccurately processes travel, most consistently for **late-season underdogs facing a one-hour time-zone deficit**. This is not CBB, and one search aggregator wrongly attributed it to a basketball paper. — [EconPapers](https://econpapers.repec.org/RePEc:sae:jospec:v:18:y:2017:i:4:p:388-425); [UNF](https://scholars.unf.edu/en/publications/team-travel-effects-and-the-college-football-betting-market/)
- [P] Back-to-back days in early-season events (VSiN, Nov/Dec neutral, since 2016):
  - Teams that won by 10+ the prior day: 57.1% ATS.
  - Teams that won by 3 or fewer the prior day with the line within ±7: 84-66-4 ATS (56%).
  - Teams off 7+ days as double-digit favorites: 22-41-1 ATS (34.9%).
  — [VSiN](https://vsin.com/college-basketball/college-basketball-betting-systems-for-early-season-neutral-court-games/)
- [P] The conference-tournament fatigue angle has decayed since 2015 (see Section 5). — [Action Network](https://www.actionnetwork.com/ncaab/do-tired-legs-actually-lead-to-conference-tournament-unders)
- [P] TeamRankings publishes ATS-by-rest-days splits (e.g., one day of rest), which could be used for a direct check. Numbers not extracted. — [TeamRankings rest splits](https://betiq.teamrankings.com/college-basketball/betting-trends/spread-ats-records-one-day-rest/)

### Inferences
- **Venue-specific HCA**, shrunk toward about 3.0 and lowered about 0.4 in conference play, is the most model-ready situational edge. If books really apply about 3.0 generically to non-marquee games, the extreme venues are mispriced by 2-6 points before shrinkage. Much of that is probably already in sharp openers, so test against closes.
- HCA also appears to have declined in the post-COVID era across sports, but I found no CBB-specific source in this pass (see Gaps).
- Lookahead, letdown, revenge and rivalry angles have **no academic support** found. Treat them as folklore unless the model's own backtest supports them.

### Gaps
- I found no academic CBB study of rest days, travel distance, time zones, altitude (e.g., Air Force, Colorado State, Wyoming, Utah State, New Mexico), lookahead/letdown, revenge or rivalry against the spread.
- I found no source quantifying the post-2020 HCA decline in CBB.

## 8. Totals: over/under bias, pace, 3-point variance, overtime, referees, late-game fouling; first-half, halftime and live lines

### Takeaway
Academic evidence across sports says bettors prefer **overs**, books shade totals **up**, and outcomes land "just under" more often. In CBB the clearest modern practitioner evidence is in the **postseason** (tournament and conference-tournament unders). Oddsmakers themselves say CBB totals are their weakest market, especially early season and in pace mismatches. Late-game fouling and overtime add fat right tails to totals. I found no quantified out-of-sample estimate.

### Cited Findings
- [A] Paul & Weinbach (2005, *J. Economics & Finance* 29(3):409-415): in college football, arena football, the NFL and the **NBA**, bets on the over are overbet. The size of the bias depends on the ratio of uninformed to informed bettors and on betting limits. — [IDEAS](https://ideas.repec.org/a/spr/jecfin/v29y2005i3p409-415.html)
- [A] Borghesi, Paul & Weinbach (2010): totals outcomes land just under more often than just over because books shade lines up to exploit over-preference. — [IDEAS](https://ideas.repec.org/a/buc/jpredm/v4y2010i2p15-22.html)
- [A] Weinbach & Paul (2009): in college football the over bias is significant only for **nationally televised** games. — [IDEAS](https://ideas.repec.org/a/taf/intgms/v9y2009i1p55-66.html)
- [P] DraftKings 2024-25 (5,701 games):
  - Majority handle on totals: 50.5% (-3.9% ROI). Majority bets on totals: 49.6% (-5.9%).
  - Interestingly, **super-majority unders** (60%+ of handle) went 47.8% (-9.6% ROI), and unders at 54%+ of bets went 47.1%. So in 2024-25 the public's *under* majorities were the bigger losers.
  - Low totals (under 130): majority sides profitable at 54-57%.
  — [VSiN splits](https://vsin.com/college-basketball/2025-26-college-basketball-betting-splits-systems/)
- [P] Tournament and conference-tournament unders (see Section 5): Round of 64 in 2023, 27-9 under. Conference-tournament unders 51.8% since 2005. Conference-tournament finals with totals of 140 or less, 62% under. First-half Round of 64 unders 55.9% since 2018. — [Action Network](https://www.actionnetwork.com/ncaab/ncaa-tournament-unders-the-important-trend-bettors-need-to-know); [Action Network conf-tourney](https://www.actionnetwork.com/ncaab/college-basketball-conference-tournament-betting-2019-systems-picks-trends)
- [P] TeamRankings publishes over/under records by closing total, useful for checking calibration by total size. Numbers not extracted. — [TeamRankings O/U by closing total](https://betiq.teamrankings.com/college-basketball/betting-trends/by-closing-line/over-under-records/)
- [F] Former sportsbook lines manager Scott Kaminsky: "The hardest thing for books to beat are totals. It's a weakness for us all year round." Ed Salmons: "Each game you have different refs from different conferences." Steve Merril: pace mismatches (fast vs slow teams) are "very difficult for oddsmakers to set," and predicting which team controls pace gives value on both side and total. — [Covers](https://www.covers.com/ncaab/the-one-bet-sportsbooks-dont-want-you-to-make)
- [A] Wharton working paper (2024) on the "foul up 3" endgame dilemma uses 2010-2022 NCAA play-by-play. It documents endgame strategy and corrects for overtime. It is about win probability, not totals, but it is a data source for endgame modeling. — [arXiv 2402.13289](https://arxiv.org/pdf/2402.13289); [Wharton PDF](https://wsb.wharton.upenn.edu/wp-content/uploads/2024/12/CBBFoulUp3Dilemma_rev-uploaded-121624.pdf)
- [F] Late fouling stops the clock and adds free throws, pushing totals up late. Overtime is "the enemy of Under players." These are general claims with no backtest. — [Predictem late fouling](https://www.predictem.com/college-basketball/tips/late-fouling/); [FOX Sports](https://www.foxsports.com/stories/college-basketball/college-basketball-bad-beat-double-ot-sinks-unlv-saint-marys-under-bettors)
- [P] Nov/Dec neutral-court teams that won by 10+ the prior day: unders 91-64 (58.7%). — [VSiN](https://vsin.com/college-basketball/college-basketball-betting-systems-for-early-season-neutral-court-games/)

### Inferences
- For a totals model: (1) score distributions are **right-skewed** (OT, late fouling in close games), so the median is below the mean. A model predicting the mean will lean over against a market that prices the median, and vice versa. (2) Close-game probability, which depends on the spread, drives both late fouling and OT, so **totals and spreads should be modeled jointly**. (3) Pace mismatch and venue (tournament neutral sites, unfamiliar sightlines) are plausible inputs.
- The over-preference bias is likely concentrated in televised and postseason games. In regular-season CBB, where handle is mostly sharp, the 2024-25 splits show no general over bias.

### Gaps
- I found no study quantifying CBB OT frequency (by closing spread) or the scoring effect of late fouling relative to closing totals.
- I found no data on **referee crew** effects on CBB totals. Crews vary by conference, but I found no tested evidence.
- I found no academic or quantified practitioner evidence on **halftime/live line** inefficiencies in CBB. The only first-half data point is tournament first-half unders.

## 9. Information lag (injuries/news) and overreaction to noisy recent results (3P% luck, close-game luck, streaks)

### Takeaway
KenPom's work supports that **opponent 3P% is largely noise** and regresses. Close-game records likewise regress. Whether the *betting market* overreacts to these is **not established** in the literature: I found no backtest showing luck-based ATS profits. Practitioner trends hint that the market under-reacts more than it overreacts in some spots, for example teams on win streaks as dogs going only 47.5% ATS. Information lag on CBB injuries is widely believed but undocumented.

### Cited Findings
- [P/F] KenPom blog: defenses have "little control" over opponents' 3P%. Two-point defense is more consistent year to year than three-point defense even after adjusting for the smaller number of 3PA, and it is safer to assume teams have no control over 3P defense than to read 2-3 game swings as signal. Pomeroy concedes "some signal." KenPom now publishes offensive and defensive "3-point luck" (example: Miami +6.0% offense, +8.3% defense, +14.3% total). — [KenPom "Defense has little control over opponents' 3P%"](https://kenpom.com/blog/defense-has-little-control-over-opponents-3p/); [KenPom "One last post on 3P defense"](https://kenpom.com/blog/one-last-post-on-3p-defense/); [KenPom Substack on Miami](https://kenpom.substack.com/p/lets-talk-about-miami) (search snippets; direct fetch returned 403)
- [P] Nov/Dec neutral underdogs of +3 or more on 3+ game win streaks: **113-125-6 ATS (47.5%)** since 2021. Dogs of 15+ on 3+ game losing streaks: 27-9 ATS. This is mixed support for fading recent form. — [VSiN](https://vsin.com/college-basketball/college-basketball-betting-systems-for-early-season-neutral-court-games/)
- [P] Bet Labs: double-digit-seed upset winners are 8-16 ATS in their next tournament game since 2005. This is consistent with the market and public overrating one big win. — [Yardbarker/Action Network](https://www.yardbarker.com/college_basketball/articles/march_madness_betting_trends_stats_notes_action_network_betting_primer/s1_17354_43602469)
- [A, football] Sinkey & Logan (2009 working paper, college **football**, 11,000+ games 1985-2003): favorites are systematically overpriced. They suggest books inflate favorite lines to counter bettors' "hot hand" beliefs, and tempering the hot-hand bias produced profitable strategies. This is not CBB. — [AEA 2010 conference paper](https://aeaweb.org/conference/2010/retrieve.php?pdfid=406)
- [F] Action Network "regression candidate" columns pair KenPom luck ranks with ATS records anecdotally. A practitioner concedes "regression will happen; just don't ask me when." — [Action Network](https://www.actionnetwork.com/ncaab/college-basketball-positive-regression-candidates-uc-santa-barbara-richmond-more); [Dictate the Pace](https://dictatethepace.substack.com/p/random-notes-1127)
- [A] Horowitz (2011/2013): unexplained spread variance is tied to team- and conference-specific information, which is indirect evidence that information is unevenly incorporated across teams. — [JGBE](https://www.ubplj.org/index.php/jgbe/article/view/572)

### Inferences
- For model building: use **shot-quality or 3PA-rate-based defensive ratings, not opponent 3P%**, and regress close-game record to point-differential expectation. That is good modeling practice regardless. Whether it beats the *closing* line is unproven, because KenPom-style adjustments are widely used and KenPom is often called the de facto market reference.
- Edges from news and injuries probably exist mainly in low-major games, where coverage is thin. They are captured by **betting early on information**, not by a pregame model. They show up as CLV, not as a static bias.

### Gaps
- I found no academic or rigorous practitioner backtest of KenPom luck, 3P% luck or close-game luck against CBB closing spreads.
- I found no study measuring injury-news lag in CBB lines. This is plausible folklore with no data.

## 10. Line shopping, opening vs closing lines, line movement and how books behave

### Takeaway
CBB lines originate at sharp market-makers (Pinnacle, CRIS, and Circa among U.S. books) and are copied. Opening lines are softer, and the close is the efficiency benchmark. Large-sample movement data shows the opening favorite covers about 50% against the close at every movement size, so following moves *after the close* has no edge. Big moves of 5+ points toward the favorite show about 56% in small samples. Books take positions rather than balance action.

### Cited Findings
- [P] TeamRankings odds movement, 84,540 games since 2008: the opening favorite went **41,385-41,623-1,532 (49.9%)**. By movement size:
  - Moves of 0.5-3 points in either direction: 48.9-51.0%.
  - Moves of 5-6 toward the opening favorite: 122-96 combined (about **56.0%**, n = 218).
  - Moves of 6 toward the opening underdog: 12-21-1 (36.4%, n = 34).
  The page does not state whether "cover" is measured against the open or the close. — [TeamRankings odds movement ATS](https://www.teamrankings.com/ncb/odds-movement/ats/results)
- [A] Humphreys, Paul & Weinbach (2014): 2007 season, 2,548 Hilton and 1,681 Mirage games. Line moves are **not** explained by betting-volume imbalance, which rejects the balanced-book model. — [IDEAS](https://ideas.repec.org/a/pal/easeco/v40y2014i4p518-534.html)
- [A] Hickman & Metz (2025): coaching and roster turnover increase **line movement** early in the season, so openers are least informed then. — [EconPapers](https://econpapers.repec.org/RePEc:taf:applec:v:57:y:2025:i:31:p:4506-4522)
- [P] Three-Man-Weave (2020): CRIS and Pinnacle openers are copied by U.S. books. Power-6 open-to-close moves grew 2008-2017 and then plateaued. Many U.S. books follow a "risk mitigation" model that limits or bans winners; Circa is cited as a sharp-friendly exception. — [Three-Man-Weave](https://www.three-man-weave.com/3mw/the-college-basketball-betting-market)
- [F] Gambling-math guide: the further from major-market, full-game, pregame pricing, the less reliable the close is as a fair-odds proxy. — [Compare n' Bet guide](https://comparenbet.pages.dev/guide-market-efficiency)
- [A] An arXiv NCAA model paper (Lopez & Matthews, 2014; winners of the 2014 Kaggle March Madness contest) combines the Vegas spread with possession metrics because the authors were confident in CBB market efficiency. The spread is a strong feature. — [arXiv 1412.0248](https://arxiv.org/pdf/1412.0248)
- [P] Historical CBB closing-odds datasets exist for backtesting, e.g., Kaggle 2008-09 onward (sample only) and commercial CSVs. — [Kaggle](https://www.kaggle.com/datasets/oliviersportsdata/datasets-road-to-march-madness); [ScottFree](https://shop.scottfreellc.com/shop/p/ncaab-historical-odds-data)

### Inferences
- The realistic path to "beating the close" is **beating openers or early lines** (early season, low-majors, totals) and measuring success as CLV against a sharp close (Pinnacle or Circa). The close itself shows no exploitable movement-based bias in about 85,000 games.
- Line shopping across U.S. books that copy sharp openers with a lag adds edge on stale numbers. I found no study quantifying the value in CBB (see Gaps).

### Gaps
- I found no quantified estimate of line-shopping value (cents or points gained) specific to CBB.
- I found no recent study of opening-to-closing CLV distributions or of how often an opening-line model beats the close.

## 11. Recent (2020-2026) studies and a ranking of what is most plausible as of December 2026

### Takeaway
Recent academic output on CBB betting efficiency is thin:
- Hickman 2020: tournament market efficient, with an ACC anomaly.
- Hickman & Metz 2025: early-season information lag after coaching and roster turnover.

The bulk of recent quantitative evidence is practitioner data (VSiN/DraftKings splits 2024-25, VSiN 2026 systems, Bet Labs). Ranked by evidence quality and plausibility today:
1. Early-season roster and coaching-change mispricing (academic, 2009-2022).
2. Big-favorite / win-but-not-cover tail asymmetry (academic, three eras).
3. Venue-specific HCA versus a generic ~3.0 (practitioner).
4. Postseason and neutral-site public overbetting and tournament unders (practitioner, mixed decay).
5. Soft low-major and early totals openers (structural; oddsmaker testimony).
Most situational angles remain folklore.

### Cited Findings
- [A] Hickman & Metz (2025, *Applied Economics*), 2009-2022: early-season line inaccuracy after coaching changes and player turnover, lasting a few weeks. — [EconPapers](https://econpapers.repec.org/RePEc:taf:applec:v:57:y:2025:i:31:p:4506-4522)
- [A] Hickman (2020, *JEF*), 1996-2019 tournament: efficient, ACC under-covers. — [IDEAS](https://ideas.repec.org/a/spr/jecfin/v44y2020i3d10.1007_s12197-020-09507-7.html)
- [A] Berkowitz, Depken & Gandar (2018): the win-but-not-cover hedge earns 0.34% per game. — [IDEAS](https://ideas.repec.org/a/bla/finrev/v53y2018i1p185-204.html)
- [P] VSiN/DraftKings 2024-25 full-season splits (5,701 games) and VSiN Nov 2026 neutral-court systems. — [VSiN splits](https://vsin.com/college-basketball/2025-26-college-basketball-betting-splits-systems/); [VSiN neutral-court](https://vsin.com/college-basketball/college-basketball-betting-systems-for-early-season-neutral-court-games/)
- [P] VSiN HCA study (2022-23 to Jan 2025). — [VSiN HCA](https://vsin.com/college-basketball/determining-college-basketballs-true-home-court-advantage/)
- [P] Evidence of post-publication decay: the conference-tournament fatigue under angle was profitable 2009-15 and only one season since. The Sports Insights 2008 author warned contrarian trends would fade. — [Action Network](https://www.actionnetwork.com/ncaab/do-tired-legs-actually-lead-to-conference-tournament-unders); [Bleacher Report/SportsInsights](https://bleacherreport.com/articles/13369-college-basketball-betting-against-the-public)
- [P] An industry analysis (2020) found open-to-close moves in Power-6 games leveled off after 2017 because books limit sharps. This implies openers have not become fully efficient, but access to them is restricted. — [Three-Man-Weave](https://www.three-man-weave.com/3mw/the-college-basketball-betting-market)

### Inferences
- **Most plausible today (Dec 2026):**
  1. Early-season (Nov to mid-Dec) priors, especially portal-era roster and coaching turnover. This has academic support, and the mechanism (information speed) is unlikely to fully disappear. It is capacity-limited by low limits.
  2. Low-major openers and totals. This is structural, but measure it as CLV, not outcomes.
  3. Spread-conditional, asymmetric margin distributions at big spreads. This calibrates the model; it is small but durable.
  4. Venue-specific HCA.
- **Plausible but fragile:** public and neutral-site fades in March, tournament unders, 12-over-5. These are widely published, often re-tested and prone to decay. Use them as weak priors only.
- **Mostly folklore or unproven:** lookahead, letdown, revenge, rivalry, altitude, referee crews, injury lag, KenPom-luck ATS systems.
- **Model-design implication:** the academic consensus that the closing spread is about 50/50 efficient means the model's value must come from **timing** (beating openers before information is priced) and **niches** (early season, low-majors, totals). A broad static bias will not do it. Use the closing line as both a feature and the benchmark, and track CLV as the primary metric.

### Gaps
- I found no 2020-2026 peer-reviewed study using a large modern CBB odds dataset that tests overall closing-line efficiency, the favorite-longshot bias or totals bias. The most recent full-market academic test of CBB spreads I found is Paul & Weinbach (2005, data to 2004), apart from Hickman & Metz's accuracy study.
- I found no MIT Sloan conference paper on CBB betting inefficiencies in this pass.
- Many primary sources could not be read in full (Action Network returned 403; JEF, *Applied Economics* and Douglas were paywalled). Effect sizes for those papers are from abstracts only.
