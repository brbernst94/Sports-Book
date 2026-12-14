# Edge analysis v1: college basketball spreads and totals

Data: 57,125 games, 2007-08 to 2020-21, opening and closing lines from the free
sportsbookreviewsonline archive (the book is not named). Every angle was found on
2008-2016 and then checked on 2017-2021 (the holdout). It only counts if it
holds in both. Break-even at -110 is 52.38%; at -105 it is 51.22%.

Team ratings are rebuilt each day using only games played before that day, so
there is no look-ahead (`analysis/ratings.py`).

## Bottom line

1. **The closing line is efficient on static angles.** Spread size, home/road,
   neutral site and month: nothing beats 52.4% in both periods.
2. **Beating the opener is where the money is.** Betting the opener in the
   direction the line later moved wins 55% on moves of 1-1.75 points, 59% on
   2-3 points and 65% on 3+ points, in both periods. The job is to predict the
   move.
3. **We can predict the move, best on totals.** We rate each team from prior
   closing lines, then bet the opener toward our number when the gap is big:

| Strategy (Jan-Feb only) | 2008-16 | 2017-21 | CLV per bet | Bets per season |
|---|---|---|---|---|
| Totals, gap of 4+ points | 54.8% (n=4,392) | 54.8% (n=4,453) | +1.2 to +1.7 pts | ~630 |
| Spreads, gap of 2+ points | 52.3% (n=7,679) | 53.1% (n=5,375) | +0.4 pts | ~950 |

   - Totals: 13 of 14 seasons above break-even, and CLV positive every season.
     About +4.6% ROI at -110.
   - Spreads: break-even to +1.4% ROI at -110, better at reduced juice.
4. **November loses (48%).** Our ratings only have last season's data then. To
   fix it we need roster-based preseason ratings (transfers, returning
   minutes), and that's the biggest open opportunity.
5. **Dead ends:**
   - Halftime lines: fading or following first-half surprises shows no edge.
   - Static spread biases.
6. **Small static edge:** unders when the closing total is 155+ hit 53.6% and
   52.9% (n=3,743).

## 2025-26 check on real book data (partial: Nov to early Jan)

This uses Pinnacle's close as the truth, with ratings rebuilt from Pinnacle
closes and no look-ahead (`analysis/validate_2026.py`).

- Spread signal, gap of 2+ points, bets at each book's first-seen line:
  - Jan-Feb so far: **+0.35 pts CLV**, beats Pinnacle's close 53% of the
    time vs worse 28%. This matches the archive result (+0.36 to 0.43).
  - Nov-Dec: +0.10 to 0.13 pts, weak, as the archive predicted.
  - The CLV is similar at every book. DraftKings and FanDuel post about
    21 hours before tip and Pinnacle about 16 hours before.
- **Line shopping near tip:** 12-16% of each US book's lines sit 1+ point
  off Pinnacle's close (BetMGM is the most often off). This is the simplest
  repeatable edge, and the fastest way to get an account limited.

## Caveats

- We don't know which book or what posting time the archive's "opener" comes
  from. Today the first lines come from DraftKings/FanDuel about 44 hours out
  and Pinnacle about 8 hours out, so it has to be re-checked on modern data.
- 126 archive rows with obvious errors were dropped (flipped signs, totals in
  the spread column).
- Opening limits are low. The edge is real, but how much we can bet on it is
  capped.

## Next

- Re-test the spread signal on 2025-26 Pinnacle and US-book openers (backfill
  in progress).
- Totals need their own 2025-26 backfill (about 16k more API credits).
- Add a roster-based preseason prior to fix November.

## Update: least-bet conferences (SWAC, MEAC, NEC)

These are the lowest-limit, least-scrutinized leagues. Same strategy as above:
bet the opener toward our ratings when the gap is 2+ points.

**Archive, 2010-2021** (real line coverage mostly 2019-21):

| Group | Jan-Feb bets | Win% vs opener |
|---|---|---|
| SWAC | 124 | 62.9% |
| NEC | 100 | 61.0% |
| MEAC | 97 | 53.6% |
| All other D-I | 12,727 | 52.4% |

- The edge holds even against the closing line (56%, z=2.7). The late market
  in these leagues doesn't correct it.
- It is not just "bet underdogs": plain underdogs in these leagues went 50.6%.

**2025-26 out of sample** (ratings rebuilt from Pinnacle closes, graded on
ESPN final scores):

| Group, Jan-Feb, gap 2+ | Best first-seen line | Pinnacle opener only |
|---|---|---|
| SWAC | 64.5% (n=62) | 62.2% (n=45) |
| NEC | 55.6% (n=54) | 51.2% (n=41) |
| MEAC | 38.7% (n=31) | 34.8% (n=23) |
| All other D-I | 54.3% (n=1,583) | 53.3% (n=1,231) |

**Read:**
- **SWAC is the standout,** and it held on data the model never saw.
  - About 60-70 bets a season, at tiny limits (Pinnacle's low-major limits
    are about 1/6 of normal).
  - The sample is still small: 62 bets has a +/- 12 point 95% range.
- MEAC is out.
- The broad D-I version (54%, about 1,500 bets in Jan-Feb) is the part that
  can scale.

## Update: tuned model (v1.1)

The ratings were being pulled toward average too hard (ridge alpha 2.0). That
compressed team gaps and inflated home court to about 4.5 points. Tuned on the
2008-21 archive only, alpha 0.1 wins: home court of about 3.8, ratings closer
to the market, and Jan-Feb went from 52.6% to 54.3% vs the opener (z=8.5),
with CLV rising from +0.40 to +0.65 points.

One-shot confirmation on 2025-26 (one bet per game at the best first-seen
line):

| Group, all months, gap 2+ | v1 (alpha 2) | v1.1 (alpha 0.1) |
|---|---|---|
| All D-I excl. SWAC/MEAC/NEC | 53.4% (n=3,148) | **56.0% (n=2,711), +1.0 pt CLV** |
| Same, gap 4+ | 54.4% (n=1,549) | **58.0% (n=842)** |
| SWAC | 60.6% (n=71) | 59.7% (n=62) |
| NEC | 56.1% (n=57) | 59.1% (n=44) |
| MEAC | 38.5% (n=39) | 33.3% (n=33): tracked, not trusted |

The live paper-trading feed uses v1.1.

## Update: the adverse-move skip is now a flag (12/10)

The 1.5-point "market moved against us" skip came from archive tests that used the open-to-close move, which isn't known when we bet. Measured at pick time on 2025-26 (`analysis/adverse_open_def.py`, v1.1 picks, best first-seen line, 3h+ before tip):

- No move before the pick: 55.1% (n=1,734)
- Moved against us under 1.5: 52.6% (n=677)
- Moved against us 1.5-3: 61.6% (n=138)
- Moved against us 3+: 54.8% (n=31)

Skipped picks did not lose, so the feed now bets them and records `mkt_move_against` for tracking. The opener is now the earliest-posted lines, since books that post after news never show a move.

## Update: minimum gap raised to 2.5 (12/11)

2025-26 v1.1 picks by gap (`analysis/gap_buckets.py`): 2-2.5: 52.3% (n=654, below break-even); 2.5-3: 55.1%; 3-4: 55.6%; 4-5: 56.5%; 5-8: 56.6% (CLV +1.48, the best bucket). Gap 2.5+ overall: 55.8%, ROI +6.6% (n=2,030) vs 55.0% / +4.9% at 2+. The feed and the betting card now use 2.5+, and "bet down to" is model + 2.5.

## Update: no 20+ point underdogs in Nov-Dec (12/13)

After going 0-5 on 20+ point dogs on 12/12-13, checked 2025-26 by month (`analysis/big_dogs_by_month.py`, gap 2.5+): taking 20+ points went 52.8% in Nov-Dec (n=142, break-even) vs 66.7% in Jan-Mar (n=27). Everything else: 55.4% Nov-Dec, 54.9% Jan-Mar. Likely cause: early-season ratings for weak teams rest on few D-I games and get pulled toward average, so the model overrates them against power teams. The feed skips 20+ point dogs in November and December.

## Update: price limit and which books to bet (12/14)

`analysis/juice_cap.py`, 2025-26, gap 2.5-8, first-seen lines 3h+ before tip.

- Price cap barely matters when shopping all books: -115 cap ROI +7.6%, -120 +6.5%, no cap +6.8%. Few first-seen lines are worse than -120.
- FanDuel only, by price on our side: -110 or better 52.5% (+1.2% ROI, n=813); -111 to -115 53.6% (+0.5%); -116 to -120 56.7% (+4.1%, n=270); -121 to -125 47.1% (-14.5%, n=34, but CLV +2.0, so likely noise). Keep the -120 limit.
- Bigger finding: FanDuel alone is the weakest single book, at 53.4% and +1.3% ROI (n=1,326). Best of all books is about +6.5%. FanDuel plus one more book: + Caesars +4.8%, + BetMGM +4.1%, + DraftKings +3.7%. Line shopping across two legal books roughly triples ROI.
