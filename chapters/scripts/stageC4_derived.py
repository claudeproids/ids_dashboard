"""Stage C4: figures for Chapters 4-5 derived only from saved Stage C outputs, plus whole-file
description for research question 2 (description only; computed after scoring; used for no decision).

Usage: python -I stageC4_derived.py <csv>
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import rice_pipeline as rp

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
B = ("same_as_last_month", "seasonal_naive", "no_spike")
print("==== Months lost and tied against each baseline (from stageC2_months_*.csv)")
for blk in ("B1", "B2"):
    for h in (1, 2):
        d = pd.read_csv(os.path.join(OUT, f"stageC2_months_{blk}_h{h}.csv"))
        for b in B:
            lost = d.loc[d.precision < d[f"base_{b}"], "tau"].str[:7].tolist()
            print(f"{blk} h{h} vs {b}: lost {len(lost)} {lost}")
        print(f"{blk} h{h}: monthly precision min {d.precision.min():.3f}, max {d.precision.max():.3f}; "
              f"hits per month (x8): {[int(round(x*8)) for x in d.precision]}")

print("\n==== k curve at selected k (from stageC2_kcurve_*.csv): model / last-month / seasonal / random")
for blk in ("B1", "B2"):
    for h in (1, 2):
        c = pd.read_csv(os.path.join(OUT, f"stageC2_kcurve_{blk}_h{h}.csv")).set_index("k")
        print(f"{blk} h{h}: " + "; ".join(f"k={k}: {c.at[k,'model']:.3f}/{c.at[k,'last_month']:.3f}/{c.at[k,'seasonal']:.3f}/{c.at[k,'random']:.3f}"
                                         for k in (8, 12, 16, 20, 24, 28, 34, 37)))
        print(f"   smallest margin over best baseline across k: {(c.model - c[['last_month','seasonal','random']].max(axis=1)).min():+.3f} "
              f"at k={int((c.model - c[['last_month','seasonal','random']].max(axis=1)).idxmin())}")

print("\n==== Errors by province (from stageC2_errors_by_province_*.csv)")
for blk in ("B1", "B2"):
    E = pd.read_csv(os.path.join(OUT, f"stageC2_errors_by_province_{blk}_primary_h1.csv"), index_col=0)
    print(f"{blk}: positives {int(E.positives.sum())}, caught {int(E.caught.sum())}, listed {int(E.listed.sum())}; "
          f"provinces listed at least once {int((E.listed>0).sum())}; positive at least once {int((E.positives>0).sum())}; "
          f"positive but never caught {int(((E.positives>0)&(E.caught==0)).sum())}")
    top = E.sort_values("listed", ascending=False).head(6)
    print("   most-listed: " + "; ".join(f"{i} listed {int(r.listed)}, caught {int(r.caught)}" for i, r in top.iterrows()))
    fr = E[E.flat_run_province]
    print(f"   long flat-run provinces ({len(fr)}): " + ", ".join(fr.index))
    for c, g in E.groupby("cluster"):
        print(f"   cluster {c}: {', '.join(g.index[:8])}{' ...' if len(g) > 8 else ''}")
both = pd.read_csv(os.path.join(OUT, "stageC2_errors_by_province_B1_primary_h1.csv"), index_col=0)[["positives", "caught"]].add(
       pd.read_csv(os.path.join(OUT, "stageC2_errors_by_province_B2_primary_h1.csv"), index_col=0)[["positives", "caught"]])
both["missed"] = both.positives - both.caught
print("Both blocks: most missed " + "; ".join(f"{i} {int(r.missed)} of {int(r.positives)}" for i, r in both.sort_values(["missed","positives"], ascending=False).head(6).iterrows()))

print("\n==== RQ2 description (whole file, Feb 2018 .. Nov 2026; description only, computed after scoring)")
P = rp.load_panel(sys.argv[1]); M = rp.mom_of(P).loc["2018-02-01":]
share = (M >= 3.17).mean(axis=1); broad = share[share > 0.225]
print(f"broad-rise months (a=3.17%, b=0.225), whole file: {len(broad)}: {[f'{t:%Y-%m}' for t in broad.index]}")
by_year = M.median(axis=1).groupby(M.index.year).agg(["mean", "min", "max"]).round(2)
print("median provincial MoM by year (mean / min / max of monthly medians, %):"); print(by_year.to_string())
rk = M.rank(axis=1, ascending=False)
top = (rk <= 8)
persist = [(top.iloc[t] & top.iloc[t - 1]).sum() for t in range(1, len(top))]
print(f"top-8 overlap between consecutive months (whole file): mean {np.mean(persist):.2f} of 8; share of months with 0 overlap {np.mean(np.array(persist)==0):.2f}")
cnt = top.sum().sort_values(ascending=False)
print("provinces most often in the monthly top 8 (whole file): " + "; ".join(f"{i} {int(v)}" for i, v in cnt.head(6).items()))
print(f"provinces never in the top 8: {int((cnt==0).sum())}")
