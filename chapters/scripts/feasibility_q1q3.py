import sys, re, numpy as np, pandas as pd
df = pd.read_csv(sys.argv[1], sep=";", skiprows=2, na_values=[".", ".."], encoding="ascii")
month_cols = [c for c in df.columns if re.match(r"^\d{4} [A-Z][a-z]+$", c) and not c.endswith("Annual")]
dots = df["Geolocation"].str.len() - df["Geolocation"].str.lstrip(".").str.len()
name = df["Geolocation"].str.lstrip(".")
is_city = name.str.match(r"^City of ") | (name == "Zamboanga City")
sel = (df["Commodity"] == "RICE, REGULAR-MILLED, 1 KG") & (dots == 4) & ~is_city
P = df.loc[sel].set_index(name[sel])[month_cols].T
P.index = pd.to_datetime(P.index, format="%Y %B"); P = P.dropna(axis=1, how="all")
mom = P.pct_change(fill_method=None) * 100
mom = mom.iloc[1:].dropna(how="all")                                   # first usable MoM = 2018-02

# 1) history available before each evaluation block (MoM months, province-MoMs)
for blk, start in [("Dec23-Nov24", "2023-12"), ("Dec25-Nov26", "2025-12")]:
    hist = mom.loc[:pd.Timestamp(start) - pd.offsets.MonthBegin(1)]
    print(f"{blk}: MoM months before block = {len(hist)} ({hist.index.min():%Y-%m} to {hist.index.max():%Y-%m}); province-MoMs = {int(hist.notna().sum().sum())}")

# 2) national 'broad rise' months, DESCRIPTIVE ONLY (share of provinces with MoM >= 3% above 0.5) - not a chosen definition
share3 = (mom >= 3).mean(axis=1)
broad = share3[share3 > 0.5]
print("\nMonths with >50% of provinces rising >=3% (descriptive):", [d.strftime("%Y-%m") for d in broad.index])
for blk, start in [("Dec23-Nov24", "2023-12"), ("Dec25-Nov26", "2025-12")]:
    print(f"  such months available before {blk}: {int((broad.index < pd.Timestamp(start)).sum())}")
for c in (0.3, 0.7):
    b = share3[share3 > c]
    print(f"  sensitivity: months with share >{c}: {len(b)} total; before Dec23: {int((b.index < pd.Timestamp('2023-12')).sum())}; before Dec25: {int((b.index < pd.Timestamp('2025-12')).sum())}")

# 3) within-month spread across provinces (IQR of MoM %), by block - descriptive
blocks = {"Dec22-Nov23": ("2022-12", "2023-11"), "Dec23-Nov24": ("2023-12", "2024-11"),
          "Dec24-Nov25": ("2024-12", "2025-11"), "Dec25-Nov26": ("2025-12", "2026-11")}
print("\nWithin-month cross-province IQR of MoM % (median over the block's 12 months) and share of exact-zero MoM:")
for b, (s, e) in blocks.items():
    w = mom.loc[s:e]
    iqr = (w.quantile(0.75, axis=1) - w.quantile(0.25, axis=1)).median()
    print(f"  {b}: median IQR = {iqr:.2f} pp; exact-zero share = {(w == 0).mean().mean():.3f}")

# 4) ties at the top: per month, how many provinces share the k-th largest MoM value (k = 8, 16, 24 illustrative only)
print("\nTies at a top-k cut (illustrative k; not a choice of k): months with a tie at the k-th value")
for k in (8, 16, 24):
    ties = 0
    for d, row in mom.loc["2018-02":].iterrows():
        v = row.dropna().sort_values(ascending=False)
        kth = v.iloc[k - 1]
        if (v == kth).sum() > 1: ties += 1
    print(f"  k={k}: {ties} of {len(mom)} months")
