# Prospective Demonstration: Province Ranking for December 2026 (Nonbinding)

**Status: a demonstration of the proposed monthly process, not evidence that the model is ready for operational allocation.** Logged as deviation 8 (Table 4.16). Nothing in Chapters 4–5 changes.

**Limitation stated up front.** The paper's pre-registered business criterion for the top 8 (BSC2: lift above every baseline with the interval above zero) was **not met in either evaluation block** (B1: interval vs same-as-last-month [−0.031, +0.146]; B2: interval vs random [−0.073, +0.125]; Table 4.15). Both blocks are descriptive only under DSC3. Read the list below with that in mind.

## 1. Record

| Field | Value |
|---|---|
| Data source | PSA OpenSTAT table 2M4ARN01, regular-milled rice, retail price by province (79 provinces) |
| Latest reference month | November 2026 (the December 2026 column is empty, ".") |
| Table update date (as shown by OpenSTAT) | 1 December 2026 |
| Download date of the file used | 9 December 2026 (an upper bound on availability only) |
| Next scheduled update (as shown by OpenSTAT) | 4 January 2027 (re-checked on the table's Metadata tab, 11 December 2026: latest update 12/1/2026, next update 1/4/2027) |
| Forecast date | Tuesday 1 December 2026 (first working day of the target month; 3.3) |
| Information month | November 2026 |
| Target month and horizon | December 2026, horizon 1 |
| Model | Logistic regression, C = 0.01 (the latest frozen selection, B2 h1), *k* = 8, Table 4.3 defaults, R6 excluded |
| Training rows | 7,426 province-months; target months February 2019 – November 2026 |
| Features used | 18 columns: the 13 frozen features plus flags R1–R5 |
| Policy flags on for December 2026 | R2 (EO 62 tariff flag, as frozen in the code; the actual December 2026 rate is not verified), R3 (food security emergency, as of the 11 December 2026 register search), R5 (EO 105 mechanism) |
| Input data file | `544b2954-2M4ARN01.csv` (SHA-256 7d1638cf…73bd9). The run did not save its input path; this is the only copy of the table in the project, and its hash matches the frozen pre-registration (S12) |
| Code | `scripts/prospective_demo.py` (SHA-256 b93e30e1…cb5d47) importing `scripts/rice_pipeline.py` unchanged (SHA-256 0483be06…b438, matches the hashed copy) |
| Outputs | `ranking_2026-12_h1.csv` (SHA-256 0d555f2a…89f0a), `ranking_2026-12_h1_meta.json` (SHA-256 95ff59f4…3583); same bytes as `scripts/outputs/prospective_real_h1.*` |

## 2. Readiness checklist

| Check | Status |
|---|---|
| November 2026 prices published by the forecast date | Ready. OpenSTAT showed an update on 1 December 2026. [VERIFY] that no value changed between 1 and 9 December; the file used is the 9 December download |
| December 2026 outcome not in the data (no look-ahead) | Ready. The December column is empty; the script asserts the target rows have no outcome and every training row has a known one |
| Features use only months up to November 2026 | Ready. Enforced by the frozen row builder (the seasonal feature uses December 2025; month-of-year is calendar) |
| Frozen code unchanged | Ready. Pipeline hash matches |
| Frozen settings (model, C, *k*, tie seed, defaults) | Ready. Nothing tuned; no B1 or B2 result used to choose anything |
| A saved fitted model | **Not available by design.** 3.9 refits the scaler and coefficients each month on all published months. Done once here with frozen settings, on the group's approval (deviation 8) |
| Policy flags as of the forecast date | **Partly checked.** The frozen regime table carries R2, R3 and R5 forward to the last month. R3: DC 03 stays in force until lifted (Sec. 2), and no lifting circular appears in the National Administrative Register as of 11 December 2026 (researchers' search). R5: EO 105 applies from 1 January 2026. Its certified copy keeps EO 62's 15% to 31 December 2025, and its Annex A lists 15% from 1 January 2026, to be adjusted within 15–35% only upon DA certification that trigger prices are reached, under guidelines from an inter-agency group (Office of the President, 2025b, Secs. 2–3 and Annex A). R2: the frozen code still carries the EO 62 flag, but EO 62's rate is **not** assumed to have continued unchanged; the rate actually in force on 1 December 2026 was not verified: EO 105 sets 15% as the starting rate, and no DA certification or later rate-adjustment issuance was found or opened [VERIFY]. The list therefore stays a nonbinding demonstration |
| Next month's run (January 2027) | **Blocked as coded.** `load_panel` stops at November 2026; lifting it is a code change that needs its own logged approval |

## 3. Ranking of all 79 provinces (top 8 in bold)

"Ranking score" is the model's output used only to order provinces. The paper does not show that these scores are calibrated probabilities, so they should not be read as the chance of a spike. Ranks 8 and 9 differ by about 0.0001, so the boundary of the top 8 is not meaningful at that level.

| Rank | Province | Ranking score | Top 8 | Nov 2026 MoM % | Extreme flag |
|---|---|---|---|---|---|
| 1 | **Ifugao** | 0.1720 | **yes** | -6.90 | 1 |
| 2 | **Marinduque** | 0.1669 | **yes** | +8.56 | 1 |
| 3 | **Isabela** | 0.1537 | **yes** | -0.42 | 0 |
| 4 | **Negros Occidental** | 0.1488 | **yes** | -4.81 | 1 |
| 5 | **Quezon** | 0.1461 | **yes** | -4.47 | 1 |
| 6 | **Sultan Kudarat** | 0.1377 | **yes** | -0.09 | 0 |
| 7 | **Cagayan** | 0.1330 | **yes** | +1.09 | 0 |
| 8 | **Apayao** | 0.1315 | **yes** | +7.76 | 1 |
| | *end of the top 8 (research setting, not NFA capacity)* | | | | |
| 9 | Occidental Mindoro | 0.1313 |  | -0.53 | 0 |
| 10 | Laguna | 0.1282 |  | -3.08 | 0 |
| 11 | Ilocos Norte | 0.1266 |  | +1.15 | 0 |
| 12 | Bataan | 0.1249 |  | -2.31 | 0 |
| 13 | Tarlac | 0.1248 |  | -4.09 | 0 |
| 14 | Pangasinan | 0.1231 |  | -1.37 | 0 |
| 15 | Oriental Mindoro | 0.1202 |  | -1.24 | 0 |
| 16 | Lanao del Norte | 0.1199 |  | +1.39 | 0 |
| 17 | Nueva Vizcaya | 0.1182 |  | +1.37 | 0 |
| 18 | Abra | 0.1156 |  | -9.23 | 1 |
| 19 | Romblon | 0.1155 |  | -4.30 | 1 |
| 20 | Rizal | 0.1122 |  | -1.14 | 0 |
| 21 | Quirino | 0.1121 |  | -0.28 | 0 |
| 22 | Bulacan | 0.1095 |  | -1.67 | 0 |
| 23 | Benguet | 0.1060 |  | -0.65 | 0 |
| 24 | Aurora | 0.1055 |  | -1.51 | 0 |
| 25 | Nueva Ecija | 0.1045 |  | +3.46 | 0 |
| 26 | Zambales | 0.1027 |  | -2.14 | 0 |
| 27 | Camiguin | 0.1016 |  | +6.17 | 1 |
| 28 | Kalinga | 0.1010 |  | +2.22 | 0 |
| 29 | Zamboanga Sibugay | 0.1001 |  | +5.62 | 1 |
| 30 | South Cotabato | 0.1000 |  | +0.04 | 0 |
| 31 | Pampanga | 0.0990 |  | -0.62 | 0 |
| 32 | Batangas | 0.0989 |  | +0.12 | 0 |
| 33 | Aklan | 0.0970 |  | -5.04 | 0 |
| 34 | Masbate | 0.0969 |  | -2.62 | 0 |
| 35 | Ilocos Sur | 0.0964 |  | +1.20 | 0 |
| 36 | Davao de Oro (Compostela Valley) | 0.0963 |  | -0.94 | 0 |
| 37 | Davao del Norte | 0.0940 |  | +1.54 | 0 |
| 38 | Tawi-Tawi | 0.0937 |  | +0.00 | 0 |
| 39 | Sarangani | 0.0921 |  | -0.93 | 0 |
| 40 | Cavite | 0.0914 |  | +0.14 | 0 |
| 41 | Surigao del Norte | 0.0908 |  | +3.61 | 0 |
| 42 | Iloilo | 0.0892 |  | -3.39 | 0 |
| 43 | Eastern Samar | 0.0878 |  | +1.96 | 0 |
| 44 | Palawan | 0.0875 |  | +0.37 | 0 |
| 45 | Antique | 0.0858 |  | -2.35 | 0 |
| 46 | Zamboanga del Norte | 0.0848 |  | -0.58 | 0 |
| 47 | Cebu | 0.0846 |  | -0.34 | 0 |
| 48 | Camarines Norte | 0.0843 |  | -0.36 | 0 |
| 49 | Negros Oriental | 0.0821 |  | -0.24 | 0 |
| 50 | Davao Oriental | 0.0811 |  | -0.75 | 0 |
| 51 | Northern Samar | 0.0787 |  | +0.75 | 0 |
| 52 | Albay | 0.0787 |  | -2.37 | 0 |
| 53 | Zamboanga del Sur | 0.0756 |  | +3.22 | 0 |
| 54 | Camarines Sur | 0.0754 |  | -4.97 | 0 |
| 55 | Mountain Province | 0.0730 |  | -0.49 | 0 |
| 56 | Davao Occidental | 0.0729 |  | +0.00 | 0 |
| 57 | Misamis Occidental | 0.0721 |  | -0.31 | 0 |
| 58 | Samar | 0.0720 |  | -1.46 | 0 |
| 59 | La Union | 0.0714 |  | -1.65 | 0 |
| 60 | Sorsogon | 0.0714 |  | +0.57 | 0 |
| 61 | Agusan del Norte | 0.0714 |  | +3.68 | 0 |
| 62 | Basilan | 0.0713 |  | +0.00 | 0 |
| 63 | Capiz | 0.0712 |  | +0.23 | 0 |
| 64 | Leyte | 0.0695 |  | -0.06 | 0 |
| 65 | Agusan del Sur | 0.0654 |  | -1.75 | 0 |
| 66 | Bukidnon | 0.0653 |  | -1.54 | 0 |
| 67 | Maguindanao | 0.0647 |  | -0.25 | 0 |
| 68 | Surigao del Sur | 0.0601 |  | +3.06 | 0 |
| 69 | Cotabato (North Cotabato) | 0.0600 |  | +1.25 | 0 |
| 70 | Southern Leyte | 0.0593 |  | +0.71 | 0 |
| 71 | Bohol | 0.0561 |  | +0.95 | 0 |
| 72 | Davao del Sur | 0.0550 |  | +0.40 | 0 |
| 73 | Misamis Oriental | 0.0524 |  | +0.60 | 0 |
| 74 | Siquijor | 0.0495 |  | -0.94 | 0 |
| 75 | Catanduanes | 0.0489 |  | +0.00 | 0 |
| 76 | Biliran | 0.0477 |  | +1.08 | 0 |
| 77 | Guimaras | 0.0471 |  | +1.86 | 0 |
| 78 | Dinagat Islands | 0.0408 |  | -0.14 | 0 |
| 79 | Lanao del Sur | 0.0335 |  | +2.42 | 0 |

Columns: "Nov 2026 MoM %" is the province's month-on-month change in November 2026 (the latest known change). "Extreme flag" = 1 when that change is extreme by the frozen median/MAD rule (3.4), in either direction.

**What this study observes (description only).** Five of the top 8 carry an extreme flag, and they include both sharp November rises (Marinduque +8.56%, Apayao +7.76%) and sharp falls (Ifugao −6.90%, Negros Occidental −4.81%, Quezon −4.47%). This study infers that the model treats a large move in either direction as a warning sign; it was not tested separately. Guimaras (77), Catanduanes (75), Aurora (24) and the BARMM provinces (Tawi-Tawi 38, Basilan 62, Maguindanao 67, Lanao del Sur 79) are again outside the top 8, matching the blind spots in 4.7.

## 4. How DA and FTI could use this list (plain language)

Under DC No. 04, s. 2025, the DA lists the areas that can receive NFA rice and their monthly allocations, FTI invites the listed LGUs, and rice moves only when an LGU signs, orders and asks to withdraw (DA, 2025d). The study proposes one place for this list in that process: when the DA reviews its list each month, and when FTI decides which LGUs to contact, the ranking points to provinces worth a closer look first. Staff would then check those provinces against what they already know (local prices this week, stock, whether the LGU already takes part) before acting.

The list does not decide anything. It does not say how much rice to send, it does not trigger a release, and it should not be used to release rice automatically to the ranked provinces. The 8 is the study's research setting; it is not the number of provinces NFA can serve, which this study could not find (Appendix C, item 14). Earlier work also found that NFA releases did not clearly stabilise prices (Yao et al., 2007), so a better list is not shown to lower prices.

## 5. Limitations

1. **The top-8 criterion failed in both blocks** (BSC2, above). This list is not approved as a stand-alone rule.
2. **One month only.** A single ranking says nothing about accuracy until December 2026 prices are known.
3. **Scores are ranking scores,** not calibrated probabilities.
4. **k = 8 is a research setting,** not verified NFA capacity.
5. **Known blind spots.** The model never caught Guimaras, Catanduanes, Aurora or a BARMM province in either block (4.7), and none of them is in this top 8.
6. **Policy flags carried forward** without a check on the forecast date (readiness table).
7. **Data downloaded after the forecast date** (9 December); possible revisions after 1 December are unchecked.

## 6. Next prospective evaluation step

After OpenSTAT's update scheduled for 4 January 2027: download the table, record the update and download dates, compute each province's December 2026 month-on-month change, mark the true top 8 with the frozen tie rule, and report precision@8 for this list beside the three pre-registered baselines (same as last month, seasonal naive, random). Label it as one prospective month, outside B1 and B2, with no change to any setting. This scoring step is not done here, and the January 2027 ranking needs the `load_panel` change approved first.
