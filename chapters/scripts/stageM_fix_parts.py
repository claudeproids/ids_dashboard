"""Stage M (11 Dec 2026): freeze check. Table A.1 call-out (APA 7). Wording only; logged in _fstage_log.json."""
import os, json
CH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(CH, "_fstage_log.json"); flog = json.load(open(LOG))
def E(path, fid, where, old, new, basis):
    p = os.path.join(CH, path); t = open(p, encoding="utf-8").read()
    assert t.count(old) == 1, (where, t.count(old)); open(p, "w", encoding="utf-8").write(t.replace(old, new))
    flog.append({"id": fid, "file": path, "where": where, "before": old, "after": new, "basis": basis})
OLD = 'All hashes recorded in `12_prereg_frozen.md` (12 files), `12b_prereg_amendment.md` (6 files), `16_future_block_plan.md` (4 files) and the table below were re-checked against the files on disk during the final review; every one matched.\n\n**Table A.1. SHA-256 of the scoring-stage files**'
NEW = 'All hashes recorded in `12_prereg_frozen.md` (12 files), `12b_prereg_amendment.md` (6 files), `16_future_block_plan.md` (4 files) and the table below were re-checked against the files on disk during the final review; every one matched (Table A.1).\n\n**Table A.1. SHA-256 of the scoring-stage files**'
E("paper_parts/appendices.md", "M1", "Table A.1 call-out", OLD, NEW, "APA 7: every table is referred to by number in the text")
json.dump(flog, open(LOG, "w"), indent=1, ensure_ascii=False); print(len(flog))
