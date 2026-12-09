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
