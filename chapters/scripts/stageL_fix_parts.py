"""Stage L (11 Dec 2026): group-approved title applied; wording fixes found in the whole-paper review.
Wording only; no flag, result or conclusion changes. Logged in _fstage_log.json."""
import os, json
CH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(CH, "_fstage_log.json"); flog = json.load(open(LOG))
def E(path, fid, where, old, new, basis):
    p = os.path.join(CH, path); t = open(p, encoding="utf-8").read()
    assert t.count(old) == 1, (where, t.count(old)); open(p, "w", encoding="utf-8").write(t.replace(old, new))
    flog.append({"id": fid, "file": path, "where": where, "before": old, "after": new, "basis": basis})
E("paper_parts/front.md", "L1", "Title",
  "# Ranking Philippine Provinces by Risk of a Next-Month Rice Price Spike to Prioritise NFA Buffer-Stock Releases",
  "# Ranking Philippine Provinces by Risk of the Largest Next-Month Rice Price Rises With Logistic Regression: Decision Support for NFA Buffer-Stock Release Review",
  "Title approved by the group, 11 Dec 2026 (Max or Renz). Checked against 3.3 (relative top-k target; in every B1/B2 month the 8th-largest change was positive, min +1.09%), 3.6 (horizon 1) and 3.9/5.5 (nonbinding). The frozen pre-registration keeps its original title")
AP = "paper_parts/appendices.md"
E(AP, "L3", "Appendix C item 20 (sentence fragment)",
  "so the rate in force on 1 December 2026 is not verified and EO 62's rate is not assumed to continue; whether any November 2026 value changed between 1 and 9 December.",
  "so the rate in force on 1 December 2026 is not verified and EO 62's rate is not assumed to continue. It is also not known whether any November 2026 value changed between 1 and 9 December.",
  "Grammar: the clause had no verb; meaning unchanged")
E(AP, "L4", "Appendix D course template row",
  "| Course template headings | Researchers' structure used (4.0.5). Instructor confirmation was unavailable; the current headings are kept and will be mapped to the required template when the group supplies it |",
  "| Course template headings | Researchers' structure used in this full paper (4.0.5). The group supplied the course requirements and the ACM Word template on 10 December 2026; a separate 15-page submission copy follows the course outline (I–VI) in that template (`submission/Sajueka_Dollesin_Perez_ACM_submission.docx` and `.pdf`). No result differs between the two |",
  "Requirements PDF and ACM template supplied by the group; submission copy built 10-11 Dec 2026")
json.dump(flog, open(LOG, "w"), indent=1, ensure_ascii=False); print(len(flog))
