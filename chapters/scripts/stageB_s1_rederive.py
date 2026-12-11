"""Stage B, S1: independent re-derivation of Stage A numbers with plain Python (csv, statistics, math).
No pandas or NumPy, and no code shared with the Stage A scripts.

Usage: python -I stageB_s1_rederive.py <csv>
For the Quirino score (an evaluation-block value) only a True/False match is printed, so the
value itself does not appear in this output.
"""
import csv, sys, math, statistics, re

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]
rows = list(csv.reader(open(sys.argv[1], encoding="ascii", newline=""), delimiter=";"))
header = rows[2]
mcols = [i for i, h in enumerate(header) if re.fullmatch(r"\d{4} [A-Za-z]+", h) and not h.endswith("Annual")]
dates = [(int(header[i][:4]), MONTHS.index(header[i][5:]) + 1) for i in mcols]
keep = [k for k, d in enumerate(dates) if d <= (2026, 11)]            # Jan 2018 .. Nov 2026
dates = [dates[k] for k in keep]; mcols = [mcols[k] for k in keep]

panel = {}
for r in rows[3:]:
    if len(r) < 3 or r[1] != "RICE, REGULAR-MILLED, 1 KG": continue
    g = r[0]; nd = len(g) - len(g.lstrip(".")); name = g.lstrip(".")
    if nd != 4 or name.startswith("City of ") or name == "Zamboanga City": continue
    vals = [None if r[i] in (".", "..") else float(r[i]) for i in mcols]
    if any(v is not None for v in vals): panel[name] = vals
T = len(dates)
idx = {d: t for t, d in enumerate(dates)}

def mom(p, t):
    a, b = panel[p][t - 1] if t > 0 else None, panel[p][t]
    return None if a is None or b is None else (b / a - 1) * 100
M = {p: [mom(p, t) for t in range(T)] for p in panel}
n_mom = sum(1 for p in M for v in M[p] if v is not None)

# whole runs (L >= 5) and trailing run length >= 5
runs = []
for p, v in panel.items():
    start = 0
    for t in range(1, T + 1):
        if t == T or v[t] != v[t - 1]:
            if t - start >= 5: runs.append((p, start, t - 1, t - start))
            start = t
trail5 = 0
for p, v in panel.items():
    c = 0
    for t in range(T):
        c = c + 1 if t > 0 and v[t] == v[t - 1] else 1
        if c >= 5: trail5 += 1

# deviation from month median, modified z-score with training-window median and MAD
med_month = [statistics.median([M[p][t] for p in M if M[p][t] is not None]) if t > 0 else None for t in range(T)]
DEV = {p: [None if M[p][t] is None else M[p][t] - med_month[t] for t in range(T)] for p in M}

def flags(series_of, end):
    te = idx[end]; out = {}
    for p in series_of:
        tr = [x for x in series_of[p][:te + 1] if x is not None]
        med = statistics.median(tr); mad = statistics.median([abs(x - med) for x in tr])
        out[p] = (med, mad)
    return out
def score(series_of, par, p, t):
    med, mad = par[p]; x = series_of[p][t]
    return None if x is None or mad == 0 else 0.6745 * (x - med) / mad

res = {}
for blk, end in (("B1", (2023, 10)), ("B2", (2025, 10))):
    te = idx[end]
    par_dev = flags(DEV, end); par_raw = flags(M, end)
    res[blk + " dev flags"] = sum(1 for p in M for t in range(te + 1)
                                  if (s := score(DEV, par_dev, p, t)) is not None and abs(s) > 3.5)
    res[blk + " raw flags"] = sum(1 for p in M for t in range(te + 1)
                                  if (s := score(M, par_raw, p, t)) is not None and abs(s) > 3.5)
    # reversal: flags whose next month is inside the window
    diag = rev = 0
    for p in M:
        for t in range(te):                                   # t + 1 <= te
            s = score(DEV, par_dev, p, t)
            if s is None or abs(s) <= 3.5 or M[p][t + 1] is None: continue
            diag += 1
            a, b = -M[p][t + 1], M[p][t]
            r = (a / b) if b != 0 else (math.copysign(math.inf, a) if a != 0 else math.nan)
            if r >= 0.5: rev += 1
    res[blk + " reversal"] = (rev, diag)
    if blk == "B2":
        q = score(DEV, par_dev, "Quirino", idx[(2026, 4)])
        res["Quirino score matches Stage A (17.30)"] = (round(q, 2) == 17.30)

# eta squared (month), B1 training window
te = idx[(2023, 10)]
vals = [(t, M[p][t]) for p in M for t in range(1, te + 1) if M[p][t] is not None]
grand = sum(v for _, v in vals) / len(vals)
by = {}
for t, v in vals: by.setdefault(t, []).append(v)
ss_b = sum(len(g) * (sum(g) / len(g) - grand) ** 2 for g in by.values())
ss_t = sum((v - grand) ** 2 for _, v in vals)

stageA = {"MoM changes": 8374, "Whole runs L>=5 (runs)": 31, "Whole runs L>=5 (province-months)": 218,
          "Trailing L>=5 (province-months)": 94, "B1 reversal (r>=0.5 of diagnosable)": (38, 270),
          "B2 reversal (r>=0.5 of diagnosable)": (66, 401), "B1 dev flags": 305, "B2 dev flags": 406,
          "B1 raw flags": 384, "Eta^2 month, B1 window": 0.391, "Quirino score matches Stage A (17.30)": True}
mine = {"MoM changes": n_mom, "Whole runs L>=5 (runs)": len(runs),
        "Whole runs L>=5 (province-months)": sum(r[3] for r in runs), "Trailing L>=5 (province-months)": trail5,
        "B1 reversal (r>=0.5 of diagnosable)": res["B1 reversal"], "B2 reversal (r>=0.5 of diagnosable)": res["B2 reversal"],
        "B1 dev flags": res["B1 dev flags"], "B2 dev flags": res["B2 dev flags"], "B1 raw flags": res["B1 raw flags"],
        "Eta^2 month, B1 window": round(ss_b / ss_t, 3),
        "Quirino score matches Stage A (17.30)": res["Quirino score matches Stage A (17.30)"]}
print("| Number | Stage A | Re-derived (plain Python) | Result |\n|---|---|---|---|")
bad = 0
for k in stageA:
    ok = stageA[k] == mine[k]; bad += (not ok)
    print(f"| {k} | {stageA[k]} | {mine[k]} | {'Match' if ok else 'MISMATCH'} |")
print(f"\nMismatches: {bad}")
