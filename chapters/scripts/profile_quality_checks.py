import sys, re, numpy as np, pandas as pd, openpyxl
csv, xlsx = sys.argv[1], sys.argv[2]
wb = openpyxl.load_workbook(xlsx, read_only=True)
for ws in wb.worksheets:
    print("sheet:", ws.title, "dims:", ws.max_row, "x", ws.max_column)
    rows = list(ws.iter_rows(values_only=True))
    for r in rows[:4]: print("  head:", [x for x in r[:5]])
    for r in rows[-12:]:
        vals = [x for x in r if x is not None]
        if vals and not isinstance(vals[0], (int, float)): print("  tail:", vals[:4])
print("workbook properties:", wb.properties.created, wb.properties.modified, wb.properties.creator)

df = pd.read_csv(csv, sep=";", skiprows=2, na_values=[".", ".."], encoding="ascii")
month_cols = [c for c in df.columns if re.match(r"^\d{4} [A-Z][a-z]+$", c) and not c.endswith("Annual")]
rm = df[df["Commodity"] == "RICE, REGULAR-MILLED, 1 KG"].set_index("Geolocation")[month_cols]
prov = rm[[g.startswith("....") and not g.lstrip(".").startswith("City of") and g.lstrip(".") != "Zamboanga City" for g in rm.index]]
d = prov.T.diff()
print("\nShare of province MoM changes exactly 0:", round(float((d == 0).sum().sum() / d.notna().sum().sum()), 4))
runs = {}
for g, s in prov.T.items():
    s = s.dropna(); best = cur = 1
    for a, b in zip(s.values[:-1], s.values[1:]):
        cur = cur + 1 if a == b else 1; best = max(best, cur)
    runs[g.lstrip(".")] = best
r = pd.Series(runs).sort_values(ascending=False)
print("Longest run of identical monthly prices, top 10 provinces:\n", r.head(10).to_string())
print("Provinces with a run >= 6 months:", int((r >= 6).sum()))
mom = prov.T.pct_change(fill_method=None) * 100
st = mom.stack()
print("\nLargest 8 MoM rises (%):"); print(st.sort_values(ascending=False).head(8).round(2).to_string())
print("Largest 5 MoM falls (%):"); print(st.sort_values().head(5).round(2).to_string())
print("\nPrice range (PHP/kg) provinces: min %.2f max %.2f" % (prov.min().min(), prov.max().max()))
