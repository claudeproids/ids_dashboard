"""Stage B: design parameters from training windows only (3.3 to 3.6).

Usage: python -I stageB_params.py <csv>
Every object used to set a parameter passes through rice_pipeline.train_view(), which asserts that
its maximum date is within the block's parameter window. No evaluation-block value is printed.
The k range, default k, tie rule, t, a and b are set from the B1 window (the earliest), and the
B2-window values are printed only as a stability check.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import rice_pipeline as rp

P = rp.load_panel(sys.argv[1])
mom_all = rp.mom_of(P)
K_MIN = 8                      # researcher's choice: monthly precision@k moves in steps of 1/k <= 0.125

def k_stats(m):
    rows = []
    vals = [r.dropna().sort_values(ascending=False).values for _, r in m.iterrows()]
    for k in range(1, 61):
        kth = np.array([v[k - 1] for v in vals]); nxt = np.array([v[k] for v in vals])
        tied_cnt = np.array([(v == v[k - 1]).sum() for v in vals])
        above = np.array([(v > v[k - 1]).sum() for v in vals])
        tie_assigned = np.where(tied_cnt > (k - above), k - above, 0)      # positives chosen by the random split
        rows.append(dict(k=k, share_kth_positive=(kth > 0).mean(), tie_rate=(kth == nxt).mean(),
                         mean_tied_at_kth=tied_cnt.mean(), tie_assigned_share=tie_assigned.sum() / (k * len(vals))))
    return pd.DataFrame(rows).set_index("k")

out = {}
for block in ("B1", "B2"):
    m = rp.train_view(mom_all, block).iloc[1:]          # target months Feb 2018 .. window end
    n_months = len(m)
    pos_count = (m > 0).sum(axis=1)
    ks = k_stats(m)
    k_max = int(math.floor(pos_count.median()))
    rng_k = ks.loc[K_MIN:k_max]
    k_default = int(rng_k["tie_rate"].idxmin())         # idxmin returns the smallest k among equal minima
    s_default = k_default / 79
    pooled = m.stack().dropna()
    t = {kk: float(np.quantile(pooled, 1 - kk / 79)) for kk in sorted({K_MIN, k_default, 12, 16, 20, 24, 28, k_max})}
    mu, sd = pooled.mean(), pooled.std()
    ab = {}
    for ma in (0.5, 1.0, 2.0):
        a = mu + ma * sd
        share = (m >= a).mean(axis=1)
        for mb in (0.5, 1.0, 2.0):
            b = share.mean() + mb * share.std()
            ab[(ma, mb)] = (a, b, share[share > b].index)
    out[block] = dict(n_months=n_months, k_max=k_max, k_default=k_default, s_default=s_default, ks=ks, t=t,
                      mu=mu, sd=sd, ab=ab, pos_med=pos_count.median(), pos_q=(pos_count.quantile(0.25), pos_count.quantile(0.75)))

for block in ("B1", "B2"):
    o = out[block]
    print(f"\n==== {block} parameter window (target months Feb 2018 .. {rp.PARAM_END[block][:7]}): {o['n_months']} months")
    print(f"Provinces with MoM > 0 per month: median {o['pos_med']:.0f}, IQR {o['pos_q'][0]:.0f}-{o['pos_q'][1]:.0f}")
    print(f"k_max = floor(median count of rising provinces) = {o['k_max']}; k_min = {K_MIN} (researcher's choice)")
    print(f"default k = k in [{K_MIN}, {o['k_max']}] with the lowest boundary tie rate (smallest k if equal) = {o['k_default']} (s = {o['s_default']:.3f})")
    sel = [kk for kk in (5, 8, 10, 12, 16, 20, 24, 28, 30, 32, 34, 36, 37, 40) if kk in o['ks'].index] + [o['k_default'], o['k_max']]
    print(o["ks"].loc[sorted(set(sel))].round(3).to_string())
    print(f"Tie-split share of positives at default k: {o['ks'].loc[o['k_default'], 'tie_assigned_share']:.3f}")
    print(f"Absolute target t = (1 - k/79) quantile of pooled training MoM: " + ", ".join(f"k={kk}: t={v:.2f}%" for kk, v in o["t"].items()))
    print(f"Pooled training MoM: mean {o['mu']:.3f}%, SD {o['sd']:.3f}%")
    print("Task 2 grid (a = mean + ma*SD of pooled MoM; b = mean + mb*SD of monthly share rising >= a): broad-rise months in window")
    for (ma, mb), (a, b, months) in o["ab"].items():
        print(f"  ma={ma}, mb={mb}: a={a:.2f}%, b={b:.3f} -> {len(months)} months" + (f": {[d.strftime('%Y-%m') for d in months]}" if ma == 1.0 and mb == 1.0 else ""))

print("\n==== Stability check: B2-window values with the B1-window rules")
print(f"k_max B2 = {out['B2']['k_max']} (B1: {out['B1']['k_max']}); default k B2 = {out['B2']['k_default']} (B1: {out['B1']['k_default']})")

# Task 2 with the B1-window a and b applied unchanged inside the B2 window
a1, b1, _ = out["B1"]["ab"][(1.0, 1.0)]
m2 = rp.train_view(mom_all, "B2").iloc[1:]
sh2 = (m2 >= a1).mean(axis=1); bm = sh2[sh2 > b1].index
print(f"Task 2, B1 rule (a={a1:.2f}%, b={b1:.3f}) inside B2 window: {len(bm)} broad-rise months: {[d.strftime('%Y-%m') for d in bm]}")

# fallback gate (DMO5): share of positive labels assigned by the tie split at the default k, B1 window
g = out["B1"]["ks"].loc[out["B1"]["k_default"], "tie_assigned_share"]
print(f"\nFallback gate (pre-registered threshold 0.10): tie-split share at default k in B1 window = {g:.3f} -> "
      + ("fallback NOT triggered" if g <= 0.10 else "fallback TRIGGERED"))

# regime flags: forecast months with each flag on, within each window
reg = rp.regime_table(P.index, include_eo118=True)
for block in ("B1", "B2"):
    r = rp.train_view(reg, block)
    print(f"Regime flags on (forecast months) within {block} window:", {c: int(r[c].sum()) for c in r.columns})

# training rows available (h1 and h2), feature completeness, B1 window only
med, mad = rp.flag_params(mom_all, "B1")
for h in (1, 2):
    rows = rp.build_rows(rp.train_view(P, "B1"), h, med, mad)        # built from masked prices only
    tr = rows[rows["tau"] <= pd.Timestamp(rp.PARAM_END["B1"])]
    assert tr["tau"].max() <= pd.Timestamp(rp.PARAM_END["B1"])
    print(f"h{h}, B1 window: training target months {tr['tau'].min():%Y-%m}..{tr['tau'].max():%Y-%m} "
          f"({tr['tau'].nunique()} months, {len(tr)} rows); rows with any missing feature: {int(tr[rp.FEATURES].isna().any(axis=1).sum())}")

# DSC3 null simulation (uses no data): mean precision@k over n months under random ranking, exactly k positives of 79
print("\n==== DSC3 null simulation (data-free): 95th percentile of mean lift (precision@k - k/79) under random ranking")
rng = np.random.default_rng(rp.SEED)
for kk in sorted({K_MIN, out["B1"]["k_default"], 20, out["B1"]["k_max"]}):
    line = f"k={kk}:"
    for n in (6, 9, 12, 24):
        sims = rng.hypergeometric(kk, 79 - kk, kk, size=(20000, n)).mean(axis=1) / kk - kk / 79
        line += f"  n={n}: {np.percentile(sims, 95):.3f}"
    print(line)

print("\nAssertions recorded:", len(rp.ASSERT_LOG))
