"""Stage B, S13: end-to-end smoke test of the pre-registered pipeline on a SYNTHETIC panel.

Usage: python -I stageB_smoke_test.py
Reads no real data. Every metric printed is from synthetic random-walk prices with no signal by
design, so a model should score near the random expectation k/79. The last check confirms that
real-data scoring is locked until Gate B is approved.
"""
import os, sys, time, warnings
warnings.filterwarnings("ignore", category=FutureWarning)   # scikit-learn 1.10: C -> alpha notice only
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import rice_pipeline as rp

t0 = time.time()
P = rp.synthetic_panel(seed=1)
print("SYNTHETIC panel shape:", P.shape, "| columns start with 'SYN':", all(c.startswith("SYN") for c in P.columns))
mom = rp.mom_of(P)
K = 8                                    # pre-registered default k
for block in ("B1", "B2"):
    med, mad = rp.flag_params(mom, block)
    for h in (1, 2):
        rows = rp.build_rows(P, h, med, mad)
        res = rp.tune(rows, block, h, K)
        best = rp.select(res, K)
        make = [m for n, p, m in rp.model_grid() if n == best[0] and p == best[1]][0]
        sc = rp.score_blocks(rows, block, h, K, make, synthetic=True)
        assert len(sc) == 12
        lo, hi = rp.block_bootstrap(sc["precision"] - sc["base_same_as_last_month"])
        print(f"SYNTHETIC {block} h{h}: selected {best[0]} {best[1]} (validation precision@{K} {best[2]:.3f}); "
              f"block mean precision@{K} {sc['precision'].mean():.3f} vs random {K/79:.3f}; "
              f"baselines: last-month {sc['base_same_as_last_month'].mean():.3f}, seasonal {sc['base_seasonal_naive'].mean():.3f}, "
              f"no-spike {sc['base_no_spike'].mean():.3f}" + (f", DC07 list {sc['base_dc07_list'].mean():.3f}" if 'base_dc07_list' in sc else "")
              + f"; bootstrap 95% interval of difference vs last-month [{lo:.3f}, {hi:.3f}]")

# tie rules, absolute target and log-change variant run without error
rows = rp.build_rows(P, 1, *rp.flag_params(mom, "B1"))
for rule in ("random", "include", "exclude"):
    y, tie = rp.relative_labels(rows, K, rule)
    per = pd.Series(y).groupby(rows["tau"].values).sum()
    print(f"SYNTHETIC tie rule {rule}: positives per month min {per.min()} max {per.max()}; tie-split positives {tie}")
print("SYNTHETIC absolute target t=2.64%: positive share", round(rp.absolute_labels(rows, 2.64).mean(), 3))
rows_log = rp.build_rows(P, 1, *rp.flag_params(mom, "B1"), use_log=True)
y_pct, _ = rp.relative_labels(rows, K, "include"); y_log, _ = rp.relative_labels(rows_log, K, "include")
print("SYNTHETIC log vs percentage change: relative labels identical:", bool((y_pct == y_log).all()))

# Task 2 rules on synthetic data (a, b as pre-registered)
share = (mom >= 3.17).mean(axis=1); broad = (share > 0.225).astype(int)
persist = broad.shift(1).fillna(0)
for block in ("B1", "B2"):
    m = pd.date_range(*rp.BLOCKS[block], freq="MS")
    print(f"SYNTHETIC Task 2 {block}: broad-rise months {int(broad.loc[m].sum())}; persistence hits {int(((persist.loc[m]==1)&(broad.loc[m]==1)).sum())}; never-rule hits 0")

# DC 07 list baseline is computed only at k = 34 or 37 in B2 (synthetic names never match, so it is a tie-only list here)
med, mad = rp.flag_params(mom, "B2"); rows2 = rp.build_rows(P, 1, med, mad)
sc34 = rp.score_blocks(rows2, "B2", 1, 34, rp.model_grid()[2][2], synthetic=True)
print("SYNTHETIC B2 h1 k=34 (logistic C=1): DC07 baseline column present:", "base_dc07_list" in sc34, "| at k=8 present:", "base_dc07_list" in sc)

# real-data lock
try:
    rp.score_blocks(rows, "B1", 1, K, rp.model_grid()[0][2], synthetic=False)
    print("LOCK FAILED: real-data scoring ran")
except AssertionError as e:
    print("Real-data lock holds:", e)
print("Masking assertions recorded:", len(rp.ASSERT_LOG))
print(f"Runtime {time.time()-t0:.0f} s")
