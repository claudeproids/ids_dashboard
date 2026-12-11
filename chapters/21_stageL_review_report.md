# Stage L Review Report: New Title, Whole-Paper Review and Dashboard Readiness (11 December 2026)

**Decision: GO for dashboard development, with the guardrails in Section 5.** The paper's claims, outputs, limitations and intended use agree with one another after the Stage L fixes. The decision does not depend on the open external items in Section 6, which the paper already discloses.

No model was retrained, retuned or rescored, B3 was not run, and no frozen flag, result or conclusion changed. The dashboard was not started.

## 1. Title check

**Approved title:** Ranking Philippine Provinces by Risk of the Largest Next-Month Rice Price Rises With Logistic Regression: Decision Support for NFA Buffer-Stock Release Review

| Element | Paper | Verdict |
|---|---|---|
| "largest ... rises" (target) | Task 1 labels the *k* = 8 provinces with the largest month-on-month change in the target month as positive (3.3): a relative top-*k* target | Accurate. In every B1 and B2 month the 8th-largest change was positive (smallest +1.09%), so every positive was a real rise. In 2 of the 106 months of the whole file it was not, so "largest rises" is exact for the evaluation blocks and a close description in general |
| "next-month" (horizon) | Horizon 1: information month *i*, target month τ = *i* + 1; forecast on the first working day of τ (3.6) | Accurate, read as "the month after the latest published data". The list is issued after the target month has begun; the paper says so, and horizon 2 is a sensitivity check |
| "by risk of" | Logistic-regression scores, not calibrated above about 0.20 (4.2) | Accurate as an ordering by relative risk. To keep this consistent, the full paper's 5.4 item 8 and the submission's threat 4 now say the scores order provinces by relative risk and are not calibrated probabilities |
| "With Logistic Regression" | Selected from five course classifiers by the pre-registered rule (4.2) | Accurate. The selection from five classifiers and the rolling-origin evaluation are stated in the abstract |
| "Decision Support for NFA Buffer-Stock Release Review" | 1.3, 3.9, 5.3 and 5.5: background to a proposed monthly DA review; not an allocation rule; iterate, not deploy | Accurate. The phrase does not say the model allocates or decides. The review is the DA's (the NFA holds the stock), and the monthly review is the study's proposal, not documented DA practice; both are stated in the paper |

The title was applied to the full paper (`paper_parts/front.md` → `14_full_paper.md`) and the submission copy (DOCX, PDF and the DOCX title property). The frozen pre-registration (`12_prereg_frozen.md`, hashed) keeps its original title. The defence results display (`results_display/results_display.html`) still shows the old heading; the dashboard should use the new title.

## 2. What was checked, and how

- **Numbers.** Every decimal number in the submission copy was matched by script against `14_full_paper.md`, `scripts/outputs/*` and the EDA output. All are found except three values that appear in other forms: 37.5 (alt text, from 37.47), 44.8 and 44.1 (from 0.4479 and 0.4409). The derived differences in IV-G (0.4, 0.6, 0.2 provinces) are the saved mean differences × 8.
- **Results against saved outputs.** The following were re-read from the outputs, not from earlier reviews:
  - the selection rule and fold SDs (`stageC1_tuning.txt`);
  - the sensitivity checks (`stageC3_sensitivity.txt`);
  - the province errors, including the BARMM, Guimaras, flat-run and "other" counts (`stageC2_errors_by_province_*_primary_h1.csv`);
  - the monthly series behind Figure 3.
- **Consistency.** The objectives (BO/DMO/BSC/DSC in 1.4–1.6; SO1–SO4 in the submission), the target, methods, metrics, scorecard (4.10), conclusions (5.3), limitations (5.4) and recommendations (5.5) were compared line by line between the full paper and the submission copy.
- **Citations.** Every in-text citation in the submission has a reference entry and every entry is cited (checked by script at the last build; no citation was added in Stage L). External sources were **not** re-opened in this pass. Claims were checked against the paper's own source notes, and Stage K's source checks are not treated as proof. Citation-level re-verification of sources is not part of this decision.
- **Course requirements.** The submission was checked against each item in the requirements PDF, and against the ACM template's layout and styles.

## 3. Issues found and fixed (all wording; logged in `15_audit_log.md` L-01 to L-05 and `17_issue_register.md` L1–L8)

1. **Overstated business gain (submission IV-G).** The paper said the model would place "about one or two more" fast risers in each 8-province list. The saved results show about +0.4 in B1 and +0.6 in B2 against same-as-last-month, and +0.2 against the realised random list in B2, none of them reliable. This was the most serious defence and dashboard risk. **Fixed.**
2. **Missing sensitivity result (submission IV-F).** The extreme-exclusion checks were left out. With them, B1 is 0.208–0.229 and B2 is 0.177–0.198, and the model stays above same-as-last-month in every variant. **Fixed.**
3. **Selection wording.** The paper now says every other family was within 0.125 of the best *logistic* setting, with an AP tie-break, matching 4.2. **Fixed.**
4. **Spread over folds for all models** (a course requirement). Fold SDs were added to Table 3. **Fixed.**
5. **"Risk" versus "scores are not risks."** These are now consistent in both papers. **Fixed.**
6. **Abstract.** It now states the relative top-8 target, rolling-origin scoring, logistic regression selected from five classifiers, and the nonbinding decision-support role (196 words). **Fixed.**
7. **EDA wording.** "Almost every province" was changed to "many provinces". The Yao et al. (2005) comparison was limited to the October fall, because the April and September means are driven by the 2026 and 2023 surges. Class balance (10.1% positive by construction) was added. **Fixed.**
8. **Design caveats carried from the full paper.** The *k* = 8 criterion favours the smallest *k*, and the FAO/WFP cut-off is used "by analogy". **Fixed.**
9. **Course outline items.** Future research was cut to three directions, and the Section V deployment note now points back to IV-E for the 6-of-8 observation. **Fixed.**
10. **Full paper.** A sentence fragment in Appendix C item 20 was repaired, and the outdated Appendix D template row was updated. **Fixed.**

The submission copy is 15 pages in LibreOffice, with a little space left on page 15. Word may lay it out slightly differently; if it reaches 16 pages there, trim words rather than fonts.

## 4. Points that remain defensible but should be stated plainly at the defence

- The headline (BSC2) was **not met** in either block, and both blocks are descriptive only. The positive evidence is AP over the whole ranking and point estimates at every *k*. These are dependent comparisons on the same 12 months.
- The random baseline is one fixed list (strict in B2), and the B2 margin over the seasonal rule is borderline across bootstrap seeds.
- Deviation 1: written group approval was not given before scoring. Some evaluation-period values had also been seen before the design was frozen.
- *k* = 8 is a research setting, not NFA capacity. The DC 07 *k* = 37 mapping is the researchers' interpretation.
- The list is issued on the first working day of the target month (horizon 1). Whether that is early enough for NFA logistics is unknown.

## 5. Guardrails the dashboard must follow

1. **Present saved results only.** The dashboard reads the frozen outputs (`stageC2_*`, `stageC3_sensitivity.txt`, the S18 demonstration files) and computes nothing beyond counting and averaging saved rows.
   - It fits no model and produces no new monthly list.
   - The January 2027 run is blocked as coded and needs its own logged approval.
   - B3 must not be run.
2. **Label the role on every view.** Use the wording "Nonbinding decision support for the DA's review of release areas; not an allocation rule and not a deployed system." Never use wording such as "recommended releases", "allocate" or "priority list".
3. **Show the verdicts next to the numbers.**
   - BSC2 not met in either block; both blocks descriptive only (DSC3).
   - The AP result, labelled as whole-ranking evidence.
   - Point estimates at other *k*, labelled as dependent comparisons.
   - Never show a precision figure without its baselines and interval.
4. **Scores are ranking scores.** Do not label them "probability", "chance" or "risk %".
   - Note that they are not calibrated above about 0.20.
   - In the December 2026 demonstration, ranks 8 and 9 differ by about 0.0001.
5. **The error table travels with the list.** Any list view must also show:
   - the provinces never caught (the BARMM provinces, Guimaras, Catanduanes and Aurora);
   - the months with no hit;
   - the months lost to baselines.
6. ***k* = 8 is a research setting.** Label it as not NFA capacity. If a *k* control is offered, keep it within the saved 8–37 curve, and mark *k* = 37's DC 07 mapping as the researchers' interpretation.
7. **The December 2026 list is a demonstration.**
   - It has not been evaluated and is not a deployment.
   - The tariff rate in force on 1 December 2026 is not verified.
   - Whether November values changed between 1 and 9 December is unknown.
   - Do not show its outcome as a result unless the frozen B3 plan is followed.
8. **Task 2** is shown as counts (persistence caught continuations; no method anticipated an onset), with "based on 7 events" and no intervals.
9. **Disclose the limitations on the page.**
   - Deviation 1 and the earlier sightings.
   - The fixed random list.
   - The data caveats: revisions, collection rounds, the Maguindanao row, Quirino, and the release date as an upper bound.
   - No claim about price impact.
10. **Attribution and title.** Show the PSA attribution line on every data view, and use the approved title.

## 6. Remaining `[VERIFY]` and unresolved items (unchanged by Stage L; full paper Appendix C)

1. Whether the food security emergency is still in force after 11 December 2026 (item 2; only the DA can confirm).
2. ₱53 SRP issuance: proposal only (item 3).
3. Publication dates of EO 39 (R1) and of EO 102 in the Official Gazette (R4) (item 4).
4. DC 07 *k* = 37 mapping: the researchers' interpretation, not an agency clarification (item 5).
5. First release date of each month's data: 9 December 2026 is an upper bound only (item 7).
6. Revisions to past values (item 8).
7. How the two collection rounds are combined (item 9).
8. Coverage of the Maguindanao row after 2022 (item 10).
9. Cause of Quirino's April 2026 rise (item 11).
10. NFA capacity *k*, the minimum useful margin and the 95% level [NO BASIS FOUND] (items 14–16).
11. NFA lead time and release records (item 17).
12. B3:
    - the first publication day (item 18);
    - the end-date lines, approved but not yet applied (item 19).
13. December 2026 demonstration inputs (item 20):
    - the rate in force on 1 December 2026;
    - any changes to November values between 1 and 9 December.
14. The instructor's confirmation of the dashboard format (Appendix F).

## 7. Files changed in Stage L

- `paper_parts/front.md`, `paper_parts/appendices.md`, `scripts/build_paper.py` (Stage L block), `scripts/stageL_fix_parts.py` (new), `14_full_paper.md` and `paper_parts/body.md` (rebuilt), `_fstage_log.json`, `15_audit_log.md`, `17_issue_register.md`, and this report.
- `submission/Sajueka_Dollesin_Perez_ACM_submission.docx` and `.pdf`, `submission/build_scripts/content.py` and `build_docx.py`, and `submission/stageL_submission_changes.md` (new; before and after text for all 25 changed blocks).
- Backups: `_prev_before_F/*_before_L.*`.
