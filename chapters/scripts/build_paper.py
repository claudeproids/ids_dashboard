"""Assemble the full paper (14_full_paper.md) from the chapter files. Text only; no numbers are computed."""
import re, os
CH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rd(f): return open(os.path.join(CH, f), encoding="utf-8").read().split("\n")
def span(lines, start_pat, end_pat=None):
    i = next(n for n, l in enumerate(lines) if re.match(start_pat, l))
    j = len(lines) if end_pat is None else next(n for n, l in enumerate(lines) if n > i and re.match(end_pat, l))
    return lines[i:j]

ch1 = open(os.path.join(CH, "paper_parts/ch1_final.md"), encoding="utf-8").read()

# Chapter 2: file 07, section "## 2. Chapter 2" up to "## 3. Updated needs map"; headings up one level
c2 = span(rd("07_chapter2_rrl.md"), r"^## 2\. Chapter 2", r"^## 3\. Updated needs map")[1:]
c2 = ["# CHAPTER 2. REVIEW OF RELATED LITERATURE", ""] + [re.sub(r"^#(#+) ", r"\1 ", l) if l.startswith("###") else l for l in c2]

# Chapter 3: file 08 (3.1-3.2.14), 11a (3.3-3.6 + leakage audit), 11b (3.7-3.11)
c3a = span(rd("08_chapter3_data_understanding_cleaning.md"), r"^## 1\. Chapter 3", r"^#### 3\.2\.15")[1:]
c3a = [re.sub(r"^#(#+) ", r"\1 ", l) if l.startswith("###") else l for l in c3a]
c3b = span(rd("11a_chapter3_design_3-3_to_3-6.md"), r"^## Chapter 3\.3", r"^## Log Rows")
c3c = span(rd("11b_chapter3_design_3-7_to_3-11.md"), r"^## Chapter 3\.7", r"^## 6\. Synthetic")
c3 = ["# CHAPTER 3. METHODOLOGY", ""] + c3a + c3b + c3c
c3 = [l.replace("## Chapter 3.", "## 3.").replace("## Leakage Audit (3.3 to 3.6)", "### 3.6.5 Leakage Audit (3.3 to 3.6)") for l in c3]
c3 += open(os.path.join(CH, "paper_parts/ch3_12.md"), encoding="utf-8").read().split("\n")

# Chapters 4-5: file 13 from section 0 to the Questions block (Appendix 4A kept)
t13 = rd("13_chapter4_5.md")
c0 = span(t13, r"^## 0\. Decisions Made", r"^# CHAPTER 4")
c45 = span(t13, r"^# CHAPTER 4", r"^## Questions and Concerns")
c0 = [l.replace("## 0. Decisions Made at Stage C0 (before any real-data model was fitted)", "## 4.0 Decisions Made Before Scoring (Stage C0)") for l in c0]
c0 = [re.sub(r"^### 0\.(\d)", r"### 4.0.\1", l) for l in c0]
c4 = [c45[0], ""] + c0 + c45[1:]

body = "\n".join([ch1, ""] + c2 + [""] + c3 + [""] + c4)

# harmonise cross-references to working files (Stage F: the broad regex that turned "0.01, 0.1" into
# "0.Supplementary File S01, 0.1" was removed, and the 11a rules no longer leave "(3.6.4." behind)
import json
LOG = os.path.join(CH, "_fstage_log.json")
flog = json.load(open(LOG)) if os.path.exists(LOG) else []
flog = [e for e in flog if e.get("file") != "build"]
def R(fid, where, old, new, n=1, regex=False):
    global body
    c = len(re.findall(old, body)) if regex else body.count(old)
    assert c == n, (fid, where, c, old[:70])
    body = re.sub(old, new, body) if regex else body.replace(old, new)
    flog.append({"id": fid, "file": "build", "where": where, "before": old, "after": new})

R("F1", "3.11.2 item 8", "(11a, 0.2)", "(Supplementary File S11a, Section 0.2)")
R("F1", "3.3-3.6", "(11a, Section 0.3,", "(Supplementary File S11a, Section 0.3,", 3)
R("F2", "3.8.3", "the rule in 11a, 3.6.4.", "the rule in 3.6.4.")
body = re.sub(r"\(11a, (\d)", r"(\1", body)
body = re.sub(r"\b11b, (\d)", r"\1", body)
body = re.sub(r"\(11b (\d)", r"(\1", body)
body = re.sub(r"file 10, Section 4(\.\d)?", "Appendix C", body)
R("F1", "3.5.1 table", "(file 02/03)", "(Supplementary Files S2 and S3)")
body = re.sub(r"\bfiles? (0\d|1\d)([ab]?)\b", lambda m: f"Supplementary File S{int(m.group(1))}{m.group(2)}", body)
body = re.sub(r" \((S\d+(?:, S\d+)*)\)(?=\s*$)", "", body, flags=re.M)          # suggestion tags at line ends in headings
body = re.sub(r"^(#+ .*?)\s*\((?:S\d+[^)]*)\)\s*$", r"\1", body, flags=re.M)
body = re.sub(r"\(0\.(\d)\)", r"(4.0.\1)", body)                                  # file 13 section 0.x -> 4.0.x
body = body.replace("Stage C reports", "Chapter 4 reports").replace("in Stage C", "in Chapter 4")
body = body.replace("Course Guideline (Weeks 12–14); James et al. (*ISLR*, not opened; Supplementary File S7, Section 5); ",
                    "Course Guideline (Weeks 12–14); ")
body = body.replace("### 3.6.4 Feasibility Rule DSC3 (S12). **Partly agree**", "### 3.6.4 Feasibility Rule DSC3")
body = body.replace("### 3.11.3 Ex-post checks (S18). **Partly agree** that the adviser could be asked", "### 3.11.3 Ex-post checks")
body = body.replace("## 3.9 Deployment (plan in words only; S16)", "## 3.9 Deployment (plan in words only)")
body = body.replace("The first run of the scripts in Step 3", "The first run of the cleaning scripts")
body = body.replace("is the Step 4 table", "is in Supplementary File S9")
body = body.replace("(disclosure, Stage A check S7)", "(disclosure; Supplementary File S10, check S7)")
body = body.replace("(Supplementary File S10, S7)", "(Supplementary File S10, check S7)")

# ---- Stage F fixes, Chapters 2-3 (sources 07, 08, 11a, 11b are hashed or historical, so fixed here) ----
R("F1", "2.8.1", "could be opened in this session (Section 5).", "could be opened (Supplementary File S7, Section 5).")
R("F1", "2.10", "The searches are logged in Section 6.", "The searches are logged in Supplementary File S7, Section 6.")
R("F1", "2.12", "In the searches logged (Section 6),", "In the searches logged (Supplementary File S7, Section 6),")
R("F1", "2.9.3", "This supports problem D1 and its recommended handling.",
  "This supports reporting approximate per-block intervals together with counts of months won (question D1, 3.6.3).")
R("F1", "2.9.4", "(added; D3)", "(added by this study; 3.8.2)")
R("F7", "2.9.5", "a model with only about 4 to 8 past events would not meet any stated criterion. That count comes from the study's own diagnostics.",
  "a model with only 5 (before B1) or 8 (before B2) past events would not meet any stated criterion. Those counts come from the study's own training-window diagnostics (3.3.5; `stageB_params.txt`).")
R("F4", "3.1.2", "(Appendix B, script 2)", "(`ch3_params.txt`, value-format check; Appendix A)")
R("F4", "3.1.2", "(Appendix B, script 1, section 2)", "(`ch3_out.txt`, section 2; Appendix A)")
R("F4", "3.1.2", "(Appendix B, script 1, section 5)", "(`ch3_out.txt`, section 5; Appendix A)")
R("F4", "3.1.3", "(Appendix B, script 1, section 7)", "(`ch3_out.txt`, section 7; Appendix A)")
R("F1", "3.1.2", "Default and sensitivity check: Appendix C.", "Default and sensitivity check: Appendix C, item 9.")
R("F14", "3.1.3", "The price moved smoothly across the split: ₱39.23 to ₱40.23 per kilogram from June 2022 to January 2023.",
  "The price moved smoothly across the split: it stayed between ₱39.23 and ₱40.23 per kilogram from June 2022 to January 2023.")
R("F10", "3.1.1", "accessed [date]; calculations by the researchers.\"",
  "accessed 9 December 2026; calculations by the researchers.\" The access date given is the download date.")
R("F9", "3.2.3", "*FIMD* (n.d., Sec. 1.2)", "*Flexible Imputation of Missing Data* (n.d., Sec. 1.2)")
R("F9", "3.2.7", "*FIMD* (n.d., Sec. 2.7)", "*Flexible Imputation of Missing Data* (n.d., Sec. 2.7)")
R("F1", "3.2.9", "(review point P2)", "(Supplementary File S9, review point P2)")
R("F1", "3.2.9", "(Supplementary File S10, S14)", "(Supplementary File S10, check S14)")
R("F7", "3.2.14", "357 − 278 − 2 = 79 province rows remain.", "357 − 238 − 38 − 2 = 79 province rows remain.")
R("F7", "3.2.14", "- 278 rows removed: 238 rows", "- 276 rows removed: 238 rows")
R("F1", "3.3.2", "See problem 1 in Section 0.3:", "See Supplementary File S11a, Section 0.3, problem 1:")
R("F1", "3.3-3.5", r"(?<!S11a, )\(Section 0\.3, problem", "(Supplementary File S11a, Section 0.3, problem", 4, regex=True)
R("F13", "3.3.5", "Two of the 5 events are the start of the episode that B1 continues.",
  "Two of the 5 events (August and September 2023) are the start of the 2023–24 surge that B1 continues.")
R("F3", "3.3.5", "  - The logistic-regression option stays conditional on D2.",
  "  - The logistic-regression option stays conditional on D2 (3.8.4). No ruling came; the default chosen before scoring is in Table 4.3.")
R("F3", "3.5.1 R6", "(open ruling) |", "(open ruling at freezing; default chosen before scoring: excluded, Table 4.3) |")
R("F3", "3.5.2", "R6 included or excluded (the adviser's ruling).", "R6 included or excluded (an open adviser ruling at freezing; default in Table 4.3).")
R("F3", "3.6.3", "### 3.6.3 Resampling and Intervals (conditional on D1)\n",
  "### 3.6.3 Resampling and Intervals (conditional on D1)\n\n*Status note (added after freezing).* D1 was a question left to the adviser at freezing: how to report intervals with only 12 months per block. The text below is as pre-registered. No ruling came; the default chosen before scoring is in Table 4.3.\n")
R("F3", "3.6.3", "- **If no ruling comes:** all options are reported side by side, each labelled (Appendix C).",
  "- **If no ruling comes:** all options are reported side by side, each labelled.")
R("F13", "3.6.4", "**Why only partly.** Simulating", "**Why a data-free simulation.** Simulating")
R("F1", "3.6.5", "| 3.6.3 Bootstrap | Scored months only (Stage C) | Not applicable before Stage C |",
  "| 3.6.3 Bootstrap | Scored months only (Chapter 4) | Not applicable before scoring |")
R("F14", "3.7.1", "| k-NN | k ∈ {15, 31, 61, 121} ×", "| k-NN | neighbours ∈ {15, 31, 61, 121} ×")
R("F14", "3.7.1", "k-means (k ∈ {3, 4, 5}, chosen by silhouette", "k-means (number of clusters *c* ∈ {3, 4, 5}, chosen by silhouette")
R("F3", "3.7.2", "- **Effect on data.** None yet. The pipeline ran end to end only on synthetic data (Section 6).",
  "- **Effect on data.** At freezing, none: the pipeline had run end to end only on synthetic data (3.12). The real-data results are in Chapter 4.")
R("F3", "3.8.4", "### 3.8.4 Task 2 (conditional on D2)\n",
  "### 3.8.4 Task 2 (conditional on D2)\n\n*Status note (added after freezing).* D2 was a question left to the adviser at freezing: whether to keep the Task 2 logistic regression. The text below is as pre-registered. No ruling came; the default chosen before scoring is in Table 4.3 (rules table main; logistic regression in Appendix 4A).\n")
R("F3", "3.8.4", "- **If no ruling comes:** the rules table is the main result, and the logistic regression goes in an appendix (Appendix C).",
  "- **If no ruling comes:** the rules table is the main result, and the logistic regression goes in an appendix.")
R("F3", "3.9", "Under action framing (c), which is still an open adviser ruling,",
  "Under action framing (c), which was an open adviser ruling at freezing (default (c) chosen before scoring; Table 4.3),")
R("F11", "3.9", "No code, dashboard or system is built.",
  "No code, dashboard or system is built. *(Note added after scoring: a static display of saved results was later made for the course defence. It runs no model and issues no forecast; see deviation 6 and Appendix F.)*")
R("F3", "3.11.3", "**Recommendation.** Keep them, labelled. Asking the adviser is optional, not blocking.",
  "**Recommendation.** Keep them, labelled. Asking the adviser is optional, not blocking. (Kept as the default; Table 4.3.)")
R("F10", "3.12", "only after nine checks passed (4.0.1):", "only after nine checks passed (4.0.1, Table 4.1):")
# references: letters re-assigned after uncited entries were dropped (build_refs.py)
R("F9", "citations", "DA, 2025f", "DA, 2025e", 4)
R("F9", "citations", "(Manila Bulletin, 2025a)", "(Manila Bulletin, 2025)")
R("F9", "citations", "University of the Philippines Law Center, n.d.-a", "University of the Philippines Law Center, n.d.")
R("F9", "citations", "(Inquirer, 2022", "(Philippine Daily Inquirer, 2022", 2)
R("F9", "citations", "Inquirer (2022, news", "Philippine Daily Inquirer (2022, news")

# ---- Stage G (critical review: every choice has a stated basis or is labelled; no result changed) ----
R("G1", "3.3.3", "  - When the model's scores tie at the list boundary, the tie is broken by a seeded random key.",
  "  - When the scores of the model or of a baseline tie at the list boundary, the tie is broken by a seeded random key (seed 20261210). The code draws the same key in every month, so tied provinces are always broken in the same order. For the \"predict no spike\" baseline, where all 79 scores tie, this makes the list the same 8 provinces in every month (3.8.2).")
R("G1", "3.8.2", "| Predict no spike | All provinces tied, so the list is a seeded random draw | **Degenerate under the relative target.** Expected precision = *s*. Kept as the random reference |",
  "| Predict no spike | All provinces tied, so the list is a seeded random draw | **Degenerate under the relative target.** Expected precision = *s*. Kept as the random reference. As coded, the same seeded key is used every month, so the draw is one fixed list of 8 provinces for the whole block (Tarlac, Dinagat Islands, Samar, Abra, Basilan, Cagayan, Nueva Vizcaya, Bukidnon; found when the code was re-read after scoring, 4.1). Its realised precision therefore depends on which 8 provinces that one draw picked |")
R("G2", "3.4.1", "Province identity is a researcher's choice to exclude.",
  "Province identity is a researcher's choice to exclude.\n\n**Choices in the feature table without a source [NO BASIS IN RRL; researcher's choices]:** three monthly lags (enough to cover a quarter, matching the 3-month change); the 3-month and 12-month changes; the price gap as a log ratio to the cross-province median; and month of year coded as sine and cosine, so that December and January are neighbours. Each is a standard encoding, but no opened source sets these values. Log-change features (3.3.1) are the only feature sensitivity check; other feature sets were not pre-registered, to avoid choosing features on results.")
R("G3", "3.6.1", "- **Evaluation blocks.** B1 runs from December 2023 to November 2024, and B2 from December 2025 to November 2026. Each block is scored once, after the pre-registration is frozen.",
  "- **Evaluation blocks.** B1 runs from December 2023 to November 2024, and B2 from December 2025 to November 2026. Each block is scored once, after the pre-registration is frozen. **Basis:** the block decisions in Chapter 1 (Supplementary File S4): two separate 12-month blocks, so that each covers every calendar month once and the two can be compared; held out in time, as Roberts et al. (2017) and Hyndman and Athanasopoulos (n.d., Sec. 5.10) require (2.9.1). The 12-month length and the gap year between the blocks are researcher's choices [NO BASIS IN RRL].")
R("G4", "3.6.2", "- **Effect on data.** Tuning uses only target months up to the window end, as asserted in `tune` and recorded in the smoke test.",
  "- **Why this rule [NO BASIS IN RRL for the tolerance or the order; researcher's choices].**\n  - The tolerance 1/*k* is the smallest step in monthly precision@*k* (one province in a list of *k*), so a smaller gap is below the resolution of a single month.\n  - The order of families runs from fewer to more settings that can be fitted to noise (logistic regression has one penalty; random forests have many trees and depths). This is a parsimony judgement, not a sourced ranking.\n  - Twelve folds: one per calendar month of the last window year, matching the 12-month evaluation blocks.\n  - The data-free check in 4.0.3 shows that, with 12 folds, the tolerance is wide relative to chance variation, so the rule usually falls back to the simplest family. This was known before scoring and is reported as such.\n- **Effect on data.** Tuning uses only target months up to the window end, as asserted in `tune` and recorded in the smoke test.")
R("G5", "3.6.3", "- The month is the resampling block. The pre-registered method is a month-block bootstrap of the mean monthly difference (model minus baseline): 2,000 resamples, 95% percentile interval, seed 20261210.",
  "- The month is the resampling block. The pre-registered method is a month-block bootstrap of the mean monthly difference (model minus baseline): 2,000 resamples, 95% percentile interval, seed 20261210.\n- **Basis.** Resampling whole months follows the dependence argument in 2.9.1 (Roberts et al., 2017) and the few-cluster warning in 2.9.3 (Cameron et al., 2008; abstract only). Fit: by analogy. The number of resamples (2,000), the percentile method and the 95% level are conventions [NO BASIS IN RRL; 1.6 for the level]. The interval is treated as approximate. A post-scoring diagnostic re-ran the same bootstrap with 50 seeds on the saved monthly rows (deviation 7; `stageG_bootstrap_seed_check.txt`): every pre-registered conclusion about whether an interval excludes zero was the same under all 50 seeds, except the secondary B2 comparison with the seasonal-naive rule (4.3).")
R("G6", "3.7.1", "That is 31 settings, tuned for each block and horizon by the folds in 3.6.2.",
  "That is 31 settings, tuned for each block and horizon by the folds in 3.6.2.\n\n**Basis of the grids [NO BASIS IN RRL for the values; researcher's choices].** The course gives the families (Course Guideline, Weeks 11–14) and scikit-learn describes searching a grid of candidates inside the training data (n.d.-d; 2.8.2). No opened source gives grid values. The values span one to two orders of magnitude around common starting points (C from 0.01 to 10; shallow to unrestricted trees; leaf sizes of 20 to 100 rows, against 456 positives in the B1 horizon-1 training rows (57 months × 8); neighbours from 15 to 121). Random forests use 300 trees and √features at each split. Because the grid is a choice, the best setting of every family is reported (4.6), so that no conclusion rests on one family's grid.")
R("G6", "3.7.1", "  - k-means (number of clusters *c* ∈ {3, 4, 5}, chosen by silhouette",
  "  - k-means (number of clusters *c* ∈ {3, 4, 5}, a researcher's choice of small numbers that can be described in a table; chosen by silhouette")
R("G7", "3.7.2", "Their extra flexibility is unlikely to help with about 57 training months per block.",
  "The researchers judged that their extra flexibility was unlikely to help with 57 training months in the B1 window; this was not tested.")
R("G8", "3.8.1", "- **Priority.** (1) Mean precision@*k* at the default *k*; (2) mean average precision; (3) mean precision across the *k* range.",
  "- **Priority.** (1) Mean precision@*k* at the default *k*; (2) mean average precision; (3) mean precision across the *k* range.\n- **Basis.** Precision at *k* and R-precision (Manning et al., 2008, Sec. 8.4; 2.7); PR-based summaries under imbalance, with a random baseline equal to the share of positives (Saito & Rehmsmeier, 2015; 2.9.2); lift and the business-unit translation follow the CRISP-DM Lecture. Average precision is computed with scikit-learn's `average_precision_score`, a step-wise summary of the precision–recall curve. Putting precision@*k* first is a researcher's choice tied to the decision: the DA acts on a list of fixed size (1.3).")
R("G9", "3.9", "  - It is fully re-tuned once a year, or earlier if its precision over the last 6 months falls below the seasonal-naive baseline over the same months (a trigger stated now).",
  "  - It is fully re-tuned once a year, or earlier if its precision over the last 6 months falls below the seasonal-naive baseline over the same months (a trigger stated now; the yearly cycle and the 6-month window are researcher's choices [NO BASIS IN RRL], set to match the 12-month blocks and to need at least half a year of evidence).")
R("G10", "3.2.9", "    - The flag rate of about 5.5% confirms that 3.5 works only as a screen here.",
  "    - The flag rate of about 5.5% is consistent with 3.5 working only as a screen here.")
R("G11", "1.6", "the month alone explains up to about half of the variation in whether a province crosses a cut-off (Supplementary File S4).",
  "the month alone explains up to about half of the variation in whether a province crosses a cut-off (Supplementary File S4; whole-file share of MoM variance explained by the month: 39.9%, 3.1.3).")
R("G12", "1.9 AP", "| Average precision (PR-AUC) | Area under the precision–recall curve, computed within each month; it summarises the whole ranking |",
  "| Average precision (PR-AUC) | A step-wise summary of the area under the precision–recall curve (scikit-learn's `average_precision_score`), computed within each month; it summarises the whole ranking |")

# ---- F10: number every table in Chapters 1-3; PSA attribution note under every data table ----
CAPS = [("| Stakeholder | Role (source) |", "Table 1.1. Stakeholders and what the output gives them"),
        ("| ID | Criterion | Basis |\n|---|---|---|\n| BSC1", "Table 1.2. Task 1 success criteria (province ranking, primary)"),
        ("| ID | Criterion | Basis |\n|---|---|---|\n| TSC1", "Table 1.3. Task 2 success criteria (national timing, supporting)"),
        ("| Term | Definition in this study |", "Table 1.4. Definition of terms"),
        ("| Kind | Code | Relevance to this study |", "Table 2.1. Kinds of leakage relevant to this study (Kapoor & Narayanan, 2023)"),
        ("| Level | Rows | How identified in the file |", "Table 3.1. Regular-milled rows by geographic level"),
        ("| Cells | Numeric | \".\" | \"..\" |", "Table 3.2. Cell codes in the file"),
        ("| Field | Type | Description | Missing in the 79-province panel |", "Table 3.3. Data dictionary"),
        ("| Dimension | Finding (computed) |", "Table 3.4. Data quality report"),
        ("| L | Months with trailing length ≥ L |", "Table 3.5. Subset sizes for the trailing-run exclusion check (whole panel)"),
        ("| Step | What it produces | Data window it uses |", "Table 3.6. Cleaning audit: data window of each step"),
        ("| Parameter | Where it came from | Were evaluation-block values seen", "Table 3.7. Order of decisions: cleaning parameters and earlier sightings"),
        ("| *k* | Months whose *k*-th largest change is > 0 |", "Table 3.8. Effect of *k* on the relative target (B1 window)"),
        ("| Feature | Definition | Last month used |", "Table 3.9. Features"),
        ("| Flag | Instrument and date", "Table 3.10. Regime flags"),
        ("| *k* | 6 months | 9 months | 12 months | 24 months |", "Table 3.11. 95th percentile of mean lift under chance (data-free simulation)"),
        ("| Step | Data window | Uses any month after the forecast date? |", "Table 3.12. Leakage audit for 3.3 to 3.6"),
        ("| Family | Settings tried", "Table 3.13. Models and hyperparameter grids"),
        ("| Baseline | Score | Note |", "Table 3.14. Baselines"),
        ("| Item | Default treatment | Covered by |", "Table 3.15. Agency-dependent items")]
for anchor, caption in CAPS:
    R("F10", "caption", anchor, f"**{caption}**\n\n{anchor}")
PSA_NOTE = ("*Note.* Source: Philippine Statistics Authority, OpenSTAT, table 2M4ARN01, latest update 1 December 2026, "
            "accessed 9 December 2026; calculations by the researchers.")
DATA_TABLES = ["3.1", "3.2", "3.3", "3.4", "3.5", "3.8"] + [f"4.{i}" for i in range(4, 16)] + ["4A.1"]
lines = body.split("\n")
out, pending = [], None
for i, l in enumerate(lines):
    m = re.match(r"^\*\*Table (\d+A?\.\d+)\. ", l)
    if m and m.group(1) in DATA_TABLES:
        pending = m.group(1)
    out.append(l)
    if pending and l.startswith("|") and (i + 1 == len(lines) or not lines[i + 1].startswith("|")):
        out += ["", PSA_NOTE]; pending = None
body = "\n".join(out)
R("F10", "Table 3.11", "| 37 | 0.041 | 0.033 | 0.029 | 0.020 |", "| 37 | 0.041 | 0.033 | 0.029 | 0.020 |\n\n*Note.* Data-free simulation (random rankings of 79 provinces); no PSA data used.")
assert body.count(PSA_NOTE) == len(DATA_TABLES), body.count(PSA_NOTE)
# ---- Stage J (11 Dec 2026): researcher inputs and source re-checks for Chapters 2-3; wording only ----
R("J2", "2.2.2 DC 03", "DC No. 03, s. 2025, declared the emergency (DA, 2025a). The clause on its duration is still [VERIFY].",
  "DC No. 03, s. 2025, declared the emergency. Its Section 2 keeps it in force until lifted or withdrawn by the Secretary (DA, 2025a, Sec. 2), and DC No. 04 keeps its release guidelines in force until the declaration is formally lifted (DA, 2025d, Sec. I.D).")
R("J2", "Table 3.10 R3", "| R3 | DC 03 emergency, 3 February 2025 (no lifting found [VERIFY]) | From March 2025 |",
  "| R3 | DC 03 emergency, 3 February 2025; in force until lifted (DA, 2025a, Sec. 2); no lifting circular in the National Administrative Register as of 11 December 2026 | From March 2025 |")
R("J3", "Table 3.10 R4",
  "| R4 | EO 93 import suspension (signed 29 August 2025; 1 September to 30 October 2025), extended by EO 102 to 31 December 2025 (reported 4 November 2025 [VERIFY]) | September, October and December 2025. Off in November 2025, because the extension was not yet public on that forecast date |",
  "| R4 | EO 93 import suspension (signed 29 August 2025; 1 September to 30 October 2025), extended by EO 102 (signed 30 October 2025, effective on publication; Office of the President, 2025c) to 31 December 2025. The publication date is not shown; the first press report is dated 4 November 2025 | September, October and December 2025. Off in November 2025: the frozen table treated the extension as public only from the press report, after the 3 November forecast date. Under the signing-date fallback stated above, R4 would also be on in November 2025. This affects the B2 training rows for that one month; the design is frozen and was not re-run |")
R("J18", "Table 3.10 R5",
  "| R5 | EO 105 flexible tariff mechanism, signed 7 November 2025, adjustments from 1 January 2026 | From January 2026 |",
  "| R5 | EO 105 flexible tariff mechanism, signed 7 November 2025, adjustments from 1 January 2026 | From January 2026. It starts at the date from which the mechanism could change any duty, not the first forecast date after signing, because the duty stayed at 15% until the end of 2025 (Office of the President, 2025b). This is a researcher's choice, as frozen in the code |")
R("J4", "3.1.1 licence",
  "The Terms of Use apply the Creative Commons Attribution 4.0 licence \"unless otherwise stated\" (PSA, n.d.-c) [VERIFY that no table-level exception applies].",
  "The Terms of Use apply the Creative Commons Attribution 4.0 licence \"unless otherwise stated\" (PSA, n.d.-c). The table's Metadata tab, checked on 11 December 2026, shows the Open Data licence badge and no table-level exception (PSA, 2026).")
R("J4", "3.10 licence",
  "They are used under CC BY 4.0 via the OpenSTAT Terms of Use [VERIFY that no table-level exception applies], with the attribution line in 3.1.1.",
  "They are used under CC BY 4.0 via the OpenSTAT Terms of Use; the table's metadata show no table-level exception (checked 11 December 2026), and the attribution line is in 3.1.1.")
R("J19", "2.2.1 Briones",
  "Briones does not assess how well the NFA stabilised prices. The paper recommends that large buffer-stock releases be considered if retail and wholesale margins show persistent rents.",
  "Briones does not assess how well the NFA stabilised prices. The paper suggests that, if wholesale and retail pricing show persistently high rents, government intervention may be warranted, which may include large releases from the buffer stock.")
R("J19", "2.2.1 Yao", "- Releases lowered retail prices in only five regions.",
  "- Releases were associated with significantly lower average retail prices in five regions.")
R("J19", "2.3.1 FAO window",
  "- Each rate is standardised against the weighted mean and standard deviation of the same calendar month in past years.",
  "- Each rate is standardised against the weighted mean and standard deviation of the same calendar month over a window of the year analysed and the four preceding years.")
R("J19", "2.3.1 FAO guide",
  "- FAO states that the indicator is a guide only. It should not be the sole basis for judging prices, and it does not separate the effect of local policies.",
  "- FAO states that the indicator is a guide only. It should not be the sole basis for judging prices, and it cannot by itself show whether high prices are due to local policies.")
R("J19", "2.3.3 Yao farmgate", "Farmgate prices bottom out in September and October, during the main harvest.",
  "Farmgate prices are lowest in September and October in 11 of the 13 regions, during the main harvest.")
R("J19", "2.7 Kleinberg", " They do not discuss selective labels.", "")
R("J19", "2.11 FAO", "- FAO (2024) states that its anomaly indicator should not be the sole basis for judging prices, and that local policies affect prices in ways it does not separate.",
  "- FAO (2024) states that its anomaly indicator should not be the sole basis for judging prices, and that it cannot by itself show whether high prices are due to local policies.")
R("J19", "2.11 WFP", "- WFP (2014) notes that the link between ALPS and food security is illustrated, not statistically established.",
  "- WFP (2014) illustrates the link between ALPS and food security crises with a proxy (WFP emergency operations) and suggests further correlation analysis.")
R("J19", "2.11 risk 2", "2. Releases at harvest time can depress farmgate prices. This was the reason given for EO 93 in Chapter 1.",
  "2. Extra supply at harvest time can depress farmgate prices. Protecting farmers from such pressure from imported rice was the reason given for EO 93 and its extension, EO 102 (Chapter 1). That NFA releases could have the same effect is this study's inference.")
R("J19", "2.12 gap", "- ties the list size to a documented allocation decision, here the beneficiary areas under DC 04 and DC 07.",
  "- relates the list size to a documented allocation decision, here the beneficiary areas under DC 04 and DC 07, while treating the headline size of 8 as a research setting.")
R("J5", "2.5.1 carry-forward", "- processed food: carry the last price forward only if the item is missing for less than one month;",
  "- processed food: carry the last price forward only if the item is missing within one month;")
R("J5", "2.5.5 carry-forward", "The PSA's own rules allow carry-forward only for less than one month for processed food,",
  "The PSA's own rules allow carry-forward for processed food only if the item is missing within one month,")
R("J9", "3.9 note", "It runs no model and issues no forecast; see deviation 6 and Appendix F.)*",
  "It runs no model and issues no forecast; see deviation 6 and Appendix F. Separately, one nonbinding demonstration ranking for December 2026 was produced with frozen settings; it is not deployment and is not evaluated; see deviation 8 and S18.)*")
# ---- Stage K (11 Dec 2026): final supportable corrections; wording only; no flag, result or conclusion changes ----
R("K1", "Table 3.10 R4",
  "The publication date is not shown; the first press report is dated 4 November 2025 | September, October and December 2025. Off in November 2025: the frozen table treated the extension as public only from the press report, after the 3 November forecast date. Under the signing-date fallback stated above, R4 would also be on in November 2025. This affects the B2 training rows for that one month; the design is frozen and was not re-run |",
  "Publication in the Official Gazette on 4 November 2025 is reported by the Philippine Daily Inquirer (2025), not checked against the Gazette | September, October and December 2025. Off in November 2025: with the reported publication date (after the 3 November forecast date), the first forecast date after publication is 1 December 2025, so the frozen flag follows the rule above. Only the signing-date fallback would turn R4 on in November; it is not needed because a reported date exists. No flag was changed and nothing was re-run |")
R("K1", "3.5.1 rule", "Where the publication date is unconfirmed, the signing date is used [VERIFY].",
  "Where no publication date is found, the signing date is used; where only a press report gives the publication date, that reported date is used and labelled as reported (R4). Publication dates not checked against the Official Gazette are listed in Appendix C, item 4 [VERIFY].")
R("K3", "3.8.2 DC 07", "and *k* = 37 (with mappings [VERIFY]).", "and *k* = 37 (with the researchers' mapping in Appendix G, which is not an agency clarification).")
R("K3", "4.4 DC 07 reasons", "The province mapping for *k* = 37 is [VERIFY].", "The province mapping for *k* = 37 is the researchers' interpretation (Appendix G), not an agency clarification.")
R("K5", "2.x Santos", "Santos (2024)", "Santos et al. (2024)", 3)
R("K5", "2.5.3 FIMD", "(*Flexible imputation of missing data*, n.d., Sec. 1.2)", "(van Buuren, 2018, Sec. 1.2)")
R("K5", "3.2 FIMD", "*Flexible Imputation of Missing Data* (n.d., Sec. 2.7)", "van Buuren (2018, Sec. 2.7)")
R("K5", "2.10 Eustacio", "Eustacio et al. (n.d.)", "Eustacio et al. (2020)")
# ---- Stage K2 (11 Dec 2026): IMF chapter checked against the 2020 Manual chapter PDF supplied by the group ----
R("K9", "2.4 IMF principles", "(IMF, n.d., \"Temporarily missing price observations\"):", "(IMF, 2020, paras. 6.34–6.36 and 6.61):")
R("K9", "2.5.3 IMF return", "and it warns that this always needs checking against the real price when it returns (IMF, n.d.).",
  "and, when the item returns, its actual price is compared with the imputed one to measure the change (IMF, 2020, paras. 6.7 and 6.41).")
R("K9", "2.5.5 IMF carry-forward",
  "The CPI Manual chapter states that carrying a price forward is acceptable only for a very limited number of periods (IMF, n.d.). It biases measured change toward zero, and when a real price is recorded again, a large compensating step change is likely. The chapter's worked example shows exactly this pattern: a flat run, then a jump.",
  "The CPI Manual chapter states that carrying the last observed price forward should be avoided and is acceptable only for fixed or regulated prices (IMF, 2020, para. 6.61). It biases measured change toward zero, and when the price is recorded again, a large compensating step change is likely. The chapter's worked example (Table 6.3) shows this pattern: a flat run, then a jump.")
R("K9", "2.4 and 3.2 IMF citations", "IMF, n.d.", "IMF, 2020", 4)
# ---- Stage K3 (11 Dec 2026): group's decisions (Yao cited as the 2005 staff paper) and re-checks of EO 39, EO 118, the P53 SRP ----
R("K13", "Yao year (in-text)", "Yao et al. (2007)", "Yao et al. (2005)", 5)
R("K13", "Yao year (parenthetical)", "Yao et al., 2007", "Yao et al., 2005", 2)
R("K13", "2.2.1 Yao national level", "- National-level releases did not significantly lower average retail prices.",
  "- At the national level, NFA rice sales showed no significant correlation with retail prices.")
R("K14", "Table 3.10 R1", "| R1 | EO 39 price ceiling, signed 31 August 2023; lifted by EO 42, 4 October 2023 | September and October 2023 [publication date: VERIFY] |",
  "| R1 | EO 39 price ceiling, signed 31 August 2023, effective on publication in national newspapers; reported effective 5 September 2023 (Philippine Daily Inquirer, 2023); lifted by EO 42, 4 October 2023 | September and October 2023. The publication date itself was not found [VERIFY]. If publication fell on or after the 1 September 2023 forecast date, as the reported effective date suggests, the rule would put R1 on only in October 2023; the frozen table follows the signing-date fallback. No flag was changed; the one-month flag shift (4.9) tests a later start |")
R("K15", "Table 3.10 R6", "| R6 | EO 118 ceiling, 13 May 2026, 30 days [end: VERIFY] |",
  "| R6 | EO 118 ceiling, 13 May 2026, 30 days; reported to have expired on 13 June 2026 without extension (Philstar.com, 2026) |")
R("K16", "1.1 P53 SRP", "The DA was also reported to be setting a suggested retail price of ₱53 per kilogram for local rice; the issuance has not been found [VERIFY] (GMA News, 2026b).",
  "The DA was also reported to be setting a suggested retail price of ₱53 per kilogram for local rice (GMA News, 2026b). No issuance setting it was found in a search on 11 December 2026, which found only reports of the proposal [VERIFY]. It is not used in any flag.")
R("K15", "1.1 EO 118 end", "subject to NPCC review every 15 days (Office of the President, 2026b).",
  "subject to NPCC review every 15 days (Office of the President, 2026b). The DA spokesperson was reported as saying that it expired on 13 June 2026 without an extension (Philstar.com, 2026).")
# ---- Stage L (11 Dec 2026): whole-paper review; wording only ----
R("L2", "5.4 limitation 8", "Scores rank; they are not risks.",
  "Scores order provinces by relative risk; they are not calibrated probabilities.")
# ---- Stage M (11 Dec 2026): freeze check; in-text call-outs for tables not referred to by number (APA 7), one source wording fix ----
for _t, _old, _new in json.load(open(os.path.join(CH, "scripts/stageM_table_callouts.json"), encoding="utf-8")):
    R("M1", "Table " + _t + " call-out", _old, _new)
R("M2", "2.10 Duyapat series", "forecast the national wholesale price of regular-milled rice", "forecast the Philippine wholesale price of regular-milled rice (the abstract does not say whether the series is national)")
open(os.path.join(CH, "paper_parts/body.md"), "w", encoding="utf-8").write(body)
body = body.replace("(Office of the President, 2025)", "(Office of the President, 2025a)")
body = body.replace("[VERIFY with PSA PSD]", "[VERIFY; no agency reply assumed]")
front = open(os.path.join(CH, "paper_parts/front.md"), encoding="utf-8").read()
refs = open(os.path.join(CH, "paper_parts/references.md"), encoding="utf-8").read().replace("# REFERENCES\n", "# REFERENCES\n\nIn-text abbreviations: DA = Department of Agriculture; PSA = Philippine Statistics Authority; IMF = International Monetary Fund; FAO = Food and Agriculture Organization of the United Nations; WFP = World Food Programme; NIST = National Institute of Standards and Technology. Course Guideline and CRISP-DM Lecture = Polytechnic University of the Philippines (n.d.).\n", 1)
apps = open(os.path.join(CH, "paper_parts/appendices.md"), encoding="utf-8").read()
open(os.path.join(CH, "14_full_paper.md"), "w", encoding="utf-8").write(front + "\n---\n\n" + body + "\n\n---\n\n" + refs + "\n---\n\n" + apps)
json.dump(flog + [], open(LOG, "w"), indent=1, ensure_ascii=False)
print("body lines:", body.count("\n"))
