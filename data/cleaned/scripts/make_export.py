import sys, re, shutil
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "chapters", "scripts"))  # repo-relative path to rice_pipeline.py
import numpy as np, pandas as pd
import rice_pipeline as rp

RAW = sys.argv[1]; OUT = sys.argv[2]
P = rp.load_panel(RAW)                       # study's own reader: RM, 79 provinces, Jan 2018-Nov 2026
assert P.shape == (107, 79), P.shape

# original cell codes for the same cells
raw = pd.read_csv(RAW, sep=";", skiprows=2, dtype=str, encoding="ascii", keep_default_na=False)
rm = raw[raw["Commodity"] == "RICE, REGULAR-MILLED, 1 KG"].copy()
rm["name"] = rm["Geolocation"].str.lstrip(".")
codes = rm.set_index("name")
mc = [c for c in raw.columns if re.match(r"^\d{4} [A-Z][a-z]+$", c) and not c.endswith("Annual")]
C = codes.loc[P.columns, mc].T; C.index = pd.to_datetime(C.index, format="%Y %B"); C = C.loc[P.index]
code = C.apply(lambda s: s.map(lambda v: v if v in (".", "..", "") else "numeric"))

mom = rp.mom_of(P)
trail = rp.trailing_run(P)
run_end = (P.ne(P.shift(1)) & P.shift(1).notna() & (trail.shift(1) >= 5)).astype(int)
trail5 = (trail >= 5).astype(int)
# whole-run flag (ex-post, description only): every month of a run with total length >= 5
whole = pd.DataFrame(0, index=P.index, columns=P.columns)
for p in P.columns:
    s = P[p].values; i = 0
    while i < len(s):
        j = i
        while j + 1 < len(s) and s[j + 1] == s[i]: j += 1
        if j - i + 1 >= 5: whole.iloc[i:j + 1, whole.columns.get_loc(p)] = 1
        i = j + 1

dev = mom.sub(mom.median(axis=1), axis=0)
ext = {}
for b in ("B1", "B2"):
    med, mad = rp.flag_params(mom, b)
    z = 0.6745 * (dev - med) / mad.replace(0, np.nan)
    ext[b] = (z, rp.extreme_flag(mom, med, mad))

def long(df, name):
    s = df.stack(future_stack=True); s.index.names = ["month", "province"]; return s.rename(name)

L = pd.concat([long(P, "price_php_per_kg"), long(code, "source_code"), long(mom, "mom_pct"),
               long(dev, "mom_dev_from_month_median_pp"), long(trail.astype(int), "trailing_run_length"),
               long(trail5, "flag_trailing_run_ge5"), long(run_end, "flag_run_ending_change"),
               long(whole, "flag_whole_run_ge5_expost"),
               long(ext["B1"][0], "modz_B1_params"), long(ext["B1"][1], "flag_extreme_B1_params"),
               long(ext["B2"][0], "modz_B2_params"), long(ext["B2"][1], "flag_extreme_B2_params")], axis=1).reset_index()
L = L[["province", "month"] + [c for c in L.columns if c not in ("province", "month")]]
L.insert(2, "year", L["month"].dt.year); L.insert(3, "month_num", L["month"].dt.month)
L["month"] = L["month"].dt.strftime("%Y-%m")
L = L.sort_values(["province", "month"]).reset_index(drop=True)
# first month has no MoM -> flags undefined
for b in ("B1", "B2"):
    L.loc[L["mom_pct"].isna(), f"flag_extreme_{b}_params"] = np.nan
for c in ["mom_pct", "mom_dev_from_month_median_pp", "modz_B1_params", "modz_B2_params"]:
    L[c] = L[c].round(4)

# ---- verification against Chapter 3.2 ----
chk = []
def ck(label, got, want): chk.append((label, got, want, "OK" if got == want else "MISMATCH"))
ck("rows (79 x 107)", len(L), 8453)
ck("provinces", L.province.nunique(), 79)
ck("months", L.month.nunique(), 107)
ck("first month", L.month.min(), "2018-01"); ck("last month", L.month.max(), "2026-11")
ck("duplicate province-months", int(L.duplicated(["province", "month"]).sum()), 0)
ck("missing prices", int(L.price_php_per_kg.isna().sum()), 0)
ck("Batanes/Sulu present", int(L.province.isin(["Batanes", "Sulu"]).sum()), 0)
ck("MoM changes (79 x 106)", int(L.mom_pct.notna().sum()), 8374)
ck("trailing run >= 5 (3.2.8)", int(L.flag_trailing_run_ge5.sum()), 94)
ck("run-ending changes (3.2.8)", int(L.flag_run_ending_change.sum()), 31)
ck("whole-run months (3.2.8)", int(L.flag_whole_run_ge5_expost.sum()), 218)
ck("longest trailing run (Quezon 20)", int(L.trailing_run_length.max()), 20)
w1 = L.month <= "2023-10"; w2 = L.month <= "2025-10"
ck("extreme flags B1 window (305)", int(L.loc[w1, "flag_extreme_B1_params"].sum()), 305)
ck("changes B1 window (5,451)", int(L.loc[w1, "mom_pct"].notna().sum()), 5451)
ck("extreme flags B2 window (406)", int(L.loc[w2, "flag_extreme_B2_params"].sum()), 406)
ck("changes B2 window (7,347)", int(L.loc[w2, "mom_pct"].notna().sum()), 7347)
q = L[(L.province == "Quirino") & (L.month == "2026-04")].iloc[0]
ck("Quirino Apr 2026 MoM (35.35)", round(q.mom_pct, 2), 35.35)
ck("Quirino Apr 2026 modz B2 (17.30)", round(q.modz_B2_params, 2), 17.30)
ck("price range min", round(L.price_php_per_kg.min(), 2), round(P.min().min(), 2))
V = pd.DataFrame(chk, columns=["check", "value_in_export", "paper_value", "result"])
print(V.to_string(index=False))
L.to_pickle(OUT + "/_long.pkl"); V.to_pickle(OUT + "/_checks.pkl")
