# Dashboard Value Manifest (Stage M, 11 December 2026)

Every value the dashboard may display, the saved file it must be read from, and how it must be labelled. The dashboard reads these files and does nothing beyond counting and averaging saved rows (guardrail 1 in `21_stageL_review_report.md`). It fits no model, produces no new monthly list and does not run B3.

All paths are relative to `chapters/` unless stated. `outputs/` means `scripts/outputs/`.

## 0. Labels that must not change

| Item | Value to display | Source |
|---|---|---|
| Title | Ranking Philippine Provinces by Risk of the Largest Next-Month Rice Price Rises With Logistic Regression: Decision Support for NFA Buffer-Stock Release Review | `paper_parts/front.md` (L1) |
| Role line (every view) | Nonbinding decision support for the DA's review of release areas; not an allocation rule and not a deployed system. | `21_stageL_review_report.md` guardrail 2 |
| Data attribution (every data view) | Source: Philippine Statistics Authority, OpenSTAT, table 2M4ARN01, latest update 1 December 2026, accessed 9 December 2026; calculations by the researchers. | `results_display/results_display.html` (existing line) |
| Licence basis | CC BY 4.0 per OpenSTAT Terms of Use; table metadata checked 11 Dec 2026 | `14_full_paper.md` 3.1.1 "Licence and attribution" (line 738) |
| Raw data file | `uploads/hearth/544b2954-0413-4741-9293-907397fcdf2d` (`544b2954-2M4ARN01.csv`), SHA-256 `7d1638cf…0373bd9`, re-checked 11 Dec 2026, matches `12_prereg_frozen.md` | `12_prereg_frozen.md` line 126 |
| Score name | "ranking score" (never "probability", "chance" or "risk %") | guardrail 4 |
| *k* = 8 | "a research setting, not NFA capacity" | guardrail 6; Appendix C |

**Baseline names.** The code names in the output files map to the paper's names as follows. The dashboard must use the paper's names.

| Column / label in files | Name in the paper |
|---|---|
| `same_as_last_month`, `last_month`, "last-month" | same as last month (persistence) |
| `seasonal_naive`, `seasonal` | seasonal naive |
| `no_spike`, `random` | realised random list (one fixed list of 8; expected precision 0.101) |

## 1. Headline per block (horizon 1, *k* = 8)

| Value | B1 | B2 | Source |
|---|---|---|---|
| Mean precision@8 | 0.250 | 0.167 | `outputs/stageC2_scoring.txt` lines 6 and 92 |
| Mean hits per list (precision × 8) | 2.0 | 1.3 | derived from the same lines (shown in the paper as 2.0 and 1.3) |
| Lift over base rate 0.101 | +0.149 | +0.065 | lines 6, 92 |
| Mean AP | 0.291 | 0.214 | lines 6, 92 |
| Same as last month: precision / AP | 0.198 / 0.199 | 0.094 / 0.112 | lines 7, 93 |
| Seasonal naive: precision / AP | 0.083 / 0.140 | 0.083 / 0.140 | lines 8, 94 |
| Realised random list: precision / AP | 0.083 / 0.101 | 0.146 / 0.101 | lines 9, 95 |
| Difference vs each baseline, 95% month-block bootstrap interval, months won/tied/lost | lines 7–9 | lines 93–95 | `stageC2_scoring.txt` |
| AP-difference intervals | line 15 | line 101 | `stageC2_scoring.txt` |
| Months with no hit | 2024-09 | 2026-01 | lines 10, 96 |
| Broad-rise vs calm months | lines 11–12 | lines 97–98 | `stageC2_scoring.txt` |
| Verdicts | BSC2 not met; DSC3 descriptive only | BSC2 not met; DSC3 descriptive only | lines 13–14, 99–100 |
| Monthly rows (tau, n_eval, positives, precision, avg_precision, base_*, ap_*, broad) | 12 rows | 12 rows | `outputs/stageC2_months_B1_h1.csv`, `outputs/stageC2_months_B2_h1.csv` |
| Months lost/tied per baseline; hits per month | — | — | `outputs/stageC4_derived.txt` "Months lost and tied" section |

Rule: never show a precision figure without its baselines and interval (guardrail 3).

## 2. Bootstrap seed check (diagnostic)

Range of interval ends and "excludes 0 in N of 50 seeds" for each block and baseline (e.g. B2 vs seasonal naive excludes 0 in 38 of 50 seeds). Source: `outputs/stageG_bootstrap_seed_check.txt` lines 2–7. Label as a diagnostic; the pre-registered seed is 20261210.

## 3. *k* curve (*k* = 8 to 37)

| Value | Source |
|---|---|
| Precision at each *k* for model, last month, seasonal, random (columns `k, model, lift, ap, last_month, seasonal, random`) | `outputs/stageC2_kcurve_B1_h1.csv`, `outputs/stageC2_kcurve_B2_h1.csv` (30 rows each) |
| "model above each baseline at 30 of 30 *k*", mean precision across *k* (0.386 B1, 0.400 B2) | `stageC2_scoring.txt` lines 52 and 137 |
| Smallest margin over the best baseline across *k* | `outputs/stageC4_derived.txt` "k curve at selected k" section |

Label: point estimates at other *k* are dependent comparisons (guardrail 3). Any *k* control stays within 8–37.

## 4. DC 07 comparison (B2 only)

| *k* | Model | DC 07 list | Difference interval | Won/tied/lost | Source |
|---|---|---|---|---|---|
| 34 | 0.510 | 0.436 | [+0.037, +0.110] | 10/0/2 | `stageC2_scoring.txt` line 138 |
| 37 | 0.559 | 0.459 | [+0.061, +0.133] | 11/1/0 | line 139 |

Label: the *k* = 37 mapping is the researchers' interpretation, not an agency clarification (VERIFY item 4).

## 5. Horizon 2 (sensitivity item 2)

B1: `stageC2_scoring.txt` lines 54–66, monthly rows `outputs/stageC2_months_B1_h2.csv`, *k* curve `outputs/stageC2_kcurve_B1_h2.csv`. B2: lines 141–153 (note B2 h2 selected C = 10.0), `outputs/stageC2_months_B2_h2.csv`, `outputs/stageC2_kcurve_B2_h2.csv`. Label as a sensitivity analysis, not the primary result; B1 h2 is "inferential" under DSC3 only as a sensitivity result.

## 6. Other model families (scored once, comparison only)

| Value | Source |
|---|---|
| B1 family precision@8 / AP with settings | `stageC2_scoring.txt` lines 45–49 (line 45 is the selected logistic model) |
| B2 family precision@8 / AP with settings | lines 130–134 (horizon 2 families: lines 80–84 and 167–171) |
| Tuning fold means and SDs, selection rule | `outputs/stageC1_tuning.txt`; selection `outputs/stageC1_selection.json` |

## 7. Errors by province (must travel with any list view)

| Value | Source |
|---|---|
| Per province: positives, listed, caught, false_alarms, missed, cluster, flat_run_province, barmm | `outputs/stageC2_errors_by_province_B1_primary_h1.csv`, `outputs/stageC2_errors_by_province_B2_primary_h1.csv` (79 province rows each) |
| Most-missed provinces; never positive / never listed counts; BARMM, flat-run and other groups; clusters | `stageC2_scoring.txt` lines 34–44 (B1) and 120–129 (B2) |
| k-means silhouettes and chosen *c* | `stageC2_scoring.txt` lines 29–32 (B1) and 115–118 (B2) |

Guardrail 5: show the provinces never caught (BARMM provinces, Guimaras, Catanduanes, Aurora), the months with no hit and the months lost to baselines.

## 8. Task 2 (exploratory, onset of broad rises)

Columns `tau, share_at_target, actual, persistence, never, lr_prob, lr_alarm_baserate, lr_alarm_05, train_events, train_months` in `outputs/stageC2_task2_B1_h1_primary.csv`, `outputs/stageC2_task2_B2_h1_primary.csv` (h2 and the item 13 B2-window files are sensitivity only). Show as counts with "based on 7 events" and no intervals (guardrail 8).

## 9. Sensitivity list

All items 1–13 per block: `outputs/stageC3_sensitivity.txt` (B1 from line 3, B2 from line 44, Task 2 item 13 from line 91). The extreme-exclusion ranges quoted in the paper (B1 0.208–0.229, B2 0.177–0.198) come from this file.

## 10. December 2026 demonstration

| Value | Source |
|---|---|
| Rank, province, mom_l1, mom_l2, mom_l3, trail_run, extreme_flag, ranking_score, top8 (79 rows) | `prospective/ranking_2026-12_h1.csv` |
| Latest month 2026-11, target 2026-12, horizon 1, C = 0.01, training months 2019-02..2026-11, 7,426 training rows, features, flags on (R2, R3, R5) | `prospective/ranking_2026-12_h1_meta.json` |
| Status text and caveats | `prospective/ranking_2026-12_h1.md` |

Labels: a demonstration, not evaluated and not a deployment; ranks 8 and 9 differ by about 0.0001; the tariff rate in force on 1 December 2026 is not verified; whether November values changed between 1 and 9 December is unknown (guardrail 7). Its outcome is not a result unless the frozen B3 plan (`16_future_block_plan.md`, `16b`, `16c`) is followed.

## 11. Data description (EDA)

| Value | Source |
|---|---|
| Yearly price and MoM summary (mean, median, SD, min–max, zero share) | `submission/build_scripts/table_eda.json` (submission Table 2) |
| EDA statistics behind Figure 2 | `submission/build_scripts/eda_stats.txt` |
| National average ₱40.29 (Nov 2025) → ₱51.51 (Apr 2026) | raw data file above, "Philippines" row |
| Cleaning audit and data windows | `14_full_paper.md` Tables 3.1–3.6; `outputs/ch3_out.txt` |

## 12. Limitations the page must disclose (guardrail 9)

Deviation 1 and the earlier sightings; the fixed random list; data caveats (revisions, collection rounds, Maguindanao row, Quirino, release date as an upper bound); no claim about price impact. Wording: `14_full_paper.md` 5.4 and Appendix C.

## Not for display

Files with `synthetic` in the name (`outputs/stageC_synthetic*`, `prospective_synthetic_h1.*`) are pipeline tests on synthetic data and must not appear as results.
