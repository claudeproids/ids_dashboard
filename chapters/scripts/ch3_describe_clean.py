"""Chapter 3.1 and 3.2: data description, quality checks and cleaning counts.

Usage: python -I ch3_describe_clean.py <path to 2M4ARN01.csv>

The raw file is read only; nothing is written back to it.
Statistics over the whole file are labelled DESCRIPTION ONLY.
Cleaning parameters are computed from the pre-block training windows only.
"""
import sys, re
import numpy as np, pandas as pd

path = sys.argv[1]
COM = "RICE, REGULAR-MILLED, 1 KG"

# ---------- 1. Raw read: every code kept as text ----------
raw = pd.read_csv(path, sep=";", skiprows=2, dtype=str, encoding="ascii", keep_default_na=False)
print("== 1. File structure")
print("rows x cols:", raw.shape)
all_cols = list(raw.columns)
annual = [c for c in all_cols if c.endswith("Annual")]
month_cols = [c for c in all_cols if re.match(r"^\d{4} [A-Z][a-z]+$", c) and not c.endswith("Annual")]
print("month columns:", len(month_cols), month_cols[0], "->", month_cols[-1])
print("annual columns:", len(annual), annual[0], "->", annual[-1])
print("commodities:", raw["Commodity"].nunique())
print(raw["Commodity"].value_counts().to_string())
print("geolocations:", raw["Geolocation"].nunique())

# ---------- 2. Hierarchy for the study commodity ----------
rm = raw[raw["Commodity"] == COM].copy()
dots = rm["Geolocation"].str.len() - rm["Geolocation"].str.lstrip(".").str.len()
rm["name"] = rm["Geolocation"].str.lstrip(".")
rm["level"] = dots
is_city = rm["name"].str.match(r"^City of ") | (rm["name"] == "Zamboanga City")
rm["kind"] = np.select([dots == 0, dots == 2, (dots == 4) & is_city, dots == 4],
                       ["national", "region", "city", "province"], "other")
print("\n== 2. Regular-milled rows by kind")
print(rm["kind"].value_counts().to_string())
print("other dot levels:", sorted(rm["level"].unique()))
print("national/region labels:", rm.loc[rm.kind.isin(["national", "region"]), "name"].tolist())

# ---------- 3. Codes ----------
def code_counts(frame, cols):
    v = frame[cols].stack()
    return {"numeric": int(pd.to_numeric(v, errors="coerce").notna().sum()),
            "'.'": int((v == ".").sum()), "'..'": int((v == "..").sum()),
            "empty": int((v == "").sum()), "other": int(((v != ".") & (v != "..") & (v != "") & pd.to_numeric(v, errors="coerce").isna()).sum())}
print("\n== 3. Cell codes")
print("whole file, month cols:", code_counts(raw, month_cols))
print("whole file, annual cols:", code_counts(raw, annual))
prov_raw = rm[rm.kind == "province"]
print("RM provinces, month cols:", code_counts(prov_raw, month_cols))
v = prov_raw.set_index("name")[month_cols]
dot1 = (v == ".").sum()
print("months where any province has '.':", dot1[dot1 > 0].to_dict())
print("RM provinces '..' by year:", {y: int((v[[c for c in month_cols if c.startswith(y)]] == "..").sum().sum()) for y in sorted({c[:4] for c in month_cols})})

# ---------- 4. Province panel ----------
P = v.apply(pd.to_numeric, errors="coerce").T
P.index = pd.to_datetime(P.index, format="%Y %B")
empty = P.columns[P.isna().all()].tolist()
print("\n== 4. Province rows with no value at all:", empty)
P = P.drop(columns=empty)
P = P.loc["2018-01-01":"2026-11-01"]   # Dec 2026 is '.' everywhere
print("panel provinces:", P.shape[1], "months:", P.shape[0], "observed province-months:", int(P.notna().sum().sum()),
      "possible:", P.size, "missing:", int(P.isna().sum().sum()))

# duplicates and ordering
print("\n== 5. Duplicates and ordering")
print("duplicate Geolocation x Commodity (whole file):", int(raw.duplicated(["Geolocation", "Commodity"]).sum()))
print("duplicate province names in RM panel:", int(prov_raw["name"].duplicated().sum()))
print("months strictly increasing:", bool(P.index.is_monotonic_increasing and P.index.is_unique))
ym = pd.to_datetime(month_cols, format="%Y %B")
print("no missing calendar month in header:", bool((pd.Series(ym).diff().dropna().dt.days.between(28, 31)).all()))
print("RM price range: %.2f to %.2f PHP/kg" % (P.min().min(), P.max().max()))

# Maguindanao and its successors
print("\n== 6. Maguindanao rows (any commodity)")
mg = raw[raw["Geolocation"].str.contains("Maguindanao", case=False)]
print(mg["Geolocation"].str.lstrip(".").value_counts().to_string())
m = P["Maguindanao"]
print("Maguindanao RM first/last observed:", m.first_valid_index().date(), m.last_valid_index().date(),
      "missing months:", int(m.isna().sum()))
print("Maguindanao RM missing months list:", [d.strftime("%Y-%m") for d in m[m.isna()].index])

# gaps and late starts
print("\n== 7. Gaps and late starts")
rows = []
for p in P.columns:
    s = P[p]; first, last = s.first_valid_index(), s.last_valid_index()
    inner = s.loc[first:last]
    isn = inner.isna().astype(int)
    grp = (isn.diff() != 0).cumsum()
    runs = isn.groupby(grp).sum()[isn.groupby(grp).first() == 1]
    rows.append(dict(province=p, first=first.strftime("%Y-%m"), last=last.strftime("%Y-%m"),
                     late_start=first > P.index[0], interior_missing=int(isn.sum()),
                     longest_gap=int(runs.max()) if len(runs) else 0, n_gaps=len(runs)))
G = pd.DataFrame(rows).set_index("province")
print("late starts:", int(G.late_start.sum()), G[G.late_start][["first"]].to_dict()["first"])
print("ends before Nov 2026:", G[G["last"] != "2026-11"]["last"].to_dict())
print("provinces with any interior gap:", int((G.interior_missing > 0).sum()))
print("gap length distribution (provinces by longest gap):", G.longest_gap.value_counts().sort_index().to_dict())
print(G[G.interior_missing > 0].sort_values("interior_missing", ascending=False).to_string())

# month-on-month changes, consecutive months only
mom = P.pct_change(fill_method=None) * 100
print("\n== 8. MoM changes")
print("computable MoM (both months observed):", int(mom.notna().sum().sum()))
lost = int((P.notna() & P.shift(1).isna() & (P.index > P.index[0])[:, None]).sum().sum())
print("observed months whose previous month is missing (no MoM):", lost)
print("exact-zero share (DESCRIPTION, whole file): %.4f" % float((mom == 0).sum().sum() / mom.notna().sum().sum()))

# ---------- training windows (cleaning parameters set here only) ----------
# Horizon 2 needs data through Oct of the year before the block's first target,
# so the earlier cut-off covers both horizons.
WIN = {"B1": ("2018-01-01", "2023-10-01"), "B2": ("2018-01-01", "2025-10-01")}

# identical-price runs
def run_lengths(s):
    s = s.dropna(); out = []; cur = 1
    for a, b in zip(s.values[:-1], s.values[1:]):
        if a == b: cur += 1
        else: out.append(cur); cur = 1
    out.append(cur); return out
print("\n== 9. Identical-price runs (run = consecutive observed months with the same price)")
for lab, (a, b) in {"whole file (DESCRIPTION)": ("2018-01-01", "2026-11-01"), **WIN}.items():
    L = pd.Series([r for p in P.columns for r in run_lengths(P.loc[a:b, p])])
    q = L[L >= 2]
    print(lab, "| runs>=2:", len(q), "| distribution:", q.value_counts().sort_index().to_dict(),
          "| P95 of runs>=2:", float(np.percentile(q, 95)) if len(q) else None)
    if lab != "whole file (DESCRIPTION)":
        # training-window rule: flag runs longer than the 95th percentile of runs >= 2
        cut = float(np.percentile(q, 95))
        print("   flag cut-off (runs longer than):", cut)

# WHOLE-RUN flags look ahead (a run is known only once it ends): DESCRIPTION ONLY (review point P1).
def flagged_runs(cut, a="2018-01-01", b="2026-11-01"):
    res = []
    for p in P.columns:
        s = P.loc[a:b, p].dropna(); start = 0
        vals = s.values
        for i in range(1, len(vals) + 1):
            if i == len(vals) or vals[i] != vals[i - 1]:
                ln = i - start
                if ln > cut: res.append((p, s.index[start].strftime("%Y-%m"), s.index[i - 1].strftime("%Y-%m"), ln))
                start = i
    return res
for lab, (a, b) in WIN.items():
    q = pd.Series([r for p in P.columns for r in run_lengths(P.loc[a:b, p])]); q = q[q >= 2]
    cut = float(np.percentile(q, 95))
    fr = flagged_runs(cut)
    print(lab, "cut", cut, "-> flagged runs in full panel:", len(fr), "provinces:", len({r[0] for r in fr}),
          "province-months in flagged runs:", sum(r[3] for r in fr))
    for sens in (cut - 1, cut + 1):
        fr2 = flagged_runs(sens)
        print("   sensitivity cut", sens, "runs:", len(fr2), "provinces:", len({r[0] for r in fr2}))
fr = flagged_runs(5)
print("runs of 6+ months (Chapter 1 descriptive count):", len({r[0] for r in fr}), "provinces;",
      sorted(fr, key=lambda r: -r[3])[:5])

# extreme changes: modified z-score per province, median and MAD from training window
print("\n== 10. Extreme changes (modified z-score, |M| > 3.5, NIST heuristic)")
def mz_flags(a, b, thr=3.5):
    tr = mom.loc[a:b]
    med, mad = tr.median(), (tr.sub(tr.median())).abs().median()
    M = 0.6745 * (mom - med) / mad.replace(0, np.nan)
    return M, med, mad
for lab, (a, b) in WIN.items():
    M, med, mad = mz_flags(a, b)
    print(lab, "provinces with MAD = 0 in training window:", mad[mad == 0].index.tolist())
    for thr in (3.0, 3.5, 5.0):
        f = M.abs() > thr
        print("  thr", thr, "flagged cells in training window:", int(f.loc[a:b].sum().sum()))
        # Post-window flag counts are deliberately not printed (review point P4).
    q = M.loc["2026-04-01", "Quirino"]   # one known case, ex-post DESCRIPTION only
    print("  Quirino Apr 2026: MoM %.2f%%, M = %.2f" % (mom.loc["2026-04-01", "Quirino"], q))
st = mom.stack()
print("largest rises (DESCRIPTION):", st.sort_values(ascending=False).head(5).round(2).to_dict())
print("largest falls (DESCRIPTION):", st.sort_values().head(3).round(2).to_dict())
qu = P["Quirino"].loc["2026-01-01":"2026-08-01"]
print("Quirino Jan-Aug 2026 prices:", qu.round(2).to_dict())

# month's share of variation in MoM (DESCRIPTION ONLY, whole file)
print("\n== 11. Share of MoM variance explained by calendar month (eta squared), DESCRIPTION ONLY")
s = mom.stack().rename("v").reset_index(); s.columns = ["month", "prov", "v"]
tot = ((s.v - s.v.mean()) ** 2).sum()
btw = s.groupby("month").v.apply(lambda x: len(x) * (x.mean() - s.v.mean()) ** 2).sum()
print("eta^2 (month):", round(btw / tot, 3), "n =", len(s))
btwp = s.groupby("prov").v.apply(lambda x: len(x) * (x.mean() - s.v.mean()) ** 2).sum()
print("eta^2 (province):", round(btwp / tot, 3))
