"""Stage F (adviser findings F1-F14): text fixes to the Chapters 4-5 working file 13_chapter4_5.md.
Text only. No number is computed and no result is changed. Each replacement must match exactly the
stated number of times, otherwise the script stops. Every change is appended to _fstage_log.json."""
import json, os, re, sys
CH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(CH, "13_chapter4_5.md")
LOG = os.path.join(CH, "_fstage_log.json")
t = open(P, encoding="utf-8").read()
if "Table 4.19." in t:
    sys.exit("already applied")
log = json.load(open(LOG)) if os.path.exists(LOG) else []

def R(fid, where, old, new, n=1):
    global t
    c = t.count(old)
    assert c == n, (fid, where, c, old[:80])
    t = t.replace(old, new)
    log.append({"id": fid, "file": "13", "where": where, "before": old, "after": new})

# ---- F10: renumber every Chapter 4 table in order of appearance (one pass, no chaining) ----
caps = {
    "**Table 4.0. Defaults for the open adviser rulings**": "**Table 4.3. Defaults for the open adviser rulings**",
    "**Table 4.1. Best setting per family": "**Table 4.4. Best setting per family",
    "**Table 4.2. Headline results, per block**": "**Table 4.5. Headline results, per block**",
    "**Table 4.3. Difference from each baseline": "**Table 4.6. Difference from each baseline",
    "**Table 4.3b. The random reference shown both ways": "**Table 4.8. The random reference shown both ways",
    "**Table 4.4. Precision at selected *k*": "**Table 4.9. Precision at selected *k*",
    "**Table 4.5. Main Task 2 result": "**Table 4.13. Main Task 2 result",
}
refs = {  # in-text references, old -> new (applied with a single regex pass)
    "Table 4.0": "Table 4.3", "Tables 4.3 and 4.5": "Tables 4.6 and 4.10", "Table 4.9": "Table 4.14",
    "from Table 4.2": "from Table 4.5", "| Table 4.4 | Table 4.4 |": "| Table 4.9 | Table 4.9 |",
    "(Table 4.0; 4.3b; 4.4; 4.5)": "(Table 4.3; Table 4.8; 4.4; 4.5)",
}
ph = {}
for i, (o, n) in enumerate(caps.items()):
    assert t.count(o) == 1, o
    ph[f"\x00{i}\x00"] = n
    t = t.replace(o, f"\x00{i}\x00")
pat = re.compile("|".join(re.escape(k) for k in sorted(refs, key=len, reverse=True)))
t = pat.sub(lambda m: refs[m.group(0)], t)
for k, v in ph.items():
    t = t.replace(k, v)
log.append({"id": "F10-renumber", "file": "13", "where": "Chapter 4 table captions and references",
            "before": "Tables 4.0, 4.1, 4.2, 4.3, 4.3b, 4.4, 4.5 numbered; 12 tables unnumbered; 'Table 4.9' and 'Tables 4.3 and 4.5' pointed to the wrong tables",
            "after": "All Chapter 4 tables numbered 4.1-4.19 in order of appearance, Appendix 4A table numbered 4A.1; references updated"})

def cap(fid, anchor, caption, n=1):
    R(fid, "caption", anchor, caption + "\n\n" + anchor, n)

cap("F10", "| ID | Condition | Result |", "**Table 4.1. Gate B checks before scoring**")
cap("F10", "| Source | What it says | How it is used here |", "**Table 4.2. Course sources for the structure of Chapters 4 and 5**")
cap("F10", "| Block | Evaluable months | Mean lift vs null 95th pct (0.055) |", "**Table 4.7. Feasibility rule DSC3, per block**")
cap("F10", "| | B1, h2 | B2, h2 |", "**Table 4.10. Horizon 2 results (sensitivity item 2)**")
cap("F10", "| Family | B1, h1 | B2, h1 | B1, h2 | B2, h2 |", "**Table 4.11. Precision@8 of the best setting of each family (test blocks; secondary)**")
cap("F10", "| | B1 | B2 |\n|---|---|---|\n| Positives caught", "**Table 4.12. Errors by province, horizon 1, *k* = 8**")
cap("F10", "| # | Check | B1 | B2 |", "**Table 4.14. Pre-registered sensitivity checks (model / same as last month / seasonal / random)**")
cap("F10", "| Criterion | B1 | B2 | Note |", "**Table 4.15. Success-criteria scorecard**")
cap("F10", "| # | Date | What | Why | Old vs new result |", "**Table 4.16. Deviations from the pre-registration**")
cap("F10", "| Item (source) | Status |", "**Table 4.17. Status of every pre-registered item**")
cap("F10", "| # | Section | Before (abridged) | After (abridged) |", "**Table 4.18. Text corrections from the line-by-line audit**")
cap("F10", "| View | Verdict | Reason, from the outputs |", "**Table 4.19. The adviser's points V1–V8 and the researchers' verdicts**")
cap("F10", "| Block, horizon | Threshold = training base rate", "**Table 4A.1. Exploratory Task 2 logistic regression (hits / misses / false alarms)**")

# ---- F6: deviations sentence and section order ----
R("F6", "4.11.1", "There were no other deviations. No bug was found after scoring, and nothing was re-run (V3).",
  "There were no other deviations. No bug was found after scoring. The only re-run after scoring was the reproduction check in deviation 5, which used the same code, seeds and data and changed no output except the lines that record run time.")
i3 = t.index("### 4.11.3 Text Corrections"); i2 = t.index("### 4.11.2 Status of Every"); i4 = t.index("## 4.12 Review")
assert i3 < i2 < i4
t = t[:i3] + t[i2:i4].rstrip("\n") + "\n\n" + t[i3:i2].rstrip("\n") + "\n\n" + t[i4:]
log.append({"id": "F6-order", "file": "13", "where": "4.11", "before": "4.11.3 printed before 4.11.2", "after": "4.11.2 (status) now precedes 4.11.3 (text corrections)"})
R("F6", "4.11.3 intro", "Every decimal result in this file (176 values)", "Every decimal result in Chapters 4 and 5 (176 values)")
R("F13", "4.11.3 intro", "Full before-and-after text is in `15_audit_log.md`.",
  "Full before-and-after text is in `15_audit_log.md`. A later review of the assembled paper (adviser findings F1–F14) made further text corrections, listed with reasons in Supplementary File S17 (`17_issue_register.md`); none changed a result number.")

# ---- F5: explain V1-V8 at first use; plain wording elsewhere ----
R("F5", "4.1", "- **Open rulings decided as defaults.**",
  "- **The adviser's points V1–V8.** Before scoring, the adviser gave eight points of advice on how to score and report the results. They are labelled V1 to V8, listed in full in Table 4.19 (4.12), and answered there. Where the text cites one (for example, \"adviser's point V2\"), it refers to that table.\n- **Open rulings decided as defaults.**")
R("F5", "4.2", "That supports V2: 12 validation months cannot rank the families.", "That supports the adviser's point V2 (Table 4.19): 12 validation months cannot rank the families.")
R("F5", "4.3", "mixes two different kinds of period (V5),", "mixes two different kinds of period (adviser's point V5),")
R("F5", "4.6", "which supports V2.", "which supports the adviser's point V2.")
R("F5", "4.7 heading", "## 4.7 Errors by Province and by Cluster (V7; ethics, 3.10 item 3)", "## 4.7 Errors by Province and by Cluster (adviser's point V7; ethics, 3.10 item 3)")
R("F5", "4.12 heading", "## 4.12 Review of the Adviser's Suggestions (V1–V8)\n",
  "## 4.12 Review of the Adviser's Points (V1–V8)\n\nBefore scoring, the adviser made eight points (V1–V8) about scoring and reporting. Each is summarised in the first column of Table 4.19 and tested against the saved outputs.\n")
R("F5", "5.4 heading", "## 5.4 Limitations (V5 and those found in Stage C)", "## 5.4 Limitations")
R("F5", "5.5", "as a proposal only (V8: nothing was built):", "as a proposal only (nothing was deployed; adviser's point V8):")

# ---- F10: horizon-2 reporting rule pointed at the wrong table ----
R("F10", "4.5 reporting rule", "Horizon 2 appears only in this section, in Table 4.14 and in DSC4.",
  "Elsewhere, horizon 2 appears only as secondary lines or columns in 4.4 (smallest margins), Table 4.11, Table 4.14 and the DSC4 row of Table 4.15.")
R("F13", "4.0.5 table", "| File 04 | General question", "| Supplementary File S4 | General question")

# ---- F3 / F13: statements true only of an earlier draft ----
R("F3", "5.5 rec 1", "(action framing (c), still an open adviser ruling)", "(action framing (c), the default chosen in Table 4.3; no adviser ruling came)")
R("F13", "5.1 item 6", "and it repeatedly missed volatile island provinces.",
  "and it repeatedly missed some other provinces, among them the island provinces Guimaras and Catanduanes, and Aurora.")
R("F13", "5.4 item 9", "BARMM provinces and volatile island provinces were never caught (4.7).",
  "The four BARMM provinces, and Guimaras, Catanduanes and Aurora, were never caught in either block (4.7).")
R("F7", "5.4 item 3", "B1 continues the 2023 episode (2 broad-rise months, both at its start), while B2 contains a new episode's start (5 broad-rise months).",
  "B1 continues the 2023–24 surge: its 2 broad-rise months (December 2023 and January 2024) are the block's first two months. B2 contains the start of a new surge (5 broad-rise months, December 2025 to April 2026).")

# ---- F11: results display (presentation of saved results only) ----
R("F11", "4.11.1 deviation 6",
  "\n\nThere were no other deviations.",
  "\n| 6 | 10 Dec 2026 (adviser findings F11) | **Presentation only.** A static results display for the course defence (Weeks 17–18) was built from saved output files by `build_results_display.py` (Appendix F). It runs no model, computes no new metric and issues no forecast | The course guideline lists dashboard development (Week 17) and a dashboard at the defence (Week 18); 3.9 had pre-registered that no dashboard would be built | None. Every figure in it is read from a saved output; it is labelled \"presentation of saved results; not a deployed system\" |\n\nThere were no other deviations.")
R("F11", "V8 row", "| 5.5. Nothing was built |", "| 5.5. Nothing was deployed. A static display of saved results was made for the defence (deviation 6; Appendix F); it runs no model |")
R("F11", "V3 row", "Five deviations are logged (4.11.1)", "Six deviations are logged (4.11.1)")

open(P, "w", encoding="utf-8").write(t)
json.dump(log, open(LOG, "w"), indent=1, ensure_ascii=False)
print("13 updated;", len(log), "log entries")
