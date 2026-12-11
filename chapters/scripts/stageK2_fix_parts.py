"""Stage K2 (11 Dec 2026): checks against the four PDFs re-sent by the group (EO 105, IMF ch. 6, FNH-06, sp050006).
Wording only; no flag, result or conclusion changes. Logged in _fstage_log.json."""
import os, json
CH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(CH, "_fstage_log.json"); flog = json.load(open(LOG))
def E(path, fid, where, old, new, basis):
    p = os.path.join(CH, path); t = open(p, encoding="utf-8").read()
    assert t.count(old) == 1, (where, t.count(old)); open(p, "w", encoding="utf-8").write(t.replace(old, new))
    flog.append({"id": fid, "file": path, "where": where, "before": old, "after": new, "basis": basis})
AP, S18 = "paper_parts/appendices.md", "prospective/ranking_2026-12_h1.md"
E(AP, "K9", "Appendix C item 12",
  "Eustacio et al. year and venue (DLSU Research Congress 2020 programme; DLSU records spell the first author \"Estacio\", the paper prints \"Eustacio\");",
  "Eustacio et al. year and venue (the paper's own banner reads DLSU Research Congress 2020, June 17–19, 2020; the congress programme and DLSU's thesis record spell the first author \"Estacio\", the paper prints \"Eustacio\", and the entry follows the paper);",
  "FNH-06.pdf supplied by the group, page 1 banner and author line")
E(AP, "K9", "Appendix C item 12 (IMF)",
  "Rahm & Do 23(4) from the article itself. **Still open:** the IMF CPI Manual edition | The IMF eLibrary record supplied by the group (could not be opened here) | The IMF entry cites the chapter as seen, with the mark kept |",
  "Rahm & Do 23(4) from the article itself. IMF: the chapter PDF supplied by the group (pp. 121–160, running head \"Consumer Price Index Manual\") and ISBN 9781484354841, which book records list as *Consumer Price Index Manual: Concepts and Methods, 2020*; the in-text wording in 2.4, 2.5.3 and 2.5.5 was re-checked against that chapter (paras. 6.7, 6.34–6.36, 6.41, 6.61) and corrected where the earlier copy differed. **Still open:** none of the six; the eLibrary page itself could not be opened here | — | — |",
  "9781484354841-ch06.pdf; Google Books and Booktopia ISBN records")
E(AP, "K10", "Appendix C item 20",
  "EO 105 kept 15% to the end of 2025 and from 1 January 2026 allows adjustments within 15–35% after DA certification (Office of the President, 2025b); no issuance fixing the December 2026 rate was opened, so EO 62's rate is not assumed to continue;",
  "EO 105 (certified copy) kept EO 62's 15% to 31 December 2025; its Annex A lists 15% from 1 January 2026, to be adjusted by 5 points per 5% move in world prices, within 15–35%, only upon DA certification that trigger prices are reached (Office of the President, 2025b, Secs. 2–3 and Annex A). No DA certification or later rate issuance was found or opened, so the rate in force on 1 December 2026 is not verified and EO 62's rate is not assumed to continue;",
  "eo_105_2025 (1).pdf supplied by the group (certified copy, signed 7 November 2025)")
E(S18, "K10", "S18 flags readiness (EO 105)",
  "R5: EO 105 applies from 1 January 2026; it kept the 15% duty to the end of 2025 and from then allows adjustments within 15–35% after DA certification, with guidelines from an inter-agency group (Office of the President, 2025b).",
  "R5: EO 105 applies from 1 January 2026. Its certified copy keeps EO 62's 15% to 31 December 2025, and its Annex A lists 15% from 1 January 2026, to be adjusted within 15–35% only upon DA certification that trigger prices are reached, under guidelines from an inter-agency group (Office of the President, 2025b, Secs. 2–3 and Annex A).",
  "eo_105_2025 (1).pdf")
E(S18, "K10", "S18 flags readiness (rate)",
  "the rate actually in force on 1 December 2026 was not verified (no rate-adjustment issuance could be opened) [VERIFY].",
  "the rate actually in force on 1 December 2026 was not verified: EO 105 sets 15% as the starting rate, and no DA certification or later rate-adjustment issuance was found or opened [VERIFY].",
  "Same")
json.dump(flog, open(LOG, "w"), indent=1, ensure_ascii=False); print(len(flog))
