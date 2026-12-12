import sys, pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
src, dst = sys.argv[1], sys.argv[2]
L = pd.read_pickle(src + "/_long.pkl"); V = pd.read_pickle(src + "/_checks.pkl")
for b in ("B1","B2"): L[f"flag_extreme_{b}_params"] = L[f"flag_extreme_{b}_params"].astype("Int64")
base = "rice_regular_milled_79prov_2018-01_2026-11_cleaned"
L.to_csv(f"{dst}/{base}.csv", index=False, encoding="utf-8")
DD = [
 ("province", "text", "Province name exactly as published by PSA (leading dots removed). 79 provinces; Batanes and Sulu excluded (no price in any month); national, regional and city rows removed (3.2.5)."),
 ("month", "text YYYY-MM", "Reference month. Jan 2018 to Nov 2026 (107 months). Dec 2026 is '.' (not yet available) everywhere and is outside the study period."),
 ("year", "integer", "Calendar year of the month."),
 ("month_num", "integer 1-12", "Calendar month number."),
 ("price_php_per_kg", "number (PHP/kg)", "Average retail price of regular-milled rice, 1 kg, as published. Never edited or imputed. No missing values in the 79-province panel."),
 ("source_code", "text", "Original cell code in the raw CSV: 'numeric' = a published price; '.' = not yet available; '..' = not available (3.2.3). All panel cells are 'numeric'."),
 ("mom_pct", "number (%)", "Month-on-month change = (price_m / price_m-1 - 1) x 100, only between consecutive observed months (3.2.12). Blank for Jan 2018. This is the target quantity."),
 ("mom_dev_from_month_median_pp", "number (pp)", "mom_pct minus that month's median mom_pct across the 79 provinces. Basis of the extreme-change screen (3.2.9)."),
 ("trailing_run_length", "integer", "Consecutive months ending at this month with the same price as this month; 1 if the price changed (3.2.8). Forecast-time measure, usable as a feature."),
 ("flag_trailing_run_ge5", "0/1", "1 if trailing_run_length >= 5 (3.2.8). Flag only; the price is not changed."),
 ("flag_run_ending_change", "0/1", "1 if this month's change ends a trailing run of 5 or more months (3.2.8)."),
 ("flag_whole_run_ge5_expost", "0/1", "1 if the month lies in a run of identical prices lasting 5+ months in total. LOOKS AHEAD: description and ex-post check only, never a feature (3.2.8)."),
 ("modz_B1_params", "number", "Modified z-score 0.6745 x (deviation - province median) / province MAD, with median and MAD from the B1 training window Jan 2018-Oct 2023 (3.2.9)."),
 ("flag_extreme_B1_params", "0/1", "1 if |modz_B1_params| > 3.5. Flag only; nothing corrected or deleted. Blank for Jan 2018."),
 ("modz_B2_params", "number", "Same score with parameters from the B2 training window Jan 2018-Oct 2025."),
 ("flag_extreme_B2_params", "0/1", "1 if |modz_B2_params| > 3.5. Blank for Jan 2018."),
]
README = [
 "Cleaned dataset: PSA retail price of regular-milled rice (1 kg), 79 provinces, Jan 2018 to Nov 2026",
 "",
 "Source: Philippine Statistics Authority, OpenSTAT table 2M4ARN01, latest update 1 December 2026, accessed 9 December 2026. Cleaning by the researchers.",
 "Produced by the study's own code (chapters/scripts/rice_pipeline.py: load_panel, mom_of, trailing_run, flag_params, extreme_flag), following Chapter 3.2 of the paper.",
 "",
 "Cleaning steps applied (paper section in brackets):",
 "1. Raw CSV read by script, all cells as text first; raw file never changed (3.2.2).",
 "2. '.' and '..' codes treated as missing; original code kept in source_code; nothing imputed (3.2.3).",
 "3. The 9 Annual columns dropped (3.2.4).",
 "4. Regular-milled rows only; national, 18 regional and 19 city rows removed; Batanes and Sulu excluded: 357 -> 119 -> 81 -> 79 rows (3.2.5).",
 "5. Maguindanao kept as one series under its published name (3.2.6).",
 "6. No gaps or late starts in this file; no gap filled (3.2.7).",
 "7. Runs of identical prices flagged, not corrected (3.2.8).",
 "8. Extreme single-month changes flagged with the modified z-score on deviations from the month median, cut-off 3.5; nothing corrected (3.2.9).",
 "9. Reshaped to long format, one row per province-month, sorted by province then month; uniqueness checked (3.2.11).",
 "10. MoM % change between consecutive months only (3.2.12).",
 "",
 "Shape: 8,453 rows (79 provinces x 107 months), 16 columns. See the Data dictionary and Verification sheets.",
 "Note: flag_whole_run_ge5_expost uses later months and must not be used as a model feature.",
 "Note: the extreme flags are given under both blocks' fixed parameters (B1 and B2), as in the paper; the paper's training-window counts are 305 (to Oct 2023, B1) and 406 (to Oct 2025, B2).",
]
wb = Workbook(); hdr = Font(bold=True, color="FFFFFF"); fill = PatternFill("solid", fgColor="1F4E78")
ws = wb.active; ws.title = "README"
for i, t in enumerate(README, 1):
    c = ws.cell(i, 1, t); c.alignment = Alignment(wrap_text=True, vertical="top")
ws["A1"].font = Font(bold=True, size=13); ws.column_dimensions["A"].width = 130
def table(ws, cols, rows, widths):
    ws.append(cols)
    for c in ws[1]: c.font = hdr; c.fill = fill
    for r in rows: ws.append([None if pd.isna(v) else (int(v) if hasattr(v, "dtype") and "int" in str(v.dtype) else v) for v in r])
    for i, w in enumerate(widths, 1): ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"
ws = wb.create_sheet("Data")
table(ws, list(L.columns), L.itertuples(index=False), [22, 9, 6, 10, 16, 12, 10, 14, 12, 12, 12, 14, 12, 12, 12, 12])
ws.auto_filter.ref = ws.dimensions
for row in ws.iter_rows(min_row=2, min_col=5, max_col=5):
    row[0].number_format = "0.00"
ws = wb.create_sheet("Data dictionary")
table(ws, ["column", "type", "description"], DD, [30, 16, 120])
for row in ws.iter_rows(min_row=2, min_col=3, max_col=3): row[0].alignment = Alignment(wrap_text=True)
ws = wb.create_sheet("Verification")
table(ws, list(V.columns), V.itertuples(index=False), [36, 18, 18, 10])
wb.save(f"{dst}/{base}.xlsx")
with open(f"{dst}/README.md", "w") as f:
    f.write("# " + README[0] + "\n\n" + "\n".join(README[2:]) + "\n\n## Data dictionary\n\n| column | type | description |\n|---|---|---|\n")
    for c, t, d in DD: f.write(f"| {c} | {t} | {d} |\n")
    f.write("\n## Verification against the paper\n\n" + V.to_markdown(index=False) + "\n")
