"""Stage A, S2: check every key number quoted in files 08 and 09 against the saved script outputs.

Usage: python -I stageA_verify_numbers.py <outputs dir> <chapters dir>
For each claim: the value as written in the text, the value extracted from the output by a regular
expression, and whether the text string is present in file 08 and in file 09.
"""
import sys, re, os

out_dir, ch_dir = sys.argv[1], sys.argv[2]
O = open(os.path.join(out_dir, "ch3_out.txt")).read() + "\n" + open(os.path.join(out_dir, "ch3_params.txt")).read()
X = open(os.path.join(out_dir, "stageA_xlsx_vs_csv.txt")).read()
D8 = open(os.path.join(ch_dir, "08_chapter3_data_understanding_cleaning.md")).read()
D9 = open(os.path.join(ch_dir, "09_review_p1p4_cleaning_log.md")).read()

def g(pat, text=O, grp=1):
    m = re.search(pat, text)
    return m.group(grp) if m else "NOT FOUND"

# (label, value as written in the text, text string to look for, value from output)
C = [
 ("Data rows x columns", "357 x 119", "357 rows × 119 columns", g(r"rows x cols: \((\d+), (\d+)\)", grp=0).replace("rows x cols: (", "").replace(", ", " x ").rstrip(")")),
 ("Month / annual columns", "108 / 9", "108 monthly columns", g(r"month columns: (\d+)") + " / " + g(r"annual columns: (\d+)")),
 ("RM provinces / cities / regions / national", "81/19/18/1", "| Province | 81 |", "/".join(g(rf"{k}\s+(\d+)") for k in ("province", "city", "region", "national"))),
 ("Whole-file '.' cells (months+annual)", "714", "714", str(int(g(r"month cols: \{'numeric': \d+, \"'\.'\": (\d+)")) + int(g(r"annual cols: \{'numeric': \d+, \"'\.'\": (\d+)")))),
 ("Whole-file '..' cells", "1,035", "1,035", f"{int(g(r'month cols: .*?\"\'\.\.\'\": (\d+)')) + int(g(r'annual cols: .*?\"\'\.\.\'\": (\d+)')):,}"),
 ("Province '.' / '..' cells", "81 / 214", "81 \".\" cells", g(r"RM provinces, month cols: \{'numeric': 8453, \"'\.'\": (\d+)") + " / " + g(r"RM provinces, month cols: .*?\"'\.\.'\": (\d+)")),
 ("Provinces with no value", "Batanes, Sulu", "Batanes and Sulu", g(r"no value at all: \[(.*?)\]").replace("'", "")),
 ("Panel provinces x months", "79 x 107", "79-province", g(r"panel provinces: (\d+)") + " x " + g(r"months: (\d+) observed")),
 ("Observed province-months", "8,453", "8,453", f"{int(g(r'observed province-months: (\d+)')):,}"),
 ("MoM changes", "8,374", "8,374", f"{int(g(r'computable MoM \(both months observed\): (\d+)')):,}"),
 ("Exact-zero share", "11.1%", "11.1%", g(r"exact-zero share \(DESCRIPTION, whole file\): ([\d.]+)")),
 ("Runs of 2+ months (whole file)", "609", "609 runs", g(r"whole file \(DESCRIPTION\) \| runs>=2: (\d+)")),
 ("Provinces with a run of 6+", "13", "Thirteen provinces", g(r"runs of 6\+ months \(Chapter 1 descriptive count\): (\d+)")),
 ("Price range", "29.73 to 61.97", "₱29.73 to ₱61.97", g(r"RM price range: ([\d.]+ to [\d.]+)")),
 ("Annual = mean of months (province-years; max diff)", "632; 0.01", "632", g(r"n = (\d+) max abs diff = ([\d.]+)", grp=0)),
 ("Eta^2 month whole / B1 / B2", "0.399 / 0.391 / 0.376", "0.399", g(r"whole file \(DESCRIPTION ONLY\): ([\d.]+)") + " / " + g(r"B1 training window to 2023-10: ([\d.]+)") + " / " + g(r"B2 training window to 2025-10: ([\d.]+)")),
 ("Run P95 B1 / B2", "5.00 / 4.75", "5.00 months", g(r"B1 training window: runs>=2 = \d+, P95 = ([\d.]+)") + " / " + g(r"B2 training window: runs>=2 = \d+, P95 = ([\d.]+)")),
 ("Whole runs L>=5: runs/provinces/months/zeros", "31/19/218/187", "218 province-months", "/".join(g(p) for p in (r"L=5: runs (\d+)", r"L=5: runs \d+, provinces (\d+)", r"L=5: .*?province-months in runs (\d+)", r"L=5: .*?zero MoM inside runs (\d+)"))),
 ("Whole runs L>=4 / L>=6 province-months", "346 / 163", "346", g(r"L=4: .*?province-months in runs (\d+)") + " / " + g(r"L=6: .*?province-months in runs (\d+)")),
 ("Whole runs in windows (L>=5)", "30 runs, 213", "213 province-months", g(r"L=5: runs[^\n]*\n\s+within B1 training window: runs (\d+), province-months (\d+)", grp=0).split("\n")[-1].strip()),
 ("Trailing L=5 whole / B1 / B2 (months; run-ending)", "94/93/93; 31/30/30", "94 province-months", g(r"L=5: province-months with trailing run >= L: whole panel (\d+) \| B1 window (\d+) \| B2 window (\d+) ; run-ending changes: whole panel (\d+) \| B1 window (\d+) \| B2 window (\d+)", grp=0)),
 ("Trailing L=4 / L=6 (months; run-ending)", "157, 63 / 63, 20", "157", g(r"L=4: province-months with trailing run >= L: whole panel (\d+)") + ", " + g(r"L=4: .*?run-ending changes: whole panel (\d+)") + " / " + g(r"L=6: province-months with trailing run >= L: whole panel (\d+)") + ", " + g(r"L=6: .*?run-ending changes: whole panel (\d+)")),
 ("Trailing = whole-run length at run end", "True", "result: True", g(r"equals whole-run length at each run's last month: (\w+)")),
 ("Largest |run-ending change| (L>=5)", "3.68", "3.68%", "3.68" if "3.68)" in O and not re.search(r"', (-?(3\.(69|[7-9]\d)|[4-9]\.\d+|\d{2,}\.\d+))\)", g(r"run-ending changes, L=5 \(%\): (\[.*\])")) else "CHECK"),
 ("Flags B1 dev version 3.0/3.5/5.0", "410/305/147", "305 of 5,451", "/".join(g(rf"B1 B deviation.*?thr {t}: train (\d+)") for t in ("3.0", "3.5", "5.0"))),
 ("Flags B2 dev version 3.0/3.5/5.0", "533/406/178", "406 of 7,347", "/".join(g(rf"B2 B deviation.*?thr {t}: train (\d+)") for t in ("3.0", "3.5", "5.0"))),
 ("Flags raw version B1 / B2 at 3.5", "384 / 516", "384", g(r"B1 A raw MoM.*?thr 3.5: train (\d+)") + " / " + g(r"B2 A raw MoM.*?thr 3.5: train (\d+)")),
 ("Training MoM cells B1 / B2", "5,451 / 7,347", "5,451", g(r"B1 B deviation.*?training MoM cells (\d+)") + " / " + g(r"B2 B deviation.*?training MoM cells (\d+)")),
 ("B1 flags Aug/Sep/Oct 2023", "18/39/35", "18, 39 and 35", g(r"2023-08-01 00:00:00'\): (\d+)") + "/" + g(r"2023-09-01 00:00:00'\): (\d+)") + "/" + g(r"2023-10-01 00:00:00'\): (\d+)")),
 ("Reversal B1: diagnosable; r>=.25/.5/.75", "270; 62/38/23", "of the 270 flags", g(r"B1: flags diagnosable inside window \(through 2023-09\): (\d+); reversing at r>=0.25/0.5/0.75: \{0.25: (\d+), 0.5: (\d+), 0.75: (\d+)\}", grp=0)),
 ("Reversal B2: diagnosable; r>=.25/.5/.75", "401; 103/66/43", "66 of 401", g(r"B2: flags diagnosable inside window \(through 2025-09\): (\d+); reversing at r>=0.25/0.5/0.75: \{0.25: (\d+), 0.5: (\d+), 0.75: (\d+)\}", grp=0)),
 ("Quirino Apr 2026 MoM; month median; deviation", "35.35; 8.61; 26.74", "26.74", g(r"Quirino Apr 2026: MoM ([\d.]+)%") + "; " + g(r"Quirino month median MoM Apr 2026: ([\d.]+); deviation ([\d.]+)", grp=0)),
 ("Quirino score B2 params (dev version)", "17.30", "17.30", re.findall(r"Quirino Apr 2026 score: ([\d.]+)", O)[3] if len(re.findall(r"Quirino Apr 2026 score: ([\d.]+)", O)) == 4 else "CHECK"),
 ("Quirino May 2026 MoM; r", "-7.23; 0.20", "−7.23%", g(r"Quirino May 2026 MoM \(ex-post description\): (-?[\d.]+); r = ([\d.]+)", grp=0)),
 ("Maguindanao ratio; rank; range; median", "1.01; 38; 0.33-3.31; 0.95", "1.01", g(r"MAD ratio post/pre: ([\d.]+), rank (\d+) of 79", grp=0) + " | " + g(r"ratio range across provinces: (.*)")),
 ("Maguindanao median shift; rank", "0.21; 51", "0.21 percentage points", g(r"median shift post-pre: ([\d.]+) pp, rank (\d+)", grp=0)),
 ("Values with exactly 2 decimals", "8,453", "8,453 province values", g(r"decimals per value: \{2: (\d+)\}")),
 ("XLSX vs CSV province cells identical", "(new, Stage A)", "", g(r"regular-milled province rows: cells compared (\d+), identical (\d+), different (\d+)", X, 0)),
]
print("| # | Number | As written | Script output | Match | In 08 | In 09 |")
print("|---|---|---|---|---|---|---|")
for i, (lab, w, s, v) in enumerate(C, 1):
    nums_w = re.findall(r"\d[\d,]*\.?\d*", w.replace(",", ""))
    nums_v = re.findall(r"\d[\d,]*\.?\d*", v.replace(",", ""))
    def f(x): return [float(n.rstrip(".")) for n in x]
    if w.startswith("(new"): match = "n/a"
    elif w == "11.1%": match = "Match" if abs(float(v) * 100 - 11.1) < 0.05 else "MISMATCH"
    elif w == "True" or w.startswith("Batanes"): match = "Match" if (w == v or w.replace(" and", ",") == v or w == v.replace(", ", ", ")) else "MISMATCH"
    else:
        a, b = f(nums_w), f(nums_v)
        match = "Match" if a and all(any(abs(x - y) < 0.006 for y in b) for x in a) else "MISMATCH"
    print(f"| {i} | {lab} | {w} | {v} | {match} | {'yes' if s and s in D8 else ('-' if not s else 'no')} | {'yes' if s and s in D9 else ('-' if not s else 'no')} |")
