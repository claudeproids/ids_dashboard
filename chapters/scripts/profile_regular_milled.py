import sys, re, numpy as np, pandas as pd
pd.set_option("display.width", 200); pd.set_option("display.max_rows", 200)
df = pd.read_csv(sys.argv[1], sep=";", skiprows=2, na_values=[".", ".."], encoding="ascii")

# ---- classify geolocation level ----
dots = df["Geolocation"].str.len() - df["Geolocation"].str.lstrip(".").str.len()
name = df["Geolocation"].str.lstrip(".")
is_city = name.str.match(r"^City of ") | (name == "Zamboanga City")
df["level"] = np.select([dots == 0, dots == 2, (dots == 4) & is_city, dots == 4],
                        ["national", "region", "city", "province"], "other")
df["name"] = name
lv = df.drop_duplicates("name")["level"].value_counts()
print("Geolocations by level:", lv.to_dict(), "| total:", lv.sum())

# ---- reshape: month columns only (drop Annual) ----
month_cols = [c for c in df.columns if re.match(r"^\d{4} [A-Z][a-z]+$", c) and not c.endswith("Annual")]
annual_cols = [c for c in df.columns if c.endswith("Annual")]
print("month columns:", len(month_cols), "| annual columns dropped:", len(annual_cols))
long = df.melt(id_vars=["name", "level", "Commodity"], value_vars=month_cols,
               var_name="period", value_name="price")
long["date"] = pd.to_datetime(long["period"], format="%Y %B")

rm = long[long["Commodity"] == "RICE, REGULAR-MILLED, 1 KG"].copy()
nonmiss = rm.dropna(subset=["price"])
print("\nRegular-milled: first month with any data:", nonmiss["date"].min().strftime("%Y-%m"),
      "| last month with any data:", nonmiss["date"].max().strftime("%Y-%m"))
lastcols = [c for c in month_cols if c.startswith("2026")]
print("2026 columns non-missing counts (all commodities):",
      {c: int(df[c].notna().sum()) for c in lastcols})
print("Annual columns non-missing (2026):", int(df["2026 Annual"].notna().sum()))

# ---- missing share by level and by year (regular-milled, through last data month) ----
last = nonmiss["date"].max()
rm_obs = rm[rm["date"] <= last]
print("\nMissing share by level (regular-milled, 2018-01 to", last.strftime("%Y-%m"), "):")
print(rm_obs.groupby("level")["price"].apply(lambda s: round(s.isna().mean(), 4)).to_string())
print("\nMissing share by year x level:")
print(rm_obs.assign(year=rm_obs["date"].dt.year).pivot_table(index="year", columns="level",
      values="price", aggfunc=lambda s: round(s.isna().mean(), 4)).to_string())

# ---- per-series gaps for provinces and cities ----
print("\nProvince/city series with any missing month (regular-milled):")
sub = rm_obs[rm_obs["level"].isin(["province", "city"])]
rows = []
for (n, l), g in sub.groupby(["name", "level"]):
    g = g.sort_values("date"); ok = g["price"].notna()
    if (~ok).any():
        first = g.loc[ok, "date"].min(); lastd = g.loc[ok, "date"].max()
        inner = g[(g["date"] >= first) & (g["date"] <= lastd)]["price"].isna().sum()
        rows.append((n, l, int((~ok).sum()), first.strftime("%Y-%m") if pd.notna(first) else "none",
                     lastd.strftime("%Y-%m") if pd.notna(lastd) else "none", int(inner)))
print(pd.DataFrame(rows, columns=["name", "level", "n_missing", "first_obs", "last_obs", "internal_gaps"]).to_string(index=False))

for kw in ["Maguindanao", "Negros", "Siquijor", "Davao de Oro", "Cotabato"]:
    print("rows matching", kw, ":", df.loc[df["name"].str.contains(kw), "name"].unique().tolist())

# ---- usable province-months and MoM changes ----
prov = rm_obs[rm_obs["level"] == "province"].sort_values(["name", "date"]).copy()
prov["prev_price"] = prov.groupby("name")["price"].shift(1)
prov["prev_date"] = prov.groupby("name")["date"].shift(1)
consecutive = (prov["date"] - prov["prev_date"]).dt.days.between(27, 32)
prov["mom"] = np.where(consecutive, prov["price"] / prov["prev_price"] - 1, np.nan)
print("\nProvinces:", prov["name"].nunique(),
      "| province-month cells:", len(prov),
      "| usable province-months (price present):", int(prov["price"].notna().sum()),
      "| usable MoM changes (both months present):", int(prov["mom"].notna().sum()))
q = [0.01, 0.05, 0.10, 0.25, 0.50, 0.75, 0.80, 0.85, 0.90, 0.95, 0.975, 0.99]
m = prov["mom"].dropna() * 100
print("\nMoM % change, provinces, regular-milled — quantiles:")
print(m.quantile(q).round(3).to_string())
print("mean %.3f | sd %.3f | min %.3f | max %.3f" % (m.mean(), m.std(), m.min(), m.max()))
print("\nMoM % change quantiles by year (provinces):")
yr = prov.dropna(subset=["mom"]).assign(year=lambda d: d["date"].dt.year, mom100=lambda d: d["mom"] * 100)
print(yr.groupby("year")["mom100"].quantile([0.5, 0.9, 0.95]).unstack().round(3).to_string())
print("usable MoM per year:", yr.groupby("year").size().to_dict())
