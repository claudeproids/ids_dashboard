"""Stage H: log the approved prospective demonstration (deviation 8) in 13_chapter4_5.md and Appendix A/D.
No result number, criterion or conclusion changes. Each replacement must match exactly; log -> _fstage_log.json."""
import json, os, sys
CH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(CH, "_fstage_log.json")
log = json.load(open(LOG))
F = {"13": os.path.join(CH, "13_chapter4_5.md"), "appendices.md": os.path.join(CH, "paper_parts/appendices.md")}
T = {k: open(p, encoding="utf-8").read() for k, p in F.items()}
if "| 8 | 10 Dec 2026 (prospective" in T["13"]:
    sys.exit("already applied")
def R(fid, f, where, old, new, n=1):
    c = T[f].count(old); assert c == n, (fid, where, c, old[:70])
    T[f] = T[f].replace(old, new); log.append({"id": fid, "file": f, "where": where, "before": old, "after": new})

D7 = "| None. Reported intervals are unchanged. One secondary comparison (B2 vs seasonal naive) is now described as borderline |"
R("H1", "13", "Table 4.16 deviation 8", D7,
  D7 + "\n| 8 | 10 Dec 2026 (prospective demonstration) | **Demonstration only, not a result.** One nonbinding ranking of the 79 provinces for target month December 2026 (horizon 1; forecast date 1 December 2026; data to November 2026) was produced by `prospective_demo.py`, which imports the hashed `rice_pipeline.py` unchanged. Frozen settings: logistic regression, C = 0.01, *k* = 8, Table 4.3 defaults, extreme-flag median and MAD from the B2 window. As 3.9 specifies for each month, the scaler and coefficients were refitted on all published target months up to November 2026; nothing was tuned | The group asked for a demonstration of the proposed monthly process (group approval, 10 December 2026) | None. No result, criterion or conclusion changes. The ranking is not evaluated in this paper; December 2026 prices are due on or after 4 January 2027 |")
R("H1", "13", "V3 row", "Seven deviations are logged (4.11.1)", "Eight deviations are logged (4.11.1)")
R("H1", "appendices.md", "Appendix D", "Done: 7 deviations (4.11.1)", "Done: 8 deviations (4.11.1)")
R("H1", "appendices.md", "Appendix A", "| Results display for the defence",
  "| Prospective demonstration, December 2026 (nonbinding; deviation 8) | `prospective_demo.py` | `prospective_real_h1.csv`, `prospective_real_h1.json` |\n| Results display for the defence")
for k, p in F.items():
    open(p, "w", encoding="utf-8").write(T[k])
json.dump(log, open(LOG, "w"), indent=1, ensure_ascii=False)
print("stage H applied;", len(log))
