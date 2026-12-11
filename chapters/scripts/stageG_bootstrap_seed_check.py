"""Post-scoring DIAGNOSTIC (deviation 7): does any pre-registered interval conclusion depend on the bootstrap seed?
Re-runs the same month-block bootstrap as rice_pipeline.block_bootstrap (2,000 resamples, percentile 95%) on the
SAVED monthly differences in stageC2_months_*_h1.csv, for 50 seeds (20261210 to 20261259). Not a result; changes no
criterion; the pre-registered seed's intervals remain the reported ones. Run: python -I stageG_bootstrap_seed_check.py"""
import csv, os, numpy as np
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
def bb(d, seed, n=2000):
    rng = np.random.default_rng(seed); d = np.asarray(d, float)
    m = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(n)]
    return float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))
lines = ["Bootstrap seed check (diagnostic; 50 seeds; horizon 1, k = 8; saved monthly rows)"]
for b in ("B1", "B2"):
    r = list(csv.DictReader(open(os.path.join(OUT, f"stageC2_months_{b}_h1.csv"))))
    for base in ("base_same_as_last_month", "base_seasonal_naive", "base_no_spike"):
        d = [float(x["precision"]) - float(x[base]) for x in r]
        iv = [bb(d, s) for s in range(20261210, 20261260)]
        lo = [a for a, _ in iv]; hi = [c for _, c in iv]
        excl = sum(1 for a, c in iv if a > 0 or c < 0)
        p = bb(d, 20261210)
        lines.append(f"{b} vs {base[5:]}: seed 20261210 [{p[0]:+.3f}, {p[1]:+.3f}]; lower end {min(lo):+.3f} to {max(lo):+.3f}; upper end {min(hi):+.3f} to {max(hi):+.3f}; excludes 0 in {excl} of 50 seeds")
open(os.path.join(OUT, "stageG_bootstrap_seed_check.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
