"""20+ point underdog picks (gap 2.5+) by part of season, 2025-26."""
import os, sys, runpy
sys.argv = ["x"]; os.environ["ALPHA"] = "0.1"
import io, contextlib
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    ns = runpy.run_path("analysis/gap_buckets.py")
best = ns["best"]; ats = ns["ats"]
best["month"] = best.commence_time.dt.tz_convert("America/New_York").dt.month
for label, m in [("taking 10+", best.dog_pts >= 10), ("taking 20+", best.dog_pts >= 20), ("rest", best.dog_pts < 10)]:
    for per, mm in [("Nov-Dec", best.month.isin([11, 12])), ("Jan-Mar", best.month.isin([1, 2, 3]))]:
        s = best[m & mm & (best.sig.abs() >= 2.5)]; a = ats(s.res)
        print(f"{label:12s} {per}: n={a['n']:4d} win%={a['win%']} clv={s.clv.mean():+.2f}")
