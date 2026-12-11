"""Stage F (adviser findings F1-F14): text fixes to paper_parts/ch1_final.md, front.md and appendices.md.
Text only; no number computed or changed except where a check against a saved output is cited in the log.
Each replacement must match the stated number of times. Changes are appended to _fstage_log.json."""
import json, os, sys
CH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(CH, "_fstage_log.json")
log = json.load(open(LOG)) if os.path.exists(LOG) else []
files = {k: os.path.join(CH, "paper_parts", k) for k in ("ch1_final.md", "front.md", "appendices.md")}
txt = {k: open(p, encoding="utf-8").read() for k, p in files.items()}
if "Appendix F." in txt["appendices.md"]:
    sys.exit("already applied")

def R(fid, f, where, old, new, n=1):
    c = txt[f].count(old)
    assert c == n, (fid, f, where, c, old[:70])
    txt[f] = txt[f].replace(old, new)
    log.append({"id": fid, "file": f, "where": where, "before": old, "after": new})

# ---------------- Chapter 1 ----------------
c = "ch1_final.md"
R("F13", c, "1.7 limitation 2", "2. **Episodes dominate the blocks.** B2 is largely the December 2025 – April 2026 surge.",
  "2. **Surges dominate the blocks.** B2 includes the December 2025 – April 2026 surge.")
R("F13", c, "1.7 limitation 8", "the start of the 2023–24 episode that B1 continues. B1 tests ranking *during* an episode; B2 includes the *start* of a new one.",
  "the start of the 2023–24 surge that B1 continues. B1 tests ranking *during* a surge; B2 includes the *start* of a new one.")
R("F11", c, "1.7 out of scope", "- A deployed system or dashboard. Deployment is described in words only (3.9).",
  "- A deployed system. Deployment is described in words only (3.9). A static display of saved results was prepared for the course defence after scoring (Appendix F); it runs no model and issues no forecast.")
R("F13", c, "1.9 terms", "| Task 1 / Task 2 |",
  "| Surge (informal) | A period of several months in which most provinces' prices rose, such as August 2023 to January 2024 or December 2025 to April 2026. When broad-rise months are counted, the paper counts runs of consecutive broad-rise months (5.2), not surges |\n"
  "| Run | Used in two senses, always qualified: a *run of identical prices* (consecutive months with the same printed price; 3.2.8) and a *run of broad-rise months* (consecutive broad-rise months; 5.2) |\n"
  "| Task 1 / Task 2 |")

# ---------------- Front matter ----------------
f = "front.md"
R("F8", f, "abstract B1", "A \"same as last month\" rule scored 0.198 and a random list 0.083.",
  "A \"same as last month\" rule scored 0.198 and the realised random list 0.083 (expected 0.101).")
R("F8", f, "abstract AP", "- The full monthly ranking (average precision) was reliably better than every baseline in both blocks.",
  "- Judged by average precision over the whole 79-province ranking, not by the top-8 list, the model was reliably better than every baseline in both blocks (every month-block interval above zero).")
R("F8", f, "abstract integrity", "**Conclusion and integrity note.** The ranking should not be used as an automatic release rule; further evaluation on later data is warranted. Scoring followed the researchers' own pre-specified checks rather than the written group approval that the pre-registration required (deviation 1).",
  "**Conclusion.** The ranking should not be used as an automatic release rule; further evaluation on later data is warranted.\n\n"
  "**Integrity note.** The pre-registration required a written group approval before scoring. That approval was not given. Scoring ran after the researchers' own Gate B checks passed (deviation 1, 4.11.1). Some evaluation-period values had also been seen before the design was frozen; they are disclosed in 3.11.2 and 4.11.")
R("F12", f, "About: source of numbers",
  "- **Source of every number.** Every number in Chapters 3–5 comes from a saved script output in `scripts/outputs/`. Outputs were reproduced byte for byte in a fresh copy of the folder (`final_reproduction.txt`).",
  "- **Source of every number.** Every result number in Chapters 3–5 comes from a saved script output in `scripts/outputs/` (Appendix A). Facts in Chapters 1–2 come from the cited sources or from the data profile in Supplementary Files S2–S4.\n"
  "- **Reproduction.** The Chapter 4 outputs were re-run once in a fresh copy of the folder. Every output matched byte for byte, except four lines that record run time (`final_reproduction.txt`). The Chapter 3 design-parameter output was re-run byte-identical at Gate B (check G5, Table 4.1).")

# ---------------- Appendices ----------------
a = "appendices.md"
R("F12", a, "Appendix A rows", "| Data description and cleaning (3.1–3.2) |",
  "| Chapter 1 data profile and diagnostics (Supplementary Files S2–S4) | `profile_regular_milled.py`, `profile_quality_checks.py`, `xlsx_footnotes.py`, `diagnostics_2023_2026.py`, `feasibility_q1q3.py` | Printed into Supplementary Files S2–S4 (no separate output file) |\n"
  "| Data description and cleaning (3.1–3.2) |")
R("F12", a, "Appendix A rows", "| Design parameters, training windows only (3.3–3.6) | `stageB_params.py` | `stageB_params.txt` |",
  "| Design parameters, training windows only (3.3–3.6) | `stageB_params.py` | `stageB_params.txt` |\n"
  "| Independent re-derivation of Stage A numbers (S11a, Section 0.1) | `stageB_s1_rederive.py` | `stageB_s1_rederive.txt` |")
R("F12", a, "Appendix A rows", "| Paper assembly (text only) | `build_paper.py`, `build_refs.py` | `14_full_paper.md` |",
  "| Paper assembly (text only) | `build_paper.py`, `build_refs.py`, `stageF_fix_13.py`, `stageF_fix_parts.py` | `14_full_paper.md` |\n"
  "| Results display for the defence (presentation of saved results only; Appendix F) | `build_results_display.py` | `results_display/results_display.html` |")
R("F12", a, "Appendix A hashes", "- the Stage C files: Supplementary File S13, appendix;",
  "- the Stage C files: the table below (copied from Supplementary File S13 and checked against the files on disk on 10 December 2026: 10 of 10 match);")
R("F12", a, "Appendix A hashes", "- the future-block plan: `16_future_block_plan.md` and `.sha256`.",
  "- the future-block plan: `16_future_block_plan.md` and `.sha256`.\n\n"
  "All hashes recorded in `12_prereg_frozen.md` (12 files), `12b_prereg_amendment.md` (6 files), `16_future_block_plan.md` (4 files) and the table below were re-checked against the files on disk during the final review; every one matched.\n\n"
  "**Table A.1. SHA-256 of the scoring-stage files**\n\n"
  "| File | SHA-256 |\n|---|---|\n"
  "| `12b_prereg_amendment.md` | aef8c65715b349ad3b633527ec935733d8658c8d11fe54eb264f76349f5931f4 |\n"
  "| `scripts/stageC_run.py` | 2441d58e050912ba61792c62344eed0c7fe383f6693acdb748e52e6957ce8b1e |\n"
  "| `scripts/stageC0_gate.py` | df82f3b12260bc632860e7cda576f8f52dbb26d5e5a6bc83f9bcbfb9793c09b5 |\n"
  "| `scripts/stageC4_derived.py` | 5aed9c01a25ab444e92afc673f6a49511fe7c5fbf18688fdfa4b0b5dcf6b18a9 |\n"
  "| `outputs/stageC0_gate.txt` | a810d787d9fe736efd1587533c1b120789a75b712fdfcf1fac5bb153bf9bec22 |\n"
  "| `outputs/stageC1_tuning.txt` | 828777c64e78952d91fefadb6429d39028cf81600a5cb45d111aa6a39afe1789 |\n"
  "| `outputs/stageC1_selection.json` | 019017784bae782c6cf29f186ee3088b7ef82b77e07986e1710a6f1ce0e1f045 |\n"
  "| `outputs/stageC2_scoring.txt` | 487f0462e00a0dbbf322c775b94322fdbcdc4f7d5b94a381b46a6151cefddea1 |\n"
  "| `outputs/stageC3_sensitivity.txt` | 3e6097344d82439f62471db4d2cdbe50474f7bcd54fd94770e9f2b982df3d29b |\n"
  "| `outputs/stageC4_derived.txt` | 2778f1a91f62563dfe23e3d7fececdc050deaab27f9dae9b374b72343df6069c |")
R("F12", a, "Appendix B", "| S13 `13_chapter4_5.md` | Chapters 4–5 working file with hashes |",
  "| S13 `13_chapter4_5.md` | Chapters 4–5 working file with hashes |\n| S14 `14_full_paper.md` | This paper, as assembled |")
R("F12", a, "Appendix B", "| S16 `16_future_block_plan.md` | Frozen plan for scoring December 2026 – November 2027 |",
  "| S16 `16_future_block_plan.md` | Frozen plan for scoring December 2026 – November 2027 |\n"
  "| S17 `17_issue_register.md` | Review of the assembled paper (adviser findings F1–F14): each finding, the decision, the fix and its check |")
R("F9", a, "Appendix C item 12", "*FIMD* author", "*Flexible Imputation of Missing Data* author")
R("F9", a, "Appendix C item 13", "DA (2025f) URL", "DA (2025e) URL")
R("F7", a, "Appendix D numbers", "| Every number in Chapters 3–5 traced to a saved output | Done: 176 of 176 decimals in Chapters 4–5 found in outputs; counts and triples checked (4.11.3) |",
  "| Every number traced to a saved output or source | Done: 176 of 176 decimals in Chapters 4–5 found in outputs; counts and triples checked (4.11.3). Chapters 1–3 re-audited at the final review (Supplementary File S17): one arithmetic slip corrected (3.2.14) and one count brought into line with 3.3.5 (2.9.5); no result changed |")
R("F12", a, "Appendix D reproduction", "| Outputs reproduce byte for byte in a fresh copy | Done (`final_reproduction.txt`; only runtime lines differ) |",
  "| Chapter 4 outputs reproduce byte for byte in a fresh copy | Done (`final_reproduction.txt`; only the four run-time lines differ). Chapter 3 parameter output re-run byte-identical at Gate B (G5) |")
R("F11", a, "Appendix D deviations", "| Deviations logged with old and new results | Done: 5 deviations (4.11.1) |",
  "| Deviations logged with old and new results | Done: 6 deviations (4.11.1) |")
R("F10", a, "Appendix D defaults", "| Open rulings decided as labelled defaults | Done (Table 4.0) |", "| Open rulings decided as labelled defaults | Done (Table 4.3) |")
R("F11", a, "Appendix D", "| Course models only; no ARIMA; no dashboard built | Done |",
  "| Course models only; no ARIMA; nothing deployed | Done. A static display of saved results was made for the defence (Appendix F; deviation 6) |")
R("F10", a, "Appendix D attribution",
  "| PSA attribution line on tables that use the data | **To do when formatting**: add \"Source: Philippine Statistics Authority, OpenSTAT, table 2M4ARN01, latest update 1 December 2026, accessed 9 December 2026; calculations by the researchers.\" under each data table and figure |",
  "| PSA attribution line on tables and figures that use the data | Done: a *Note* with the attribution line sits under every such table (Chapters 3 and 4, Appendix 4A) and on the results display (Appendix F). 9 December 2026 is the download date |\n"
  "| Tables numbered in order, every reference resolves | Done: Tables 1.1–1.4, 2.1, 3.1–3.15, 4.1–4.19, 4A.1, A.1 (checked by script; Supplementary File S17) |\n"
  "| Cross-references point to sections of this paper or to a named supplementary file | Done (Supplementary File S17, F1) |")
txt[a] = txt[a].rstrip("\n") + "\n\n" + """## Appendix F. Results Display for the Defence (presentation of saved results only)

The course guideline lists dashboard development in Week 17 and a dashboard at the defence in Week 18. The researchers therefore made one static page, `results_display/results_display.html`, built by `build_results_display.py`.

- **What it shows.** Month-by-month precision@8 of the model and the baselines in each block (from `stageC2_months_B1_h1.csv` and `stageC2_months_B2_h1.csv`); the *k* curve (from `stageC2_kcurve_B1_h1.csv` and `stageC2_kcurve_B2_h1.csv`); and the provinces ranked by how often the list missed them (from `stageC2_errors_by_province_*_primary_h1.csv`).
- **What it does not do.** It fits no model, computes no new metric beyond counting and averaging the saved rows, and issues no forecast or province list for any future month. It is not a deployed system, and it changes nothing in Chapters 4 and 5. Each value on it can be found in the saved output it names.
- **Labels on the page.** "Presentation of saved results; not a deployed system", the BSC2 and DSC3 verdicts, the approval deviation, and the PSA attribution line.
- **Logged as** deviation 6 (4.11.1), because 3.9 had pre-registered that no dashboard would be built.
"""
for k, p in files.items():
    open(p, "w", encoding="utf-8").write(txt[k])
json.dump(log, open(LOG, "w"), indent=1, ensure_ascii=False)
print("parts updated;", len(log), "log entries")
