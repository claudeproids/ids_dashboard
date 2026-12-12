# Cleaned dataset: PSA retail price of regular-milled rice (1 kg), 79 provinces, Jan 2018 to Nov 2026

Source: Philippine Statistics Authority, OpenSTAT table 2M4ARN01, latest update 1 December 2026, accessed 9 December 2026. Cleaning by the researchers.
Produced by the study's own code (chapters/scripts/rice_pipeline.py: load_panel, mom_of, trailing_run, flag_params, extreme_flag), following Chapter 3.2 of the paper.

Cleaning steps applied (paper section in brackets):
1. Raw CSV read by script, all cells as text first; raw file never changed (3.2.2).
2. '.' and '..' codes treated as missing; original code kept in source_code; nothing imputed (3.2.3).
3. The 9 Annual columns dropped (3.2.4).
4. Regular-milled rows only; national, 18 regional and 19 city rows removed; Batanes and Sulu excluded: 357 -> 119 -> 81 -> 79 rows (3.2.5).
5. Maguindanao kept as one series under its published name (3.2.6).
6. No gaps or late starts in this file; no gap filled (3.2.7).
7. Runs of identical prices flagged, not corrected (3.2.8).
8. Extreme single-month changes flagged with the modified z-score on deviations from the month median, cut-off 3.5; nothing corrected (3.2.9).
9. Reshaped to long format, one row per province-month, sorted by province then month; uniqueness checked (3.2.11).
10. MoM % change between consecutive months only (3.2.12).

Shape: 8,453 rows (79 provinces x 107 months), 16 columns. See the Data dictionary and Verification sheets.
Note: flag_whole_run_ge5_expost uses later months and must not be used as a model feature.
Note: the extreme flags are given under both blocks' fixed parameters (B1 and B2), as in the paper; the paper's training-window counts are 305 (to Oct 2023, B1) and 406 (to Oct 2025, B2).

## Data dictionary

| column | type | description |
|---|---|---|
| province | text | Province name exactly as published by PSA (leading dots removed). 79 provinces; Batanes and Sulu excluded (no price in any month); national, regional and city rows removed (3.2.5). |
| month | text YYYY-MM | Reference month. Jan 2018 to Nov 2026 (107 months). Dec 2026 is '.' (not yet available) everywhere and is outside the study period. |
| year | integer | Calendar year of the month. |
| month_num | integer 1-12 | Calendar month number. |
| price_php_per_kg | number (PHP/kg) | Average retail price of regular-milled rice, 1 kg, as published. Never edited or imputed. No missing values in the 79-province panel. |
| source_code | text | Original cell code in the raw CSV: 'numeric' = a published price; '.' = not yet available; '..' = not available (3.2.3). All panel cells are 'numeric'. |
| mom_pct | number (%) | Month-on-month change = (price_m / price_m-1 - 1) x 100, only between consecutive observed months (3.2.12). Blank for Jan 2018. This is the target quantity. |
| mom_dev_from_month_median_pp | number (pp) | mom_pct minus that month's median mom_pct across the 79 provinces. Basis of the extreme-change screen (3.2.9). |
| trailing_run_length | integer | Consecutive months ending at this month with the same price as this month; 1 if the price changed (3.2.8). Forecast-time measure, usable as a feature. |
| flag_trailing_run_ge5 | 0/1 | 1 if trailing_run_length >= 5 (3.2.8). Flag only; the price is not changed. |
| flag_run_ending_change | 0/1 | 1 if this month's change ends a trailing run of 5 or more months (3.2.8). |
| flag_whole_run_ge5_expost | 0/1 | 1 if the month lies in a run of identical prices lasting 5+ months in total. LOOKS AHEAD: description and ex-post check only, never a feature (3.2.8). |
| modz_B1_params | number | Modified z-score 0.6745 x (deviation - province median) / province MAD, with median and MAD from the B1 training window Jan 2018-Oct 2023 (3.2.9). |
| flag_extreme_B1_params | 0/1 | 1 if |modz_B1_params| > 3.5. Flag only; nothing corrected or deleted. Blank for Jan 2018. |
| modz_B2_params | number | Same score with parameters from the B2 training window Jan 2018-Oct 2025. |
| flag_extreme_B2_params | 0/1 | 1 if |modz_B2_params| > 3.5. Blank for Jan 2018. |

## Verification against the paper

| check                            | value_in_export   | paper_value   | result   |
|:---------------------------------|:------------------|:--------------|:---------|
| rows (79 x 107)                  | 8453              | 8453          | OK       |
| provinces                        | 79                | 79            | OK       |
| months                           | 107               | 107           | OK       |
| first month                      | 2018-01           | 2018-01       | OK       |
| last month                       | 2026-11           | 2026-11       | OK       |
| duplicate province-months        | 0                 | 0             | OK       |
| missing prices                   | 0                 | 0             | OK       |
| Batanes/Sulu present             | 0                 | 0             | OK       |
| MoM changes (79 x 106)           | 8374              | 8374          | OK       |
| trailing run >= 5 (3.2.8)        | 94                | 94            | OK       |
| run-ending changes (3.2.8)       | 31                | 31            | OK       |
| whole-run months (3.2.8)         | 218               | 218           | OK       |
| longest trailing run (Quezon 20) | 20                | 20            | OK       |
| extreme flags B1 window (305)    | 305               | 305           | OK       |
| changes B1 window (5,451)        | 5451              | 5451          | OK       |
| extreme flags B2 window (406)    | 406               | 406           | OK       |
| changes B2 window (7,347)        | 7347              | 7347          | OK       |
| Quirino Apr 2026 MoM (35.35)     | 35.35             | 35.35         | OK       |
| Quirino Apr 2026 modz B2 (17.30) | 17.3              | 17.3          | OK       |
| price range min                  | 29.73             | 29.73         | OK       |

## Rebuild from the raw file

From the repository root, with Python 3.11+, `pandas`, `numpy`, `scikit-learn`, `openpyxl` and `tabulate`:

```bash
mkdir -p /tmp/clean_out
python -I data/cleaned/scripts/make_export.py data/raw/544b2954-2M4ARN01.csv /tmp/clean_out   # cleans, runs the checks above
python -I data/cleaned/scripts/write_out.py /tmp/clean_out /tmp/clean_out                     # writes the CSV, XLSX and README
```

`make_export.py` imports the frozen `chapters/scripts/rice_pipeline.py`; in this repository its import path points there relative to the script.
