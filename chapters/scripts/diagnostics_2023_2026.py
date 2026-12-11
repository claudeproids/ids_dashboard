import sys, re, numpy as np, pandas as pd
df = pd.read_csv(sys.argv[1], sep=";", skiprows=2, na_values=[".", ".."], encoding="ascii")
month_cols = [c for c in df.columns if re.match(r"^\d{4} [A-Z][a-z]+$", c) and not c.endswith("Annual")]  # monthly only
assert not any(c.endswith("Annual") for c in month_cols)
dots = df["Geolocation"].str.len() - df["Geolocation"].str.lstrip(".").str.len()
name = df["Geolocation"].str.lstrip(".")
is_city = name.str.match(r"^City of ") | (name == "Zamboanga City")
rm = df["Commodity"] == "RICE, REGULAR-MILLED, 1 KG"
P = df.loc[rm & (dots == 4) & ~is_city].set_index(name[rm & (dots == 4) & ~is_city])[month_cols].T
P.index = pd.to_datetime(P.index, format="%Y %B")
P = P.dropna(axis=1, how="all")                        # drops Batanes, Sulu
print("provinces used:", P.shape[1])
nat = df.loc[rm & (dots == 0), month_cols].T.squeeze(); nat.index = pd.to_datetime(nat.index, format="%Y %B")
mom = P.pct_change(fill_method=None) * 100              # consecutive months only (no gaps in the 79 series)

win = mom.loc["2023-01":"2026-11"]
tab = pd.DataFrame({
    "national_price": nat.loc["2023-01":"2026-11"].round(2),
    "median_MoM%": win.median(axis=1).round(2),
    "share>=1%": (win >= 1).mean(axis=1).round(3),
    "share>=3%": (win >= 3).mean(axis=1).round(3),
    "share>=5%": (win >= 5).mean(axis=1).round(3)})
tab.index = tab.index.strftime("%Y-%m")
print(tab.to_string())

print("\nConcentration: share of a block's province-months at/above each cut-off that fall in the block's 3 highest months")
blocks = {"Dec22-Nov23": ("2022-12", "2023-11"), "Dec23-Nov24": ("2023-12", "2024-11"),
          "Dec24-Nov25": ("2024-12", "2025-11"), "Dec25-Nov26": ("2025-12", "2026-11")}
rows = []
for b, (s, e) in blocks.items():
    w = mom.loc[s:e]
    for c in (1, 3, 5):
        per = (w >= c).sum(axis=1)
        top3 = per.sort_values(ascending=False).head(3)
        rows.append((b, f">={c}%", round(top3.sum() / per.sum(), 3) if per.sum() else np.nan,
                     ", ".join(top3.index.strftime("%Y-%m"))))
print(pd.DataFrame(rows, columns=["block", "cut-off", "share_in_top3_months", "top3_months"]).to_string(index=False))

print("\nQuirino check (PHP/kg):")
nb = ["Quirino", "Isabela", "Nueva Vizcaya", "Cagayan", "Aurora", "Nueva Ecija"]
q = P.loc["2025-12":"2026-08", nb].round(2); q.index = q.index.strftime("%Y-%m"); print(q.to_string())
m = mom.loc["2026-01":"2026-08", nb].round(2); m.index = m.index.strftime("%Y-%m"); print("MoM %:\n" + m.to_string())
r = df.loc[(name == "II - Cagayan Valley") & rm, month_cols].T.squeeze(); r.index = pd.to_datetime(r.index, format="%Y %B")
print("Region II row:", r.loc["2026-02":"2026-06"].round(2).to_dict())

print("\nFinal block Dec25-Nov26: share of province-months at/above each cut-off falling in Dec 2025-Apr 2026 (5 months)")
w = mom.loc["2025-12":"2026-11"]
for c in (1, 3, 5):
    per = (w >= c).sum(axis=1)
    print(f">={c}%: {per.loc['2025-12':'2026-04'].sum() / per.sum():.3f}")
print("\nShare of variance of the 0/1 indicator explained by month (between-month / total), per block:")
for b, (s_, e) in blocks.items():
    w = mom.loc[s_:e]
    for c in (1, 3, 5):
        x = (w >= c).astype(float)
        tot = x.values.var(); between = (x.mean(axis=1) ** 2).mean() - x.values.mean() ** 2
        print(b, f">={c}%", round(between / tot, 3) if tot > 0 else "n/a")
