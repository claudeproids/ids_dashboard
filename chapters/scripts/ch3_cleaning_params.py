"""Chapter 3.2: cleaning parameters from training windows, flags and sensitivity counts.

Usage: python -I ch3_cleaning_params.py <path to 2M4ARN01.csv>
"""
import sys, re
import numpy as np, pandas as pd

path = sys.argv[1]
COM = "RICE, REGULAR-MILLED, 1 KG"
raw = pd.read_csv(path, sep=";", skiprows=2, dtype=str, encoding="ascii", keep_default_na=False)
month_cols = [c for c in raw.columns if re.match(r"^\d{4} [A-Z][a-z]+$", c) and not c.endswith("Annual")]
rm = raw[raw["Commodity"] == COM].copy()
dots = rm["Geolocation"].str.len() - rm["Geolocation"].str.lstrip(".").str.len()
rm["name"] = rm["Geolocation"].str.lstrip(".")
is_city = rm["name"].str.match(r"^City of ") | (rm["name"] == "Zamboanga City")
prov = rm[(dots == 4) & ~is_city].set_index("name")

# decimals and value format
vals = prov[month_cols].stack()
num = vals[~vals.isin([".", ".."])]
print("== Value format: decimals per value:", num.str.split(".").str[1].str.len().value_counts().to_dict())

# Annual column = mean of months? (DESCRIPTION, used only to justify dropping it)
P = prov[month_cols].apply(pd.to_numeric, errors="coerce")
diffs = []
for y in range(2018, 2026):
    mc = [c for c in month_cols if c.startswith(str(y))]
    ann = pd.to_numeric(prov[f"{y} Annual"], errors="coerce")
    d = (ann - P[mc].mean(axis=1).round(2)).abs().dropna()
    diffs.append(d)
d = pd.concat(diffs)
print("== Annual vs mean of 12 months (2018-2025): n =", len(d), "max abs diff = %.3f" % d.max(),
      "share within 0.01 =", round(float((d <= 0.0100001).mean()), 3))

P = P.T; P.index = pd.to_datetime(P.index, format="%Y %B")
P = P.dropna(axis=1, how="all").loc[:"2026-11-01"]
mom = P.pct_change(fill_method=None) * 100
WIN = {"B1": "2023-10-01", "B2": "2025-10-01"}

def eta2(frame):
    s = frame.stack().dropna()
    g = s.groupby(level=0)
    tot = ((s - s.mean()) ** 2).sum()
    return float((g.size() * (g.mean() - s.mean()) ** 2).sum() / tot)
print("\n== Month share of MoM variance (eta^2)")
print("whole file (DESCRIPTION ONLY): %.3f" % eta2(mom))
for b, end in WIN.items():
    print(f"{b} training window to {end[:7]}: %.3f" % eta2(mom.loc[:end]))

# ---- Run flag: same price in >= L consecutive months; anchor L = 5 (more than 3 carried months) ----
# WHOLE-RUN detection looks ahead (a run is known only once it ends): DESCRIPTION and ex-post check only (P1).
def runs(P, L, a=None, b=None):
    out = []
    for p in P.columns:
        s = P[p].loc[a:b].dropna(); v = s.values; start = 0
        for i in range(1, len(v) + 1):
            if i == len(v) or v[i] != v[i - 1]:
                if i - start >= L: out.append((p, s.index[start], s.index[i - 1], i - start))
                start = i
    return out
print("\n== Identical-price runs (flag when the same price appears in >= L consecutive months)")
for b, end in WIN.items():
    allruns = pd.Series([r[3] for r in runs(P, 2, None, end)])
    print(f"{b} training window: runs>=2 = {len(allruns)}, P95 = {np.percentile(allruns,95):.2f}, P90 = {np.percentile(allruns,90):.2f}")
for L in (4, 5, 6):
    R = runs(P, L)
    zero_cells = sum(r[3] - 1 for r in R)           # zero changes inside flagged runs
    end_jumps = sum(1 for r in R if r[2] < P.index[-1])  # change that ends the run
    print(f"L={L}: runs {len(R)}, provinces {len({r[0] for r in R})}, province-months in runs {sum(r[3] for r in R)}, "
          f"zero MoM inside runs {zero_cells}, run-ending changes {end_jumps}")
    for b, end in WIN.items():
        Rt = runs(P, L, None, end)
        print(f"     within {b} training window: runs {len(Rt)}, province-months {sum(r[3] for r in Rt)}")
R5 = runs(P, 5)
print("L=5 runs:", [(r[0], r[1].strftime('%Y-%m'), r[2].strftime('%Y-%m'), r[3]) for r in sorted(R5, key=lambda r: r[1])])
print("run-ending changes, L=5 (%):", [(r[0], (P.index[P.index.get_loc(r[2]) + 1]).strftime('%Y-%m'),
      round(float(mom.loc[P.index[P.index.get_loc(r[2]) + 1], r[0]]), 2)) for r in R5 if r[2] < P.index[-1]])

# ---- Extreme-change flag ----
# Version A: own-history modified z-score (NIST) on raw MoM.
# Version B: same score on the deviation from the month's cross-province median.
dev = mom.sub(mom.median(axis=1), axis=0)
def mz(X, end):
    tr = X.loc[:end]; med = tr.median(); mad = (tr - med).abs().median()
    return 0.6745 * (X - med) / mad.replace(0, np.nan), mad
print("\n== Extreme-change flags")
for b, end in WIN.items():
    nxt = pd.Timestamp(end) + pd.offsets.MonthBegin(1)
    ntr = int(mom.loc[:end].notna().sum().sum())
    for lab, X in (("A raw MoM", mom), ("B deviation from month median", dev)):
        M, mad = mz(X, end)
        line = f"{b} {lab}: MAD=0 provinces {mad[mad==0].index.tolist()} | training MoM cells {ntr}"
        for thr in (3.0, 3.5, 5.0):
            f = M.abs() > thr
            line += f" | thr {thr}: train {int(f.loc[:end].sum().sum())} ({100*f.loc[:end].sum().sum()/ntr:.1f}%)"
            # post-window counts deliberately not printed (review point P4)
        print(line)
        print(f"     Quirino Apr 2026 score: {M.loc['2026-04-01','Quirino']:.2f}")
    M, _ = mz(dev, end)
    f = M.abs() > 3.5
    top = M.loc[:end].abs().stack().sort_values(ascending=False).head(5)
    print(f"     {b} version B, five largest |scores| in training window:",
          [(i[0].strftime('%Y-%m'), i[1], round(float(v), 1)) for i, v in top.items()])
    fm = f.loc[:end].sum(axis=1)
    print(f"     {b} version B flags by month in training window (top 5):", fm.sort_values(ascending=False).head(5).to_dict())

print("\nQuirino month median MoM Apr 2026: %.2f; deviation %.2f" % (mom.loc['2026-04-01'].median(), dev.loc['2026-04-01','Quirino']))

# ---- Maguindanao check (training window only) ----
print("\n== Maguindanao before/after Sept 2022, deviation from month median, B1 training window")
tr = dev.loc[:"2023-10-01"]
pre, post = tr.loc[:"2022-09-01"], tr.loc["2022-10-01":]
ratio = (post - post.median()).abs().median() / (pre - pre.median()).abs().median()
shift = post.median() - pre.median()
print("post months:", len(post), "pre months:", len(pre))
print("Maguindanao MAD ratio post/pre: %.2f, rank %d of %d (1 = largest)" % (ratio['Maguindanao'], ratio.rank(ascending=False)['Maguindanao'], len(ratio)))
print("Maguindanao median shift post-pre: %.2f pp, rank %d of %d by |shift|" % (shift['Maguindanao'], shift.abs().rank(ascending=False)['Maguindanao'], len(shift)))
print("ratio range across provinces: %.2f to %.2f; median %.2f" % (ratio.min(), ratio.max(), ratio.median()))
lvl = P['Maguindanao'].loc['2022-06-01':'2023-01-01']
print("Maguindanao prices Jun 2022-Jan 2023:", lvl.round(2).tolist())

# ---- Diagnosis aid: does a flagged change reverse the next month? ----
# Training-window diagnosis only: a flag is diagnosed only if its NEXT month is also inside
# the window, so no value after the window end is used (review points P2 and P4).
print("\n== Reversal check on version B flags (|M| > 3.5); r = -next MoM / this MoM; training windows only")
nxt_mom = mom.shift(-1)
for b, end in WIN.items():
    M, _ = mz(dev, end)
    last_flag_month = pd.Timestamp(end) - pd.offsets.MonthBegin(1)   # next month must be <= end
    f = ((M.abs() > 3.5) & nxt_mom.notna()).loc[:last_flag_month]
    r = (-nxt_mom / mom).loc[:last_flag_month][f].stack()
    out = {cut: int((r >= cut).sum()) for cut in (0.25, 0.5, 0.75)}
    print(f"{b}: flags diagnosable inside window (through {last_flag_month:%Y-%m}): {int(f.sum().sum())}; reversing at r>=0.25/0.5/0.75: {out}")
    rr = r[r >= 0.5]
    print(f"   {b} largest reversing flags (r >= 0.5):",
          [(i[0].strftime('%Y-%m'), i[1], round(float(mom.loc[i]), 2), round(float(nxt_mom.loc[i]), 2))
           for i in mom.stack().loc[rr.index].abs().sort_values(ascending=False).head(5).index])
# Quirino: ex-post DESCRIPTION of one known test-window case; never a rule or feature.
print("Quirino May 2026 MoM (ex-post description): %.2f; r = %.2f" % (mom.loc['2026-05-01','Quirino'], -mom.loc['2026-05-01','Quirino']/mom.loc['2026-04-01','Quirino']))

# ---- Trailing run length (no look-ahead; review point P1) ----
# trail[m] = number of consecutive months ending at m with the same price as m (1 if it differs from m-1).
# Known on the forecast date for m+1, because it uses months up to m only.
same = P.eq(P.shift(1)) & P.notna() & P.shift(1).notna()
trail = pd.DataFrame(index=P.index, columns=P.columns, dtype=float)
prev = pd.Series(0.0, index=P.columns)
for t in P.index:
    cur = np.where(same.loc[t], prev + 1, 1.0); cur = pd.Series(cur, index=P.columns).where(P.loc[t].notna())
    trail.loc[t] = cur; prev = cur.fillna(0)
# check: trailing value at the last month of each whole run equals the whole-run length
chk = all(trail.loc[r[2], r[0]] == r[3] for r in runs(P, 2))
print("\n== Trailing run length: equals whole-run length at each run's last month:", chk)
print("max trailing length:", int(trail.max().max()))
ends_run = P.ne(P.shift(1)) & P.notna() & P.shift(1).notna()     # month whose change ends the run held to m-1
for L in (4, 5, 6):
    inside = trail >= L                                         # zero-change months at position >= L of a run
    ender = ends_run & (trail.shift(1) >= L)                    # change that ends a trailing run of >= L
    print(f"L={L}: province-months with trailing run >= L: whole panel {int(inside.sum().sum())}"
          f" | B1 window {int(inside.loc[:WIN['B1']].sum().sum())} | B2 window {int(inside.loc[:WIN['B2']].sum().sum())}"
          f" ; run-ending changes: whole panel {int(ender.sum().sum())}"
          f" | B1 window {int(ender.loc[:WIN['B1']].sum().sum())} | B2 window {int(ender.loc[:WIN['B2']].sum().sum())}")
