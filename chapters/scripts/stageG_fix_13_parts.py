"""Stage G (critical review): text fixes to 13_chapter4_5.md and paper_parts. No result number changed.
New facts come from re-reading the frozen code (fixed random list) and from the labelled post-scoring diagnostic
stageG_bootstrap_seed_check.txt (deviation 7). Each replacement must match exactly; log -> _fstage_log.json."""
import json, os, sys
CH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(CH, "_fstage_log.json")
log = json.load(open(LOG))
F = {"13": os.path.join(CH, "13_chapter4_5.md"), "front.md": os.path.join(CH, "paper_parts/front.md"),
     "appendices.md": os.path.join(CH, "paper_parts/appendices.md")}
T = {k: open(p, encoding="utf-8").read() for k, p in F.items()}
if "deviation 7" in T["13"]:
    sys.exit("already applied")
def R(fid, f, where, old, new, n=1):
    c = T[f].count(old); assert c == n, (fid, where, c, old[:70])
    T[f] = T[f].replace(old, new); log.append({"id": fid, "file": f, "where": where, "before": old, "after": new})

R("G1", "13", "4.1 random", "- **\"Random\"** is the pre-registered \"predict no spike\" baseline. Every province ties, so the list is one seeded random draw. Its expected precision is 0.101, and its realised value varies by chance.",
  "- **\"Random\"** is the pre-registered \"predict no spike\" baseline. Every province ties, so the list is one seeded random draw. Its expected precision is 0.101, and its realised value varies by chance. **Found on re-reading the frozen code after scoring:** the tie-breaking key uses the same seed in every month, so the draw is the same 8 provinces in all 24 months (Tarlac, Dinagat Islands, Samar, Abra, Basilan, Cagayan, Nueva Vizcaya and Bukidnon; checked against every month of `stageC2_months_*_h1.csv`). The random reference is therefore one fixed list, not twelve independent draws, and its realised value says how well those 8 provinces happened to do. Nothing was re-run or changed.\n- **\"Reliably\"** means that the month-block 95% interval excludes zero. It never upgrades a block that DSC3 classifies as descriptive.")
R("G1", "13", "4.3 discussion", "That is chance in a single draw, not skill.",
  "That is the luck of one fixed list of 8 provinces (4.1), not skill.")
R("G13", "13", "4.3 months lost", "**Months lost (`stageC4_derived.txt`).**",
  "**Seed check (post-scoring diagnostic, deviation 7; `stageG_bootstrap_seed_check.txt`).** The bootstrap was re-run with 50 seeds on the saved monthly rows. Whether each interval in Table 4.6 excludes zero was the same under all 50 seeds, with one exception: B2 against the seasonal-naive rule excluded zero in 38 of 50 seeds (lower end +0.000 to +0.010). That comparison is therefore borderline and is not described as reliable. The reported intervals stay those of the pre-registered seed, and no criterion uses this check.\n\n**Months lost (`stageC4_derived.txt`).**")
R("G14", "13", "4.5 DSC3 row", "| DSC3 | **Inferential** | Descriptive (lift +0.055 does not exceed 0.055) |",
  "| DSC3 | **Inferential** | Descriptive: the lift (+0.05498 unrounded) does not exceed the pre-registered threshold 0.055 as printed in `stageB_params.txt`, and the interval against the realised random list, [−0.083, +0.104], includes 0. Either condition alone makes the block descriptive |")
R("G15", "13", "4.9 regime flags", "Adding or removing a column changes the fitted weights of the province-level features.",
  "This study infers that adding or removing a column changes the fitted weights of the province-level features (not tested separately).")
R("G13", "13", "V6 row", "B2 beats persistence and seasonal reliably, but not the realised random draw,",
  "B2 beats persistence reliably and seasonal naive only borderline (the seasonal interval excludes zero under 38 of 50 bootstrap seeds; 4.3), but not the realised random draw,")
R("G13", "13", "5.1 item 3", "The model reliably beat same-as-last-month (0.094) and seasonal naive (0.083), but not the realised random draw (0.146).",
  "The model reliably beat same-as-last-month (0.094). Its advantage over seasonal naive (0.083) is borderline: the interval excludes zero under the pre-registered seed but not under every seed (4.3). It did not beat the realised random list (0.146), which is one fixed list of 8 provinces (4.1). The block is descriptive only.")
R("G13", "13", "5.3 item 2", "   - In B1, which continued an episode, the model's edge over the last-month rule is small and not robust to the absolute target.\n   - In B2, which includes the start of an episode, the last-month rule failed, and the model's edge over it is reliable.",
  "   - In B1, which continued a surge, the model's edge over the last-month rule is small and not robust to the absolute target.\n   - In B2, which includes the start of a surge, the last-month rule failed, and the model's interval against it is above zero. The block is still descriptive under DSC3.")
R("G1", "13", "5.4 item 7", "7. **The random baseline is one draw.** In B2 it scored 0.146 against an expected 0.101. Judging DSC3 against it is strict, and this is stated rather than changed.",
  "7. **The random baseline is one fixed list.** As coded, the same 8 provinces form the random list in every month (4.1). In B2 it scored 0.146 against an expected 0.101. Judging DSC3 against it is strict, and this is stated rather than changed. A fresh draw each month, or the expected value, would have been a less noisy reference; neither was pre-registered.")
R("G16", "13", "5.4 new item 13", "12. **Earlier sightings of evaluation-period values,** disclosed in 11b, 3.11.2 item 8, could not be undone. No Stage C decision used B1 or B2 values.",
  "12. **Earlier sightings of evaluation-period values,** disclosed in 11b, 3.11.2 item 8, could not be undone. No Stage C decision used B1 or B2 values.\n13. **Many comparisons, no correction.** Each block compares the model with three baselines on two metrics, plus the *k* curve, horizon 2 and 13 sensitivity items. No correction for multiple comparisons was pre-registered. The pre-registered criteria (BSC2, DSC3) are each judged once per block, which limits the problem for the headline, but any single secondary interval that excludes zero should be read with this in mind.\n14. **Choices without a source.** Several design values are researcher's choices with no source in the literature opened: the list sizes, the tie rule, the cut-offs *t*, *a* and *b*, the selection tolerance and family order, the hyperparameter grids, the bootstrap settings and the feasibility thresholds. Each is labelled where it is set (Chapter 3), and most have a sensitivity check (Table 4.14); the grids and the selection rule do not, beyond reporting every family (4.6).")
R("G13", "13", "deviation 7", "it is labelled \"presentation of saved results; not a deployed system\" |",
  "it is labelled \"presentation of saved results; not a deployed system\" |\n| 7 | 10 Dec 2026 (critical review) | **Post-scoring diagnostic, not a result.** The month-block bootstrap was re-run with 50 seeds on the saved monthly rows (`stageG_bootstrap_seed_check.py`) to see whether any interval conclusion depends on the seed | The critical review asked whether every procedure is justified; the bootstrap settings are conventions | None. Reported intervals are unchanged. One secondary comparison (B2 vs seasonal naive) is now described as borderline |")
R("G13", "13", "V3 row", "Six deviations are logged (4.11.1)", "Seven deviations are logged (4.11.1)")
R("G13", "appendices.md", "Appendix D", "Done: 6 deviations (4.11.1)", "Done: 7 deviations (4.11.1)")
R("G13", "appendices.md", "Appendix A", "| Results display for the defence",
  "| Bootstrap seed check (post-scoring diagnostic; deviation 7) | `stageG_bootstrap_seed_check.py` | `stageG_bootstrap_seed_check.txt` |\n| Results display for the defence")
for k, p in F.items():
    open(p, "w", encoding="utf-8").write(T[k])
json.dump(log, open(LOG, "w"), indent=1, ensure_ascii=False)
print("stage G applied;", len(log))
