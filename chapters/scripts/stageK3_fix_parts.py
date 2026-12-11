"""Stage K3 (11 Dec 2026): group's decisions of 11 Dec (Yao 2005 staff paper) and re-checks of EO 39, EO 118, P53 SRP.
Wording only; no flag, result or conclusion changes. Logged in _fstage_log.json."""
import os, json
CH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(CH, "_fstage_log.json"); flog = json.load(open(LOG))
def E(path, fid, where, old, new, basis):
    p = os.path.join(CH, path); t = open(p, encoding="utf-8").read()
    assert t.count(old) == 1, (where, t.count(old)); open(p, "w", encoding="utf-8").write(t.replace(old, new))
    flog.append({"id": fid, "file": path, "where": where, "before": old, "after": new, "basis": basis})
AP = "paper_parts/appendices.md"
E(AP, "K16", "Appendix C item 3",
  "| 3 | ₱53 SRP issuance (1.1) | The group | Reported as a press report only. Not used in any flag |",
  "| 3 | ₱53 SRP issuance (1.1) | The DA. A web search on 11 December 2026 found only May 2026 reports of the proposal, no issuance | Reported as a proposal only. Not used in any flag |",
  "Web search 11 Dec 2026 (Tribune, Philstar, PNA, SunStar reports of 18-20 May 2026; no issuance)")
E(AP, "K14", "Appendix C item 4 (EO 39)",
  "| 4 | Unconfirmed publication dates of regime instruments (3.5.1): EO 39 (R1) and EO 102 (R4).",
  "| 4 | Unconfirmed publication dates of regime instruments (3.5.1): EO 39 (R1) and EO 102 (R4). EO 39 took effect on newspaper publication and was reported effective 5 September 2023; its publication date was not found, so R1 follows the signing-date fallback (September on), and a later start is tested by the one-month flag shift.",
  "EO 39 text (lawphil, Sec. 6); Philippine Daily Inquirer and Philstar, 2 Sep 2023")
E(AP, "K13", "Appendix C item 12 (Yao)",
  "Yao et al. (2007) pages 35–59 (Waikato Research Commons and UP Tuklas records);",
  "Yao et al. now cited as the 2005 Purdue Staff Paper No. 05-06 supplied by the group (the group's decision), with every claim in 2.2.1, 2.3.3 and 2.11 re-checked against it;",
  "sp050006.pdf; group's decision of 11 Dec 2026")
json.dump(flog, open(LOG, "w"), indent=1, ensure_ascii=False); print(len(flog))
