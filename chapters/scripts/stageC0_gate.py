"""Stage C, C0: Gate B checks and data-free calculations for the headline-k and selection-rule decisions.

Usage: python -I stageC0_gate.py <csv>
Reads the CSV only to hash its bytes. No price, label or metric from any month is computed here.
"""
import sys, os, re, hashlib, importlib.metadata as md
import numpy as np
from scipy.stats import hypergeom

HERE = os.path.dirname(os.path.abspath(__file__)); CH = os.path.dirname(HERE)
ok_all = True
def check(name, ok, detail=""):
    global ok_all
    ok_all &= bool(ok); print(f"[{'PASS' if ok else 'FAIL'}] {name}{': ' + detail if detail else ''}")
def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()

# G1 pre-registration hash
want = open(os.path.join(CH, "12_prereg_frozen.sha256")).read().split()[0]
check("G1 12_prereg_frozen.md matches its recorded SHA-256", sha(os.path.join(CH, "12_prereg_frozen.md")) == want, want[:16] + "...")
# G2 every file in the hash table
tab = re.findall(r"\| `([^`]+)` \| ([0-9a-f]{64}) \|", open(os.path.join(CH, "12_prereg_frozen.md")).read())
bad = []
for f, h in tab:
    p = sys.argv[1] if f.endswith(".csv") else os.path.join(CH, f)
    if sha(p) != h: bad.append(f)
check(f"G2 all {len(tab)} files in the pre-registration hash table match", not bad, ", ".join(bad) or "12 of 12")
# G3 software versions
vers = {"pandas": "3.0.5", "numpy": "2.5.3", "scikit-learn": "1.10.0", "scipy": "1.18.1"}
got = {k: md.version(k) for k in vers}
check("G3 software versions as pre-registered", got == vers and sys.version_info[:2] == (3, 13),
      f"Python {sys.version.split()[0]}, " + ", ".join(f"{k} {v}" for k, v in got.items()))
# G4 smoke test output
smk = open(os.path.join(HERE, "outputs", "stageB_smoke_test.txt")).read()
check("G4 smoke test saved with rc=0, 9 masking assertions and the real-data lock holding",
      "rc=0" in smk and "Masking assertions recorded: 9" in smk and "Real-data lock holds" in smk)
# G5 is the byte-identical re-run of stageB_params.py (done in the shell; see stageC0_gate.txt header)
# G6 lock in code and environment unset
src = open(os.path.join(HERE, "rice_pipeline.py")).read()
check("G6 real-data lock present in rice_pipeline.score_blocks and GATE_B_APPROVED unset in this process",
      'os.environ.get("GATE_B_APPROVED") == "yes"' in src and os.environ.get("GATE_B_APPROVED") is None)
# G9 no Stage C real-data output exists yet (score once)
existing = [f for f in os.listdir(os.path.join(HERE, "outputs")) if f.startswith("stageC") and not f.startswith("stageC_synthetic") and not f.startswith("stageC0")]
check("G9 no real-data Stage C output exists before scoring", not existing, ", ".join(existing) or "none")

# ---- data-free calculations (V1, V2): random ranking of 79 provinces with exactly k positives
print("\nData-free noise of mean precision@k over n one-month folds under random ranking (hypergeometric):")
rng = np.random.default_rng(20261210)
for k in (8, 16, 24, 34, 37):
    sd1 = hypergeom(79, k, k).std() / k
    for n in (12,):
        # probability that one random ranker's n-fold mean beats another's by at least 1/k (independent folds)
        a = hypergeom(79, k, k).rvs(size=(200000, n), random_state=rng).mean(axis=1) / k
        b = hypergeom(79, k, k).rvs(size=(200000, n), random_state=rng).mean(axis=1) / k
        p_gap = np.mean(a - b >= 1 / k)
        print(f"  k={k:2d}: SD of one month {sd1:.3f}; SD of {n}-month mean {sd1/np.sqrt(n):.3f}; "
              f"selection band 1/k = {1/k:.3f} = {1/k/(sd1*np.sqrt(2/n)):.1f} SD of a difference of two {n}-month means; "
              f"P(gap >= 1/k between two random rankers) = {p_gap:.4f}")
print("\nGATE B:", "ALL CHECKS PASS" if ok_all else "A CHECK FAILED -> STOP")
