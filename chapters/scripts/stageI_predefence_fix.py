"""Stage I (pre-defence): record the B3 code limit (addendum 16b) and the December 2026 demonstration in
Chapter 5 and the appendices. No result number, criterion or conclusion changes. Log -> _fstage_log.json."""
import json, os, sys
CH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(CH, "_fstage_log.json")
log = json.load(open(LOG))
F = {"13": os.path.join(CH, "13_chapter4_5.md"), "appendices.md": os.path.join(CH, "paper_parts/appendices.md")}
T = {k: open(p, encoding="utf-8").read() for k, p in F.items()}
if "16b_future_block_plan_addendum" in T["13"]:
    sys.exit("already applied")
def R(fid, f, where, old, new, n=1):
    c = T[f].count(old); assert c == n, (fid, where, c, old[:70])
    T[f] = T[f].replace(old, new); log.append({"id": fid, "file": f, "where": where, "before": old, "after": new})

L14 = "the grids and the selection rule do not, beyond reporting every family (4.6)."
R("I1", "13", "5.4 new item 15", L14,
  L14 + "\n15. **The later-block plan cannot run as written.** The frozen pipeline stops reading data at November 2026 (`load_panel`), and its synthetic panel ends at the same month. The B3 plan (S16) allows only two new constants, so B3 could not be scored without two further one-line changes. This was found on 10 December 2026, before any B3 month exists, and is recorded in a hashed addendum (`16b_future_block_plan_addendum.md`, S16b). No B1 or B2 result is affected.")
R("I1", "13", "5.5 future studies 1",
  "1. Re-score on later blocks (for example, December 2026 onward) with the frozen code, to learn which block pattern is typical.",
  "1. Re-score on later blocks (for example, December 2026 onward) with the frozen code, to learn which block pattern is typical. The two end-date lines named in S16b must first be changed, with the group's approval, and logged as a deviation from the B3 plan before any B3 month is read (limitation 15).")
R("I2", "13", "5.5 decision owner 3",
  "3. **Pilot before any use.** Keep each issued list with its date, and record realised precision and any releases. The 3.9 trigger applies: re-tune if precision over 6 months falls below the seasonal-naive rule.",
  "3. **Pilot before any use.** Keep each issued list with its date, and record realised precision and any releases. The 3.9 trigger applies: re-tune if precision over 6 months falls below the seasonal-naive rule. One such list was issued as a demonstration: a nonbinding ranking for December 2026, made on 10 December 2026 with frozen settings (deviation 8; S18). It is not evaluated in this paper, and it carries the same limits as the blocks: BSC2 was not met in either block, *k* = 8 is a research setting, and the scores are for ranking only.")
R("I1", "appendices.md", "Appendix A hashes",
  "- the future-block plan: `16_future_block_plan.md` and `.sha256`.",
  "- the future-block plan: `16_future_block_plan.md` and `.sha256`, and its addendum `16b_future_block_plan_addendum.md` and `.sha256` (10 December 2026; the plan itself is unchanged and its hash still matches).")
R("I1", "appendices.md", "Appendix B S16b",
  "| S16 `16_future_block_plan.md` | Frozen plan for scoring December 2026 – November 2027 |",
  "| S16 `16_future_block_plan.md` | Frozen plan for scoring December 2026 – November 2027 |\n| S16b `16b_future_block_plan_addendum.md` | Addendum: two end-date lines in the frozen pipeline stop B3 from running as written (limitation 15) |")
S17 = [l for l in T["appendices.md"].split("\n") if l.startswith("| S17 `17_issue_register.md`")]
assert len(S17) == 1
R("I2", "appendices.md", "Appendix B S18", S17[0],
  S17[0] + "\n| S18 `prospective/ranking_2026-12_h1.md` (with `.csv` and `_meta.json`) | Nonbinding demonstration ranking for December 2026 (deviation 8): record, readiness checks, all 79 provinces, limitations |")
C18 = "| 18 | First publication day for B3 data (S16) | The group, by observation | Plan waits for the data; nothing is scored early |"
R("I1", "appendices.md", "Appendix C items 19-20", C18,
  C18 + "\n| 19 | Approval of the two end-date lines needed before B3 (S16b) | The group | B3 is not scored; limitation 15 stands |"
  "\n| 20 | Whether the EO 62 tariff, the RA 12078 emergency and the EO 105 mechanism were in force on 1 December 2026; whether any November 2026 value changed between 1 and 9 December (S18) | The group, from DA issuances and the OpenSTAT table | The demonstration list carries flags R2, R3 and R5 forward, as the frozen code does, and is labelled nonbinding |")
for k, p in F.items():
    open(p, "w", encoding="utf-8").write(T[k])
json.dump(log, open(LOG, "w"), indent=1, ensure_ascii=False)
print("stage I applied;", len(log))
