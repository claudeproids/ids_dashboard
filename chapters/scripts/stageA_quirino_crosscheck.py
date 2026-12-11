"""Stage A, S14: ex-post description of Quirino, Feb-Jun 2026, across the three rice types in the
same table and the Cagayan Valley regional row. DESCRIPTION ONLY: sets no rule, feature or parameter.
Usage: python -I stageA_quirino_crosscheck.py <csv>
"""
import sys, pandas as pd
C = pd.read_csv(sys.argv[1], sep=";", skiprows=2, dtype=str, encoding="ascii", keep_default_na=False)
C["name"] = C["Geolocation"].str.lstrip(".")
cols = ["2026 February", "2026 March", "2026 April", "2026 May", "2026 June"]
for area in ["Quirino", "II - Cagayan Valley", "Nueva Vizcaya", "Isabela", "Cagayan"]:
    for _, r in C[C["name"] == area].iterrows():
        v = pd.to_numeric(r[cols], errors="coerce")
        print(f"{area:22s} {r['Commodity']:28s}", " ".join(f"{x:6.2f}" for x in v),
              "| Mar->Apr %+.2f%%" % ((v.iloc[2] / v.iloc[1] - 1) * 100))
