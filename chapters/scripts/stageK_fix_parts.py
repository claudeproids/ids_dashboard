"""Stage K (11 Dec 2026): final supportable corrections before the template stage. Wording only.
No model is refitted, retuned or rescored; B3 is not run; no flag, result or conclusion changes.
Each edit asserts its exact count and is logged (before/after) in _fstage_log.json."""
import os, json
CH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(CH, "_fstage_log.json")
flog = json.load(open(LOG))
def E(path, fid, where, old, new, n=1, basis=""):
    p = os.path.join(CH, path); t = open(p, encoding="utf-8").read()
    c = t.count(old); assert c == n, (path, where, c, old[:80])
    open(p, "w", encoding="utf-8").write(t.replace(old, new))
    flog.append({"id": fid, "file": path, "where": where, "before": old, "after": new, "basis": basis})

C1, AP, S18 = "paper_parts/ch1_final.md", "paper_parts/appendices.md", "prospective/ranking_2026-12_h1.md"
INQ = "Philippine Daily Inquirer (2025, 4 Nov., 08:26 PM): \"published in the Official Gazette only on Tuesday\"; 4 Nov 2025 was a Tuesday"

# K1: EO 102 publication date, as reported (not checked against the Gazette)
E(C1, "K1", "1.1 EO 102",
  "The first press report found is dated 4 November 2025 (Philippine Daily Inquirer, 2025).",
  "The Philippine Daily Inquirer reported on 4 November 2025 that the order had been published in the Official Gazette that day (Philippine Daily Inquirer, 2025). This publication date is reported, not checked directly against the Gazette.",
  basis=INQ)

# K2: emergency status as a dated search finding with its scope
E(C1, "K2", "1.1 emergency status",
  "No circular lifting, extending or setting a term for it appears in the National Administrative Register as of 11 December 2026 (researchers' search; University of the Philippines Law Center, n.d.).",
  "No circular lifting, extending or setting a term for it appears in the National Administrative Register as of 11 December 2026 (researchers' search; University of the Philippines Law Center, n.d.). This is a dated search finding: the register shows only issuances filed with it, so a later or unfiled issuance would not appear.",
  basis="User instruction: state the emergency status as a dated search finding with the search's source scope")
E(C1, "K2", "1.2 emergency status",
  "No lifting circular appears in the National Administrative Register as of 11 December 2026 (researchers' search).",
  "No lifting circular appears in the National Administrative Register as of 11 December 2026 (researchers' search of that register only).",
  basis="Same")

# K3: DC 07 mappings -> researchers' interpretation in Appendix G
E(C1, "K3", "1.3 DC 07 mappings",
  "and up to 37 if three uncertain entries are mapped to host provinces (DA, 2025f) [VERIFY the mappings].",
  "and up to 37 if three uncertain entries are mapped to host provinces (DA, 2025f). The mapping is the researchers' interpretation of Annex A-1, shown label by label in Appendix G; it is not an agency clarification.",
  basis="DC 07 Annex A-1 labels read from the supplied PDF; PSGC provinces page; DC07_DIRECT/DC07_MAPPED in rice_pipeline.py")

# K4: Appendix C rows
E(AP, "K4", "Appendix C item 2",
  "Only the DA can confirm the status on a later date | Flag R3 stays on; the status is stated as of 11 December 2026 |",
  "The finding covers only issuances filed with that register. Only the DA can confirm the status on a later date | Flag R3 stays on; the status is stated as a dated search finding (11 December 2026) |",
  basis="User instruction on scope")
E(AP, "K1", "Appendix C item 4",
  "| 4 | Unconfirmed publication dates of regime instruments (3.5.1). EO 102 is now confirmed (signed 30 October 2025; Office of the President, 2025c), but its publication date is not shown | The Official Gazette or the newspaper of publication | The signing date is the stated fallback; for EO 102 the frozen table used the first press report (4 November 2025), so R4 is off in November 2025 (3.5.1). Flag shift tested (item 10) |",
  "| 4 | Unconfirmed publication dates of regime instruments (3.5.1): EO 39 (R1) and EO 102 (R4). EO 102's text is confirmed (signed 30 October 2025; effective on publication; Office of the President, 2025c). Its publication in the Official Gazette on 4 November 2025 is reported by the Philippine Daily Inquirer, not checked against the Gazette | The Official Gazette record | With the reported date, the first forecast date after publication is 1 December 2025, so R4 is off in November and on in December, as frozen (3.5.1). Only the signing-date fallback would turn R4 on in November. No flag was changed and nothing was re-run. Flag shift tested (4.9) |",
  basis=INQ + "; forecast dates 3 Nov 2025 (Mon) and 1 Dec 2025 (Mon)")
E(AP, "K3", "Appendix C item 5",
  "| 5 | DC 07 mappings behind *k* = 37 (1.3, 3.8.2, 4.4) | The group, reading Annex A-1; DA or NFA | *k* = 34 (direct names) is the main DC 07 comparison. *k* = 37 is labelled as using assumed mappings |",
  "| 5 | DC 07 mappings behind *k* = 37 (1.3, 3.8.2, 4.4) | **Interpreted 11 December 2026** by the researchers from Annex A-1 (Appendix G). Only the DA or NFA could confirm the intended areas | *k* = 34 (direct names) stays the main DC 07 comparison. *k* = 37 uses the researchers' interpretation in Table G.1, which is not an agency clarification |",
  basis="Appendix G")
E(AP, "K5", "Appendix C item 12",
  "| 12 | Reference details still open: Santos given name; Yao et al. first page (page 36 is the first printed number); Eustacio et al. year and venue; *Flexible Imputation of Missing Data* author; NIST handbook title; IMF manual edition (References). Rahm & Do volume and issue resolved from the article itself (23(4)) | The library or publisher pages. Re-opened 11 December 2026: none of the open details is printed on the pages used | Each entry cites only what was seen, with the mark kept |",
  "| 12 | Reference details. **Resolved 11 December 2026:** Santos et al. (2024) authors and DOI (DLSU repository record); Yao et al. (2007) pages 35–59 (Waikato Research Commons and UP Tuklas records); Eustacio et al. year and venue (DLSU Research Congress 2020 programme; DLSU records spell the first author \"Estacio\", the paper prints \"Eustacio\"); van Buuren (2018) as author and 2nd edition (publisher page); NIST handbook title (handbook home page). Rahm & Do 23(4) from the article itself. **Still open:** the IMF CPI Manual edition | The IMF eLibrary record supplied by the group (could not be opened here) | The IMF entry cites the chapter as seen, with the mark kept |",
  basis="Web records opened 11 Dec 2026 (see Stage K report)")
E(AP, "K6", "Appendix C item 20",
  "| 20 | Demonstration inputs (S18): whether EO 62's tariff schedule still applied on 1 December 2026 after EO 105 took over tariff-setting;",
  "| 20 | Demonstration inputs (S18): the rice duty actually in force on 1 December 2026. EO 105 kept 15% to the end of 2025 and from 1 January 2026 allows adjustments within 15–35% after DA certification (Office of the President, 2025b); no issuance fixing the December 2026 rate was opened, so EO 62's rate is not assumed to continue;",
  basis="EO 105 text (lawphil) Secs. 1-3; USDA GAIN and Customs CMC found but could not be opened")
E(AP, "K7", "Appendix D template row",
  "| Course template headings | Researchers' structure used (4.0.5). Adjust headings only if the instructor requires a template |",
  "| Course template headings | Researchers' structure used (4.0.5). Instructor confirmation was unavailable; the current headings are kept and will be mapped to the required template when the group supplies it |",
  basis="User instruction: proceed with the current headings and state that instructor confirmation was unavailable")
E(AP, "K3", "Appendix D tables",
  "4.1–4.19, 4A.1, A.1 (checked by script;", "4.1–4.19, 4A.1, A.1, G.1 (checked by script;", basis="New Table G.1")
E(AP, "K7", "Appendix F logged-as",
  "- **Logged as** deviation 6 (4.11.1), because 3.9 had pre-registered that no dashboard would be built.",
  "- **Logged as** deviation 6 (4.11.1), because 3.9 had pre-registered that no dashboard would be built.\n- **Instructor confirmation.** Confirmation of the expected dashboard format was unavailable. The static display is the researchers' workaround and is not presented as the course dashboard.",
  basis="User instruction")
E(AP, "K8", "Appendix B S19",
  "| S19 `18_defence_readiness_audit.md` | Read-only defence-readiness audit (10 December 2026) and the fixes made from it (Stage J) |",
  "| S19 `18_defence_readiness_audit.md` | Read-only defence-readiness audit (10 December 2026) and the fixes made from it (Stage J) |\n| S20 `19_stageJ_final_review.md`, `20_stageK_readiness_report.md` | Stage J review and Stage K final corrections with the template-readiness decision (11 December 2026) |",
  basis="New report file")

# K3: Appendix G (DC 07 mapping)
G = """

## Appendix G. DC 07 Annex A-1 Labels and the Province Mapping for *k* = 34 and *k* = 37

This is the researchers' reading of Annex A-1 of DC No. 07, s. 2025 (DA, 2025e). It is not an agency clarification. *k* = 34 (direct names only) is the main DC 07 comparison; *k* = 37 adds three mapped entries and is reported as an interpretation. The province lists match `DC07_DIRECT` and `DC07_MAPPED` in `rice_pipeline.py`. Province names were checked against the PSA's PSGC list of provinces.

**Table G.1. Annex A-1 labels, mapped panel provinces and basis**

| Region in Annex A-1 | Label as printed | Panel province | Used in | Basis |
|---|---|---|---|---|
| II | Cagayan; Isabela | Cagayan; Isabela | *k* = 34, 37 | Direct name |
| II | Vizcaya | Nueva Vizcaya | *k* = 34, 37 | Only Region II province with that name |
| II | Batanes | — | Neither | Not in the 79-province panel |
| III | Bulacan; Nueva Ecija | Same | *k* = 34, 37 | Direct name |
| IV | Batangas Province; Laguna Province; Oriental Mindoro; Palawan Province | Batangas; Laguna; Oriental Mindoro; Palawan | *k* = 34, 37 | Direct name |
| IV | Mindoro Province; SAMARICA; MAPSSA | Occidental Mindoro | *k* = 37 only | Interpretation: Oriental Mindoro is listed separately, so "Mindoro Province" is read as Occidental Mindoro. The acronyms are not defined in the circular and are read as areas of the same province; not verified |
| V | Camarines Sur; Camarines Norte; Sorsogon; Albay; Masbate | Same | *k* = 34, 37 | Direct name |
| VI | Capiz; Iloilo; Antique; Negros Occidental | Same | *k* = 34, 37 | Direct name |
| VI | Bacolod | — | Neither | A city; its province (Negros Occidental) is already listed |
| VII | Bohol; Cebu & Other Municipalities; Negros Oriental | Bohol; Cebu; Negros Oriental | *k* = 34, 37 | Direct name |
| VIII | Samar; Leyte | Same | *k* = 34, 37 | Direct name |
| IX | Zamboanga Sibugay; Zamboanga del Sur; Zamboanga del Norte | Same | *k* = 34, 37 | Direct name |
| IX | Province of Zamboanga | — | Neither | Unmappable: no province of that name in the PSGC list; it could be any of the three listed |
| X | Cagayan de Oro | Misamis Oriental | *k* = 37 only | Interpretation: the city is listed separately from provinces in the PSGC and lies within Misamis Oriental's geography |
| XI | Davao del Norte | Same | *k* = 34, 37 | Direct name |
| XI | Davao City | Davao del Sur | *k* = 37 only | Interpretation: the city is listed separately from provinces in the PSGC; Davao del Sur is used as its host province |
| XII | North Cotabato; South Cotabato; Sultan Kudarat | Cotabato; South Cotabato; Sultan Kudarat | *k* = 34, 37 | Direct name ("North Cotabato" = Cotabato) |
| NCR (heading) | Cavite; Rizal | Same | *k* = 34, 37 | Direct name; listed under the NCR heading in the annex |
| NCR (heading) | Metro Manila | — | Neither | NCR is not in the provincial panel |
| BARMM | (no province named) | — | Neither | Unmappable |
| CARAGA | Surigao del Norte; Agusan del Norte | Same | *k* = 34, 37 | Direct name |

*Note.* Direct names: 34 panel provinces. Mapped entries: 3 (Occidental Mindoro, Misamis Oriental, Davao del Sur), giving 37. Unmapped labels: Batanes, Bacolod, Province of Zamboanga, Metro Manila, the unnamed BARMM entry. Allocation volumes in the annex are not used by the study.
"""
p = os.path.join(CH, AP); t = open(p, encoding="utf-8").read()
assert "## Appendix G." not in t
open(p, "w", encoding="utf-8").write(t.rstrip("\n") + "\n" + G)
flog.append({"id": "K3", "file": AP, "where": "Appendix G (new)", "before": "", "after": G.strip(), "basis": "DC 07 Annex A-1 (supplied PDF); PSGC provinces page; rice_pipeline.py lines 243-247"})

# K6: S18 flags row and readiness wording
E(S18, "K6", "S18 flags readiness",
  "R2 and R5: [VERIFY] that EO 62's tariff schedule and the EO 105 mechanism still applied on 1 December 2026 |",
  "R5: EO 105 applies from 1 January 2026; it kept the 15% duty to the end of 2025 and from then allows adjustments within 15–35% after DA certification, with guidelines from an inter-agency group (Office of the President, 2025b). R2: the frozen code still carries the EO 62 flag, but EO 62's rate is **not** assumed to have continued unchanged; the rate actually in force on 1 December 2026 was not verified (no rate-adjustment issuance could be opened) [VERIFY]. The list therefore stays a nonbinding demonstration |",
  basis="EO 105 text (lawphil); user instruction not to assume EO 62 rate continued")
E(S18, "K6", "S18 flags on",
  "| Policy flags on for December 2026 | R2 (EO 62 tariff), R3 (food security emergency), R5 (EO 105 mechanism) |",
  "| Policy flags on for December 2026 | R2 (EO 62 tariff flag, as frozen in the code; the actual December 2026 rate is not verified), R3 (food security emergency, as of the 11 December 2026 register search), R5 (EO 105 mechanism) |",
  basis="Same")

json.dump(flog, open(LOG, "w"), indent=1, ensure_ascii=False)
print("log entries:", len(flog))
