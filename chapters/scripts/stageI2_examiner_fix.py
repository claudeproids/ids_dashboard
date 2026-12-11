"""Stage I2 (pre-defence): wording an examiner is likely to query. Softening and definitions only;
no number, result or conclusion changes. Log -> _fstage_log.json."""
import json, os, sys
CH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(CH, "_fstage_log.json")
log = json.load(open(LOG))
F = {"ch1_final.md": os.path.join(CH, "paper_parts/ch1_final.md"), "front.md": os.path.join(CH, "paper_parts/front.md")}
T = {k: open(p, encoding="utf-8").read() for k, p in F.items()}
if "Spike (title)" in T["ch1_final.md"]:
    sys.exit("already applied")
def R(fid, f, where, old, new, n=1):
    c = T[f].count(old); assert c == n, (fid, where, c, old[:70])
    T[f] = T[f].replace(old, new); log.append({"id": fid, "file": f, "where": where, "before": old, "after": new})

row = [l for l in T["ch1_final.md"].split("\n") if l.startswith("| Relative target (primary) |")]
assert len(row) == 1
R("I3", "ch1_final.md", "1.8 definitions: spike", row[0],
  row[0] + "\n| Spike (title) | Shorthand in the title for a province being among the month's top *k* risers under the relative target. It is not a spike in the FAO or WFP sense, which is judged against a series' own history (2.3.1); a top riser in a calm month may rise little (1.7, item 10) |")
R("I4", "front.md", "Abstract method",
  "- Each month, the model listed the 8 provinces most likely to be among that month's 8 fastest risers.",
  "- Each month, the model listed the 8 provinces with the highest ranking scores for being among that month's 8 fastest risers.")
R("I4", "front.md", "Abstract results",
  "- Broad national rises were followed by further rises, but no method anticipated an episode's start.",
  "- Broad national rises were followed by further rises, but none of the rules or models tested anticipated the start of the one episode that began in the blocks (December 2025).")
for k, p in F.items():
    open(p, "w", encoding="utf-8").write(T[k])
json.dump(log, open(LOG, "w"), indent=1, ensure_ascii=False)
print("stage I2 applied;", len(log))
