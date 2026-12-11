"""Stage A, S4: compare the XLSX and CSV cell by cell for regular-milled rows.

Usage: python -I stageA_xlsx_vs_csv.py <csv> <xlsx>
Reads both files without changing them. The XLSX has a two-row header (year row and month row)
and leaves Geolocation blank on the 2nd and 3rd commodity rows of each area, so it is filled down.
"""
import sys, re
import pandas as pd, numpy as np, openpyxl

csv, xlsx = sys.argv[1], sys.argv[2]
C = pd.read_csv(csv, sep=";", skiprows=2, dtype=str, encoding="ascii", keep_default_na=False)

ws = openpyxl.load_workbook(xlsx, read_only=True).worksheets[0]
rows = list(ws.iter_rows(values_only=True))
years, months = rows[2], rows[3]
cols, cur = [], None
for y, m in zip(years, months):
    if y is not None: cur = str(y)
    cols.append(None if m is None else f"{cur} {m}")
cols[0], cols[1] = "Geolocation", "Commodity"
data = [r for r in rows[4:] if r[1] is not None and str(r[1]).startswith("RICE")]
X = pd.DataFrame(data, columns=cols)
X["Geolocation"] = X["Geolocation"].ffill()
print("XLSX data rows:", len(X), "| CSV data rows:", len(C))
print("XLSX columns match CSV columns (names and order):", list(X.columns) == list(C.columns))
footer = [r for r in rows[4:] if not (r[1] is not None and str(r[1]).startswith("RICE")) and any(v is not None for v in r)]
print("XLSX non-data rows after header (footnotes etc.):", len(footer))

key = ["Geolocation", "Commodity"]
print("same Geolocation x Commodity keys in same order:", X[key].astype(str).equals(C[key]))

def norm(v):
    if v is None: return ""
    if isinstance(v, (int, float)): return f"{v:.2f}"
    return str(v).strip()

value_cols = [c for c in C.columns if c not in key]
Xs = X[value_cols].map(norm)
Cs = C[value_cols]
rm = C["Commodity"] == "RICE, REGULAR-MILLED, 1 KG"
dots = C["Geolocation"].str.len() - C["Geolocation"].str.lstrip(".").str.len()
name = C["Geolocation"].str.lstrip(".")
is_city = name.str.match(r"^City of ") | (name == "Zamboanga City")
prov = rm & (dots == 4) & ~is_city

for lab, mask in (("regular-milled province rows", prov), ("all rows", pd.Series(True, index=C.index))):
    a, b = Xs[mask.values], Cs[mask.values]
    eq = (a.values == b.values)
    print(f"\n{lab}: cells compared {eq.size}, identical {int(eq.sum())}, different {int((~eq).sum())}")
    if (~eq).any():
        idx = np.argwhere(~eq)[:10]
        for i, j in idx:
            print("   ", C.loc[mask].iloc[i]["Geolocation"], value_cols[j], "| xlsx:", a.iloc[i, j], "| csv:", b.iloc[i, j])
# numeric comparison as a second check (tolerance 0.005 PHP)
a = pd.to_numeric(X.loc[prov.values, value_cols].stack(), errors="coerce")
b = pd.to_numeric(C.loc[prov, value_cols].stack(), errors="coerce")
both = a.notna().values & b.notna().values
print("numeric province cells in both:", int(both.sum()), "max abs difference:", float(np.abs(a.values[both] - b.values[both]).max()))
print("XLSX text codes in province rows:", pd.Series([v for v in X.loc[prov.values, value_cols].values.ravel() if isinstance(v, str)]).value_counts().to_dict())
