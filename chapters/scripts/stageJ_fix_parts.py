"""Stage J (researcher inputs of 11 December 2026 + approved audit fixes, file 18).
Edits 13_chapter4_5.md, paper_parts/ch1_final.md, front.md, appendices.md and the demo record.
No result number, criterion or conclusion changes. Evidence for each change is named in its log entry.
Each replacement must match exactly; log -> _fstage_log.json."""
import json, os, sys
CH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(CH, "_fstage_log.json")
log = json.load(open(LOG))
F = {"13": "13_chapter4_5.md", "ch1_final.md": "paper_parts/ch1_final.md", "front.md": "paper_parts/front.md",
     "appendices.md": "paper_parts/appendices.md", "demo": "prospective/ranking_2026-12_h1.md"}
F = {k: os.path.join(CH, v) for k, v in F.items()}
T = {k: open(p, encoding="utf-8").read() for k, p in F.items()}
if "Renz Kerby Sajueka" in T["front.md"]:
    sys.exit("already applied")
def R(fid, f, where, old, new, n=1, basis=""):
    c = T[f].count(old); assert c == n, (fid, where, c, old[:70])
    T[f] = T[f].replace(old, new)
    log.append({"id": fid, "file": f, "where": where, "before": old, "after": new, "basis": basis})

# ---------------- front matter ----------------
R("J1", "front.md", "title page", "**[Group members' names — to fill]**",
  "**Renz Kerby Sajueka · Euls Matrix Dollesin · Chezter Perez**", basis="Researchers' input, 11 Dec 2026")

# ---------------- Chapter 1 ----------------
EV_DC = "DA PDF dc03_s2025.pdf text layer, Sec. 2, opened 11 Dec 2026; DC 04 s. 2025 Sec. I.D and I.F.3 (clean copy supplied 11 Dec 2026)"
R("J2", "ch1_final.md", "1.1 DC 03 duration",
  "Its Section 2 keeps the emergency in force until the Secretary lifts or withdraws it (DA, 2025a) [VERIFY: the duration clause was read from a garbled scan].",
  "Its Section 2 keeps the emergency in force until it is lifted or withdrawn by the Secretary; it sets no end date (DA, 2025a, Sec. 2). DC No. 04, s. 2025, likewise keeps its release guidelines in force until the declaration is formally lifted (DA, 2025d, Sec. I.D).",
  basis=EV_DC)
EV_LIFT = "Researchers' search of the UP Law Center National Administrative Register, 11 Dec 2026 (no extending, term-setting or lifting circular found); catalogue entry for DC 03 re-opened 11 Dec 2026"
R("J2", "ch1_final.md", "1.1 lifting",
  "No issuance lifting it was found as of 9 December 2026 [VERIFY].",
  "No circular lifting, extending or setting a term for it appears in the National Administrative Register as of 11 December 2026 (researchers' search; University of the Philippines Law Center, n.d.). The January 2026 statement was a policy statement, not a new circular.",
  basis=EV_LIFT)
R("J2", "ch1_final.md", "1.2 DC 03",
  "- DC No. 03, s. 2025, keeps the emergency in force until the Secretary lifts it (DA, 2025a, Sec. 2) [VERIFY]. No lifting issuance was found as of 9 December 2026 [VERIFY].",
  "- DC No. 03, s. 2025, keeps the emergency in force until the Secretary lifts or withdraws it (DA, 2025a, Sec. 2). No lifting circular appears in the National Administrative Register as of 11 December 2026 (researchers' search). Whether the emergency is still in force on a later date must be re-checked on that date.",
  basis=EV_DC + "; " + EV_LIFT)
R("J3", "ch1_final.md", "1.1 EO 102",
  "The suspension was reported as extended to 31 December 2025 (Philippine Daily Inquirer, 2025).",
  "EO No. 102, signed 30 October 2025, extended the suspension to 31 December 2025 and took effect on publication (Office of the President, 2025c, Secs. 1 and 6). The first press report found is dated 4 November 2025 (Philippine Daily Inquirer, 2025).",
  basis="EO 102 text, lawphil.net/executive/execord/eo2025/eo_102_2025.html, opened 11 Dec 2026; researchers' input")
R("J4", "ch1_final.md", "1.7 licence",
  "OpenSTAT's Terms of Use permit reuse with attribution under a Creative Commons Attribution 4.0 licence (PSA, n.d.-a; PSA, n.d.-c) [VERIFY that no table-level exception applies].",
  "OpenSTAT's Terms of Use permit reuse with attribution under a Creative Commons Attribution 4.0 licence (PSA, n.d.-a; PSA, n.d.-c). The table's own metadata show the Open Data licence badge and no table-level exception (PSA, 2026; checked 11 December 2026).",
  basis="Researchers' screenshot of the 2M4ARN01 Metadata tab, 11 Dec 2026 (License: OPEN DATA badge; no exception shown)")
R("J5", "ch1_final.md", "1.7 item 4 carry-forward",
  "allow a price to be carried forward only for less than one month for processed food,",
  "allow a price to be carried forward for processed food only if the item is missing within one month,",
  basis="PSA (n.d.-b) Sec. 3.4(a), Case 2, re-opened 11 Dec 2026: 'only if the item is not available within one month'")
R("J6", "ch1_final.md", "1.8 Paja",
  "It avoids the flaws found in the reference study (Paja, 2026).",
  "It complements the course's sample paper (Paja, 2026), a regional trend analysis of school enrolment, by adding chronological validation and a frozen pre-registration.",
  basis="Audit A15; Context Sample Paper.pdf p. 1 (title and author match Paja, 2026)")

# ---------------- Chapters 4-5 (file 13) ----------------
R("J6", "13", "4.0.5 sample paper row", "| Context Sample Paper | \"Results and Discussion\"",
  "| Context Sample Paper (Paja, 2026) | \"Results and Discussion\"", basis="Audit A15")
R("J6", "13", "4.0.5 sample paper text", "it follows the only paper the course supplies (the Context Sample Paper);",
  "it follows the only paper the course supplies (the Context Sample Paper; Paja, 2026);", basis="Audit A15")
R("J7", "13", "4.0 open rulings", "No adviser ruling will arrive, so the researchers set a default for each open ruling.",
  "No adviser ruling had arrived by the time of scoring, so the researchers set a default for each open ruling.",
  basis="Audit A16: the old text predicted the adviser's behaviour")
R("J8", "13", "4.8 onset", "the logistic regression gave it a probability of 0.064.",
  "the logistic regression gave it a score of 0.064.", basis="Audit A26: scores are not presented as calibrated probabilities")
R("J9", "13", "V8 row",
  "| 5.5. Nothing was deployed. A static display of saved results was made for the defence (deviation 6; Appendix F); it runs no model |",
  "| 5.5. Nothing was deployed. A static display of saved results was made for the defence (deviation 6; Appendix F); it runs no model. Separately, one nonbinding demonstration ranking for December 2026 was produced with frozen settings (deviation 8; S18). It is not evaluated and is not deployment |",
  basis="Audit A05; Table 4.16 row 8")
R("J10", "13", "5.4 item 15",
  "This was found on 10 December 2026, before any B3 month exists, and is recorded in a hashed addendum (`16b_future_block_plan_addendum.md`, S16b). No B1 or B2 result is affected.",
  "This was found on 10 December 2026, before any B3 month exists, and is recorded in a hashed addendum (`16b_future_block_plan_addendum.md`, S16b). The group approved the two lines on 11 December 2026 (`16c_b3_enddate_approval.md`); they are not yet applied, and B3 has not been run. No B1 or B2 result is affected.",
  basis="Researchers' decision, 11 Dec 2026")
R("J10", "13", "5.5 future 1",
  "The two end-date lines named in S16b must first be changed, with the group's approval, and logged as a deviation from the B3 plan before any B3 month is read (limitation 15).",
  "The two end-date lines named in S16b, approved by the group on 11 December 2026, must be applied and logged as a deviation from the B3 plan before any B3 month is read (limitation 15).",
  basis="Researchers' decision, 11 Dec 2026")

# ---------------- Appendices ----------------
R("J11", "appendices.md", "Appendix C intro",
  "No adviser or agency reply is assumed. Nothing in the results depends on any of these items.",
  "No adviser or agency reply is assumed. No result was computed differently because of these items. Items 4, 7, 8 and 10 bear on whether each forecast date's data were truly available, and are covered by the sensitivity checks in 4.9 and the limitations in 1.7 and 5.4.",
  basis="Audit A04")
R("J2", "appendices.md", "Appendix C item 1",
  "| 1 | DC 03, s. 2025 duration clause (1.1, 1.2, 2.2.2) | The group, from a clean copy of DC 03 | States no duration. Says only that no lifting issuance was found as of 9 December 2026 |",
  "| 1 | DC 03, s. 2025 duration clause (1.1, 1.2, 2.2.2) | **Resolved 11 December 2026.** Sec. 2 of the DA's PDF reads that the emergency remains in force until lifted or withdrawn by the Secretary; DC 04, Sec. I.D, agrees | Cited as DA (2025a, Sec. 2) |",
  basis=EV_DC)
R("J2", "appendices.md", "Appendix C item 2",
  "| 2 | Whether the emergency was lifted (1.1, 1.2, 3.5.1) | The group, from DA issuances | Same as item 1. Flag R3 stays on |",
  "| 2 | Whether the emergency was lifted (1.1, 1.2, 3.5.1) | Partly resolved: no lifting, extending or term-setting circular appears in the National Administrative Register as of 11 December 2026 (researchers' search). Only the DA can confirm the status on a later date | Flag R3 stays on; the status is stated as of 11 December 2026 |",
  basis=EV_LIFT)
R("J3", "appendices.md", "Appendix C item 4",
  "| 4 | EO 102 extension and unconfirmed publication dates of regime instruments (3.5.1) | The group | The signing date is used as the start; flags begin at the next forecast date. Flag shift tested (item 10) |",
  "| 4 | Unconfirmed publication dates of regime instruments (3.5.1). EO 102 is now confirmed (signed 30 October 2025; Office of the President, 2025c), but its publication date is not shown | The Official Gazette or the newspaper of publication | The signing date is the stated fallback; for EO 102 the frozen table used the first press report (4 November 2025), so R4 is off in November 2025 (3.5.1). Flag shift tested (item 10) |",
  basis="EO 102 text (Sec. 6: effective on publication), opened 11 Dec 2026")
R("J4", "appendices.md", "Appendix C item 6",
  "| 6 | Table-level exception to CC BY 4.0 (1.7, 3.1.1, 3.10) | The group, with dated screenshots of the Terms of Use and About pages | Uses CC BY 4.0 via the Terms of Use, with the attribution line in 3.1.1 |",
  "| 6 | Table-level exception to CC BY 4.0 (1.7, 3.1.1, 3.10) | **Resolved 11 December 2026.** The table's Metadata tab shows the Open Data licence badge and no exception; the About page allows reuse with attribution (researchers' dated screenshots) | Uses CC BY 4.0 via the Terms of Use, with the attribution line in 3.1.1 |",
  basis="Researchers' screenshots 11 Dec 2026 (Metadata tab; About page)")
R("J12", "appendices.md", "Appendix C item 12",
  "| 12 | Reference details: Rahm & Do volume and issue; Santos given name; Yao et al. first page; Eustacio et al. year and venue; *Flexible Imputation of Missing Data* author; NIST handbook title; IMF manual edition (References) | The group, through the library | Each entry cites only what was seen, with the mark kept |",
  "| 12 | Reference details still open: Santos given name; Yao et al. first page (page 36 is the first printed number); Eustacio et al. year and venue; *Flexible Imputation of Missing Data* author; NIST handbook title; IMF manual edition (References). Rahm & Do volume and issue resolved from the article itself (23(4)) | The library or publisher pages. Re-opened 11 December 2026: none of the open details is printed on the pages used | Each entry cites only what was seen, with the mark kept |",
  basis="Pages re-opened 11 Dec 2026: Rahm & Do ref. [22] cites '23(4), 2000 (this issue)'; Santos PDF surname only; Yao PDF first printed page 36; Eustacio PDF no venue or year; FIMD home page no author; NIST page no handbook title")
R("J13", "appendices.md", "Appendix C item 13",
  "| 13 | Missing URLs and access dates: PSA (2026) data set; PSA (n.d.-a, -c, -d, -e); DA (2025e) URL; DC 04 signing month (References) | The group | Placeholders stay visible as \"[fill in]\" |",
  "| 13 | URLs and access dates; DC 04 signing date (References) | **Resolved 11 December 2026** from the researchers' inputs and the clean DC 04 and DC 07 copies (DC 04 signed 18 February 2025; DC 07 catalogued in the National Administrative Register, Reg. No. 25-0418) | — |",
  basis="Researchers' input; DC 04 p. 6 ('Done this 18th day of February 2025'); DC 07 p. 2 ('8th day of April, 2025'); NAR entries 4485 and 7263 opened 11 Dec 2026")
R("J10", "appendices.md", "Appendix C item 19",
  "| 19 | Approval of the two end-date lines needed before B3 (S16b) | The group | B3 is not scored; limitation 15 stands |",
  "| 19 | Approval of the two end-date lines needed before B3 (S16b) | **Approved by the group, 11 December 2026** (`16c_b3_enddate_approval.md`); not yet applied | B3 is not run before November 2027 data exist; limitation 15 stands |",
  basis="Researchers' decision, 11 Dec 2026")
R("J2", "appendices.md", "Appendix C item 20",
  "| 20 | Whether the EO 62 tariff, the RA 12078 emergency and the EO 105 mechanism were in force on 1 December 2026; whether any November 2026 value changed between 1 and 9 December (S18) | The group, from DA issuances and the OpenSTAT table | The demonstration list carries flags R2, R3 and R5 forward, as the frozen code does, and is labelled nonbinding |",
  "| 20 | Demonstration inputs (S18): whether EO 62's tariff schedule still applied on 1 December 2026 after EO 105 took over tariff-setting; whether any November 2026 value changed between 1 and 9 December. The emergency (R3) had no lifting circular as of 11 December 2026 (item 2) | DA; PSA | The demonstration list carries flags R2, R3 and R5 forward, as the frozen code does, and is labelled nonbinding |",
  basis=EV_LIFT)
R("J14", "appendices.md", "Appendix D numbers row",
  "Done: 176 of 176 decimals in Chapters 4–5 found in outputs; counts and triples checked (4.11.3).",
  "Done: counts and triples checked (4.11.3). Re-checked on 11 December 2026: every distinct number with three or more decimals in Chapters 4–5 traces to a saved output, except 0.011, which appears only as superseded \"before\" text in Table 4.18.",
  basis="Audit A17 re-check script (140 distinct numbers; 1 exception in before-text); re-run after Stage J")
R("J9", "appendices.md", "Appendix D claims row",
  "| No claims about price impact, DA decisions, deployment benefit, or periods beyond the two blocks | Checked (5.3, 5.4; audit T13–T16) |",
  "| No claims about price impact, DA decisions, deployment benefit, or periods beyond the two blocks | Checked (5.3, 5.4; audit T13–T16). The December 2026 demonstration (deviation 8) is reported without any performance claim |",
  basis="Audit A05")
R("J9", "appendices.md", "Appendix D deployment row",
  "| Course models only; no ARIMA; nothing deployed | Done. A static display of saved results was made for the defence (Appendix F; deviation 6) |",
  "| Course models only; no ARIMA; nothing deployed | Done. A static display of saved results was made for the defence (Appendix F; deviation 6). One nonbinding demonstration ranking was produced (deviation 8); it is not deployment |",
  basis="Audit A05")
R("J1", "appendices.md", "Appendix D names row",
  "| Group names, URLs and access dates | **To fill** (title page; Appendix C items 12–13) |",
  "| Group names, URLs and access dates | Done (title page; References). Remaining bibliographic details are listed in Appendix C, item 12 |",
  basis="Researchers' input, 11 Dec 2026")
R("J15", "appendices.md", "Appendix E",
  "It allows one code change: adding the new block's dates. Results will be reported beside B1 and B2, scored once.",
  "It allows one code change, adding the new block's dates. On 10 December 2026, two further end-date lines were found to be needed before B3 can run (limitation 15; Supplementary File S16b). The group approved them on 11 December 2026 (S16c); they will be applied and logged before any B3 month is read. Results will be reported beside B1 and B2, scored once.",
  basis="Audit A03; researchers' decision, 11 Dec 2026")
R("J10", "appendices.md", "Appendix B S16c and S19",
  "| S16b `16b_future_block_plan_addendum.md` | Addendum: two end-date lines in the frozen pipeline stop B3 from running as written (limitation 15) |",
  "| S16b `16b_future_block_plan_addendum.md` | Addendum: two end-date lines in the frozen pipeline stop B3 from running as written (limitation 15) |\n| S16c `16c_b3_enddate_approval.md` | The group's approval of the two S16b lines (11 December 2026); not yet applied |",
  basis="Researchers' decision, 11 Dec 2026")
S18 = [l for l in T["appendices.md"].split("\n") if l.startswith("| S18 `prospective/")]
assert len(S18) == 1
R("J16", "appendices.md", "Appendix B S19", S18[0],
  S18[0] + "\n| S19 `18_defence_readiness_audit.md` | Read-only defence-readiness audit (10 December 2026) and the fixes made from it (Stage J) |",
  basis="Audit file 18")

# ---------------- Demonstration record (S18) ----------------
R("J17", "demo", "record: input file",
  "| Code | `scripts/prospective_demo.py`",
  "| Input data file | `544b2954-2M4ARN01.csv` (SHA-256 7d1638cf…73bd9). The run did not save its input path; this is the only copy of the table in the project, and its hash matches the frozen pre-registration (S12) |\n| Code | `scripts/prospective_demo.py`",
  basis="Audit A18; sha256 of every 2M4ARN01 CSV found in the project (one file)")
R("J2", "demo", "readiness: flags",
  "| Policy flags as of the forecast date | **Assumed, not checked.** The frozen regime table carries R2, R3 and R5 forward to the last month. [VERIFY] that the EO 62 tariff, the RA 12078 food security emergency and the EO 105 mechanism were all still in force on 1 December 2026 |",
  "| Policy flags as of the forecast date | **Partly checked.** The frozen regime table carries R2, R3 and R5 forward to the last month. R3: DC 03 stays in force until lifted (Sec. 2), and no lifting circular appears in the National Administrative Register as of 11 December 2026 (researchers' search). R2 and R5: [VERIFY] that EO 62's tariff schedule and the EO 105 mechanism still applied on 1 December 2026 |",
  basis=EV_DC + "; " + EV_LIFT)
R("J4", "demo", "record: table checked",
  "| Next scheduled update (as shown by OpenSTAT) | 4 January 2027 |",
  "| Next scheduled update (as shown by OpenSTAT) | 4 January 2027 (re-checked on the table's Metadata tab, 11 December 2026: latest update 12/1/2026, next update 1/4/2027) |",
  basis="Researchers' screenshot of the Metadata tab, 11 Dec 2026")

for k, p in F.items():
    open(p, "w", encoding="utf-8").write(T[k])
json.dump(log, open(LOG, "w"), indent=1, ensure_ascii=False)
print("stage J parts applied;", len(log))
