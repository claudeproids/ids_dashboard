"""Rice price ranking dashboard: static build step.

PRESENTATION OF SAVED RESULTS ONLY. This script reads the frozen outputs listed in
chapters/22_dashboard_value_manifest.md and writes one self-contained HTML file
(dashboard/index.html). It fits no model, produces no new monthly list, does not
run B3 and does not rescore anything. The only arithmetic is counting and
averaging rows of saved files; every such result is asserted against the value
printed in the saved text outputs (stageC2_scoring.txt, stageC4_derived.txt).

Run from anywhere (Python 3.9+, standard library only):
    python -I dashboard/build_dashboard.py
"""
import csv, hashlib, html, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                      # project root
CH = os.path.join(ROOT, "chapters")
OUT = os.path.join(CH, "scripts", "outputs")
PROS = os.path.join(CH, "prospective")
EDA = os.path.join(ROOT, "submission", "build_scripts")
# raw PSA table: project location first, then the copy kept in the code repository (data/raw/)
RAW = next((p for p in (os.path.join(ROOT, "uploads", "hearth", "544b2954-0413-4741-9293-907397fcdf2d"),
                        os.path.join(ROOT, "data", "raw", "544b2954-2M4ARN01.csv")) if os.path.exists(p)),
           os.path.join(ROOT, "data", "raw", "544b2954-2M4ARN01.csv"))
RAW_SHA = "7d1638cf28711717056fb0d1248ffb67ae61a70b7cb8699f5c87cbf780373bd9"   # 12_prereg_frozen.md line 126
SRC = os.path.join(HERE, "src")
DST = os.path.join(HERE, "index.html")

USED = {}   # relative path -> set of views; filled by rel()


def rel(path, view):
    r = os.path.relpath(path, ROOT).replace(os.sep, "/")
    USED.setdefault(r, set()).add(view)
    return r


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def rcsv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def close(a, b, tol=0.0005):
    return abs(float(a) - float(b)) <= tol


# ---------------------------------------------------------------- labels (manifest section 0)
TITLE = ("Ranking Philippine Provinces by Risk of the Largest Next-Month Rice Price Rises With Logistic "
         "Regression: Decision Support for NFA Buffer-Stock Release Review")
ROLE = ("Nonbinding decision support for the DA's review of release areas; not an allocation rule and "
        "not a deployed system.")
ATTR = ("Source: Philippine Statistics Authority, OpenSTAT, table 2M4ARN01, latest update 1 December 2026, "
        "accessed 9 December 2026; calculations by the researchers.")
LICENCE = "CC BY 4.0 per OpenSTAT Terms of Use; table metadata checked 11 Dec 2026"
BASE_NAMES = {"same_as_last_month": "Same as last month (persistence)",
              "seasonal_naive": "Seasonal naive",
              "no_spike": "Realised random list (one fixed list of 8)"}

# title check against the frozen front matter
# reference documents: checked and listed when present (the code repository carries only some of them)
FRONT = os.path.join(CH, "paper_parts", "front.md")
if os.path.exists(FRONT):
    front = open(FRONT, encoding="utf-8").read()
    assert "Ranking Philippine Provinces by Risk of the Largest Next-Month Rice Price Rises" in front, "title changed in front.md"
    rel(FRONT, "Title")
for _f, _v in (("22_dashboard_value_manifest.md", "Data contract"),
               ("21_stageL_review_report.md", "Guardrails, role line, open [VERIFY] items"),
               ("14_full_paper.md", "Limitations (5.4), licence (3.1.1)")):
    if os.path.exists(os.path.join(CH, _f)):
        rel(os.path.join(CH, _f), _v)

# ---------------------------------------------------------------- stageC2_scoring.txt
SCORING = os.path.join(OUT, "stageC2_scoring.txt")
rel(SCORING, "Evaluation")
txt = open(SCORING, encoding="utf-8").read().splitlines()

sections = {}   # (block, horizon) -> list of (lineno, text)
cur = None
for i, line in enumerate(txt, 1):
    m = re.match(r"==== C2 (PRIMARY \(h1\)|Horizon 2 \(sensitivity item 2\)): (B\d), selected logistic \{'C': ([\d.]+)\}", line)
    if m:
        cur = (m.group(2), "h1" if m.group(1).startswith("PRIMARY") else "h2")
        sections[cur] = {"C": float(m.group(3)), "lines": [], "start": i}
        continue
    if line.startswith("D1 option C") or line.startswith("---- Task 2"):
        cur = None
    if cur:
        sections[cur]["lines"].append((i, line))
assert set(sections) == {("B1", "h1"), ("B1", "h2"), ("B2", "h1"), ("B2", "h2")}, sections.keys()

NUM = r"([+-]?\d+\.\d+)"


def parse_section(sec):
    res = {"C": sec["C"], "baselines": [], "families": [], "dc07": [], "silhouette": [], "error_lines": []}
    for ln, line in sec["lines"]:
        m = re.search(rf"mean precision@8 {NUM} \(lift {NUM}\); mean AP {NUM} \(base rate {NUM}\)", line)
        if m and "family" not in line:
            res.update(precision=float(m.group(1)), lift=float(m.group(2)), ap=float(m.group(3)),
                       base_rate=float(m.group(4)), line_headline=ln)
        m = re.search(rf"vs (\w+)\s*: baseline precision {NUM}, AP {NUM}; mean diff {NUM}; .*?\[{NUM}, {NUM}\]; .*?(\d+)/(\d+)/(\d+)", line)
        if m:
            res["baselines"].append({"key": m.group(1), "name": BASE_NAMES[m.group(1)], "precision": float(m.group(2)),
                                     "ap": float(m.group(3)), "diff": float(m.group(4)), "lo": float(m.group(5)),
                                     "hi": float(m.group(6)), "won": int(m.group(7)), "tied": int(m.group(8)),
                                     "lost": int(m.group(9)), "line": ln})
        m = re.search(r"months with no positive in the top 8 \(BSC3\): (\d+) \[(.*?)\]", line)
        if m:
            res["no_hit"] = re.findall(r"'([\d-]+)'", m.group(2)); res["line_nohit"] = ln
        m = re.search(rf"(broad-rise|calm) months \((\d+)\): model {NUM}; last-month {NUM}; seasonal {NUM}; random {NUM}", line)
        if m:
            res["broad" if m.group(1) == "broad-rise" else "calm"] = {
                "n": int(m.group(2)), "model": float(m.group(3)), "last": float(m.group(4)),
                "seasonal": float(m.group(5)), "random": float(m.group(6)), "line": ln}
        m = re.search(rf"DSC3: .*?mean lift {NUM} vs null 95th pct {NUM} \((True|False)\); interval vs best baseline \((\w+)\) \[{NUM}, {NUM}\] excludes 0: (True|False) -> (DESCRIPTIVE ONLY|INFERENTIAL)", line)
        if m:
            res["dsc3"] = {"null95": float(m.group(2)), "lift_ok": m.group(3) == "True", "best": BASE_NAMES[m.group(4)],
                           "lo": float(m.group(5)), "hi": float(m.group(6)), "excludes0": m.group(7) == "True",
                           "verdict": m.group(8).lower(), "line": ln}
        m = re.search(r"BSC2 met .*?: (True|False)", line)
        if m:
            res["bsc2"] = {"met": m.group(1) == "True", "line": ln}
        m = re.search(r"AP-difference intervals: (.*)$", line)
        if m:
            res["ap_intervals"] = [{"name": BASE_NAMES[a], "lo": float(b), "hi": float(c)}
                                   for a, b, c in re.findall(rf"(\w+) \[{NUM}, {NUM}\]", m.group(1))]
            res["line_ap"] = ln
        m = re.search(rf"family (\w+) (\{{.*?\}}): mean precision@8 {NUM}, mean AP {NUM}", line)
        if m:
            res["families"].append({"family": m.group(1), "settings": m.group(2), "precision": float(m.group(3)),
                                    "ap": float(m.group(4)), "line": ln})
        m = re.search(rf"model above last-month at (\d+) of (\d+) k values; above seasonal at (\d+); above random at (\d+); mean precision across k {NUM}", line)
        if m:
            res["kcurve_summary"] = {"above_last": int(m.group(1)), "of": int(m.group(2)), "above_seasonal": int(m.group(3)),
                                     "above_random": int(m.group(4)), "mean_across_k": float(m.group(5)), "line": ln}
        m = re.search(rf"DC 07 list \(B2 only\) k=(\d+): model {NUM} vs DC07 {NUM}; diff interval \[{NUM}, {NUM}\]; months won/tied/lost (\d+)/(\d+)/(\d+)", line)
        if m:
            res["dc07"].append({"k": int(m.group(1)), "model": float(m.group(2)), "dc07": float(m.group(3)),
                                "lo": float(m.group(4)), "hi": float(m.group(5)), "won": int(m.group(6)),
                                "tied": int(m.group(7)), "lost": int(m.group(8)), "line": ln})
        m = re.search(rf"k-means B\d window: c=(\d+), silhouette {NUM}", line)
        if m:
            res["silhouette"].append({"c": int(m.group(1)), "s": float(m.group(2))})
        m = re.search(r"chosen c=(\d+)", line)
        if m:
            res["chosen_c"] = int(m.group(1))
        if re.match(r"\s+(most-missed provinces|provinces never positive|BARMM \(|long flat-run|all others|cluster \d)", line):
            res["error_lines"].append({"text": line.strip(), "line": ln})
    # selected logistic row (line "family logistic: selected setting (above)")
    for ln, line in sec["lines"]:
        if "family logistic: selected setting" in line:
            res["families"].insert(0, {"family": "logistic (selected)", "settings": "{'C': %g}" % sec["C"],
                                       "precision": res["precision"], "ap": res["ap"], "line": ln})
    return res


SC = {k: parse_section(v) for k, v in sections.items()}

# manifest section 1 expectations (headline, horizon 1)
EXPECT = {"B1": dict(precision=0.250, lift=0.149, ap=0.291, base=(0.198, 0.083, 0.083)),
          "B2": dict(precision=0.167, lift=0.065, ap=0.214, base=(0.094, 0.083, 0.146))}
for b, e in EXPECT.items():
    s = SC[(b, "h1")]
    assert (s["precision"], s["lift"], s["ap"]) == (e["precision"], e["lift"], e["ap"]), (b, s["precision"])
    assert tuple(x["precision"] for x in s["baselines"]) == e["base"], b
    assert s["bsc2"]["met"] is False and s["dsc3"]["verdict"] == "descriptive only", b
assert SC[("B1", "h1")]["no_hit"] == ["2024-09"] and SC[("B2", "h1")]["no_hit"] == ["2026-01"]
assert SC[("B2", "h2")]["C"] == 10.0
dc = {d["k"]: d for d in SC[("B2", "h1")]["dc07"]}
assert (dc[34]["model"], dc[34]["dc07"], dc[37]["model"], dc[37]["dc07"]) == (0.510, 0.436, 0.559, 0.459)

pooled = []
for i, line in enumerate(txt, 1):
    m = re.match(rf"D1 option C \(pooled 24 months, supplementary\) (h\d) vs (\w+): mean diff {NUM} \[{NUM}, {NUM}\]", line)
    if m:
        pooled.append({"h": m.group(1), "name": BASE_NAMES[m.group(2)], "diff": float(m.group(3)),
                       "lo": float(m.group(4)), "hi": float(m.group(5)), "line": i})

# ---------------------------------------------------------------- monthly rows, k curves
BLOCK_LABEL = {"B1": "B1: December 2023 – November 2024", "B2": "B2: December 2025 – November 2026"}
blocks = {}
for b in ("B1", "B2"):
    blocks[b] = {"label": BLOCK_LABEL[b]}
    for h in ("h1", "h2"):
        mp = os.path.join(OUT, f"stageC2_months_{b}_{h}.csv")
        kp = os.path.join(OUT, f"stageC2_kcurve_{b}_{h}.csv")
        rel(mp, "Evaluation"); rel(kp, "Evaluation")
        months = []
        for r in rcsv(mp):
            months.append({"tau": r["tau"][:7], "n_eval": int(r["n_eval"]), "positives": int(r["positives"]),
                           "precision": float(r["precision"]), "ap": float(r["avg_precision"]),
                           "last": float(r["base_same_as_last_month"]), "seasonal": float(r["base_seasonal_naive"]),
                           "random": float(r["base_no_spike"]), "broad": r["broad"] == "1",
                           "hits": round(float(r["precision"]) * 8)})
        kc = [{"k": int(r["k"]), "model": float(r["model"]), "ap": float(r["ap"]), "last": float(r["last_month"]),
               "seasonal": float(r["seasonal"]), "random": float(r["random"])} for r in rcsv(kp)]
        s = SC[(b, h)]
        # averaging saved rows must reproduce the printed means
        mean = lambda c: sum(m[c] for m in months) / len(months)
        assert close(mean("precision"), s["precision"]), (b, h)
        assert close(mean("ap"), s["ap"]), (b, h)
        for key, col in (("same_as_last_month", "last"), ("seasonal_naive", "seasonal"), ("no_spike", "random")):
            bl = next(x for x in s["baselines"] if x["key"] == key)
            assert close(mean(col), bl["precision"]), (b, h, key)
        assert len(kc) == 30 and kc[0]["k"] == 8 and kc[-1]["k"] == 37
        assert close(kc[0]["model"], s["precision"])
        assert close(sum(r["model"] for r in kc) / len(kc), s["kcurve_summary"]["mean_across_k"])
        lost = {col: [m["tau"] for m in months if m["precision"] < m[col]] for col in ("last", "seasonal", "random")}
        tied = {col: [m["tau"] for m in months if m["precision"] == m[col]] for col in ("last", "seasonal", "random")}
        blocks[b][h] = {**s, "months": months, "kcurve": kc, "lost": lost, "tied": tied,
                        "src_months": rel(mp, "Evaluation"), "src_k": rel(kp, "Evaluation")}

# months lost: cross-check with stageC4_derived.txt
DER = os.path.join(OUT, "stageC4_derived.txt")
rel(DER, "Evaluation")
der = open(DER, encoding="utf-8").read()
colmap = {"same_as_last_month": "last", "seasonal_naive": "seasonal", "no_spike": "random"}
for m in re.finditer(r"(B\d) (h\d) vs (\w+): lost (\d+) \[(.*?)\]", der):
    b, h, key, n, lst = m.groups()
    got = blocks[b][h]["lost"][colmap[key]]
    assert got == re.findall(r"'([\d-]+)'", lst), (b, h, key, got)
for m in re.finditer(r"(B\d) (h\d): k=8:[^\n]*? smallest margin over best baseline across k: ([+-][\d.]+) at k=(\d+)", der.replace("\n   ", " ")):
    blocks[m.group(1)][m.group(2)]["smallest_margin"] = {"margin": float(m.group(3)), "k": int(m.group(4))}
for b in ("B1", "B2"):
    for h in ("h1", "h2"):
        assert "smallest_margin" in blocks[b][h], (b, h)
both = re.search(r"Both blocks: most missed (.*)", der).group(1)

# ---------------------------------------------------------------- bootstrap seed check
SEED = os.path.join(OUT, "stageG_bootstrap_seed_check.txt")
rel(SEED, "Evaluation")
seed = []
for line in open(SEED, encoding="utf-8"):
    m = re.match(rf"(B\d) vs (\w+): seed 20261210 \[{NUM}, {NUM}\]; lower end {NUM} to {NUM}; upper end {NUM} to {NUM}; excludes 0 in (\d+) of (\d+) seeds", line)
    if m:
        seed.append({"block": m.group(1), "name": BASE_NAMES[m.group(2)], "lo": float(m.group(3)), "hi": float(m.group(4)),
                     "lo_min": float(m.group(5)), "lo_max": float(m.group(6)), "hi_min": float(m.group(7)),
                     "hi_max": float(m.group(8)), "excl": int(m.group(9)), "of": int(m.group(10))})
assert len(seed) == 6
for s in seed:   # the pre-registered-seed interval must equal the scoring file
    bl = next(x for x in blocks[s["block"]]["h1"]["baselines"] if x["name"] == s["name"])
    assert (bl["lo"], bl["hi"]) == (s["lo"], s["hi"]), s

# ---------------------------------------------------------------- errors by province
errors = {}
for b in ("B1", "B2"):
    p = os.path.join(OUT, f"stageC2_errors_by_province_{b}_primary_h1.csv")
    rel(p, "December 2026 list; Errors by province")
    rows = rcsv(p)
    assert len(rows) == 79
    errors[b] = {r["province"]: {"positives": int(r["positives"]), "listed": int(r["listed"]), "caught": int(r["caught"]),
                                 "false_alarms": int(r["false_alarms"]), "missed": int(r["missed"]), "cluster": int(r["cluster"]),
                                 "flat_run": r["flat_run_province"] == "True", "barmm": r["barmm"] == "True"} for r in rows}
    # group counts must equal the printed summary
    g = SC[(b, "h1")]["error_lines"]
    barmm = [v for v in errors[b].values() if v["barmm"]]
    bline = next(x["text"] for x in g if x["text"].startswith("BARMM"))
    assert f"positives {sum(v['positives'] for v in barmm)}, caught {sum(v['caught'] for v in barmm)}" in bline, (b, bline)
never_caught = sorted(p for p in errors["B1"] if errors["B1"][p]["caught"] + errors["B2"][p]["caught"] == 0
                      and errors["B1"][p]["positives"] + errors["B2"][p]["positives"] > 0)
for p in ("Guimaras", "Catanduanes", "Aurora", "Basilan", "Lanao del Sur", "Maguindanao", "Tawi-Tawi"):
    assert p in never_caught, p

# ---------------------------------------------------------------- Task 2 (exploratory)
task2 = {}
for b in ("B1", "B2"):
    p = os.path.join(OUT, f"stageC2_task2_{b}_h1_primary.csv")
    rel(p, "Evaluation (Task 2)")
    rows = rcsv(p)
    counts = {}
    for meth in ("persistence", "never", "lr_alarm_baserate", "lr_alarm_05"):
        a = [(int(r["actual"]), int(r[meth])) for r in rows]
        counts[meth] = {"hits": sum(1 for x, y in a if x and y), "misses": sum(1 for x, y in a if x and not y),
                        "false_alarms": sum(1 for x, y in a if not x and y), "calm": sum(1 for x, y in a if not x and not y)}
    task2[b] = {"rows": [{"tau": r["tau"], "share": float(r["share_at_target"]), "actual": int(r["actual"])} for r in rows],
                "counts": counts}
n_events = sum(r["actual"] for b in task2 for r in task2[b]["rows"])
assert n_events == 7, n_events
t2txt = "\n".join(txt)
for b in ("B1", "B2"):
    seg = t2txt.split(f"---- Task 2 (primary; a=3.17%, b=0.225) {b} h1")[1]
    for meth, c in task2[b]["counts"].items():
        m = re.search(rf"{meth}\s*: hits (\d+), misses (\d+), false alarms (\d+), correct calm (\d+)", seg)
        assert tuple(map(int, m.groups())) == (c["hits"], c["misses"], c["false_alarms"], c["calm"]), (b, meth)

# ---------------------------------------------------------------- sensitivity list
SENS = os.path.join(OUT, "stageC3_sensitivity.txt")
rel(SENS, "Evaluation (sensitivity)")
sens = {"B1": [], "B2": []}
curb = None
for i, line in enumerate(open(SENS, encoding="utf-8"), 1):
    m = re.match(r"==== C3 sensitivity list, (B\d)", line)
    if m:
        curb = m.group(1); continue
    if line.startswith("----"):
        curb = None
    if not curb:
        continue
    m = re.match(rf"\s+(PRIMARY \(reference\)|item .+?):?\s+model {NUM} \| last-month {NUM} \| seasonal {NUM} \| random {NUM}(?: \| months won vs last-month (\d+)/12)?", line)
    if m:
        lab = m.group(1).replace("(list size", "(list size").strip()
        sens[curb].append({"item": lab, "model": float(m.group(2)), "last": float(m.group(3)),
                           "seasonal": float(m.group(4)), "random": float(m.group(5)),
                           "won": int(m.group(6)) if m.group(6) else None, "line": i, "excluded": None})
        continue
    m = re.match(r"\s+\(block province-months excluded: (\d+)\)", line)
    if m and sens[curb]:
        sens[curb][-1]["excluded"] = int(m.group(1))
    m = re.match(r"\s+(item 12 .*)", line)
    if m:
        sens[curb].append({"item": m.group(1).strip(), "note": True, "line": i})
assert len(sens["B1"]) > 20 and len(sens["B2"]) > 20

# ---------------------------------------------------------------- December 2026 demonstration
RCSV = os.path.join(PROS, "ranking_2026-12_h1.csv")
RMETA = os.path.join(PROS, "ranking_2026-12_h1_meta.json")
RMD = os.path.join(PROS, "ranking_2026-12_h1.md")
for p in (RCSV, RMETA, RMD):
    rel(p, "December 2026 list")
meta = json.load(open(RMETA, encoding="utf-8"))
assert meta["latest_month"] == "2026-11" and meta["target_month"] == "2026-12" and meta["horizon"] == 1
assert meta["C"] == 0.01 and meta["n_train_rows"] == 7426 and meta["tag"] == "real"
# the copy in scripts/outputs must be byte-identical (ranking_2026-12_h1.md, record table)
assert sha(RCSV) == sha(os.path.join(OUT, "prospective_real_h1.csv"))

# region of each province, read from the structure of the raw PSA table (rows nested under region rows)
assert sha(RAW) == RAW_SHA, "raw data file hash differs from the frozen pre-registration"
rel(RAW, "Region filter; national price series")
raw = list(csv.reader(open(RAW, encoding="ascii"), delimiter=";"))
hdr = raw[2]
region, reg_of, national = None, {}, None
for r in raw[3:]:
    if len(r) < 2 or r[1] != "RICE, REGULAR-MILLED, 1 KG":
        continue
    depth = len(r[0]) - len(r[0].lstrip("."))
    name = r[0].lstrip(".")
    if depth == 0 and name == "Philippines":
        national = r
    elif depth == 2:
        region = name
    elif depth == 4:
        reg_of[name] = region

demo_rows = []
for r in rcsv(RCSV):
    p = r["province"]
    demo_rows.append({"rank": int(r["rank"]), "province": p, "region": reg_of[p],
                      "mom1": float(r["mom_l1"]), "mom2": float(r["mom_l2"]), "mom3": float(r["mom_l3"]),
                      "trail_run": float(r["trail_run"]), "extreme": float(r["extreme_flag"]) == 1.0,
                      "score": float(r["ranking_score"]), "top8": r["top8"] == "True",
                      "barmm": errors["B1"][p]["barmm"], "flat_run": errors["B1"][p]["flat_run"],
                      "never_caught": p in never_caught})
assert len(demo_rows) == 79 and sum(r["top8"] for r in demo_rows) == 8
assert [r["rank"] for r in demo_rows] == list(range(1, 80))
gap = demo_rows[7]["score"] - demo_rows[8]["score"]
assert gap < 0.0005, gap        # "ranks 8 and 9 differ by about 0.0001"

# ---------------------------------------------------------------- EDA
months_hdr = [(i, c) for i, c in enumerate(hdr) if re.match(r"^\d{4} [A-Z][a-z]+$", c) and not c.endswith("Annual")]
MON = {m: i + 1 for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August",
                                        "September", "October", "November", "December"])}
nat = []
for i, c in months_hdr:
    v = national[i]
    if v in (".", ".."):
        continue
    y, mname = c.split(" ")
    nat.append({"m": f"{y}-{MON[mname]:02d}", "p": float(v)})
natd = {x["m"]: x["p"] for x in nat}
assert natd["2025-11"] == 40.29 and natd["2026-04"] == 51.51, "national average check (manifest section 11)"
assert nat[-1]["m"] == "2026-11"

TEDA = os.path.join(EDA, "table_eda.json"); ESTATS = os.path.join(EDA, "eda_stats.txt")
rel(TEDA, "Price data"); rel(ESTATS, "Price data")
table_eda = json.load(open(TEDA, encoding="utf-8"))
estats = open(ESTATS, encoding="utf-8").read()
seg = estats.split("== MoM by calendar month")[1].split("==")[0]
cal = []
for line in seg.splitlines():
    m = re.match(r"\s*(\d+)\s+(-?[\d.]+)\s+(-?[\d.]+)\s+([\d.]+)\s+(\d+)", line)
    if m:
        cal.append({"m": int(m.group(1)), "mean": float(m.group(2)), "median": float(m.group(3)),
                    "sd": float(m.group(4)), "n": int(m.group(5))})
assert len(cal) == 12
medline = re.search(r"cross-province median price: first ([\d.]+) min ([\d.]+) (\S+) max ([\d.]+) (\S+) last ([\d.]+)", estats)
broad_whole = re.search(r"broad-rise months \(a=3.17%, b=0.225\), whole file: (\d+): \[(.*?)\]", der)
broad_months = re.findall(r"'([\d-]+)'", broad_whole.group(2))
assert len(broad_months) == int(broad_whole.group(1)) == 13
overlap = re.search(r"top-8 overlap between consecutive months \(whole file\): mean ([\d.]+) of 8; share of months with 0 overlap ([\d.]+)", der)

# ---------------------------------------------------------------- sources (with hashes)
VIEW_ORDER = ["Title", "Data contract", "Guardrails, role line, open [VERIFY] items", "Limitations (5.4), licence (3.1.1)",
              "December 2026 list", "Region filter; national price series", "Evaluation", "Evaluation (Task 2)",
              "Evaluation (sensitivity)", "December 2026 list; Errors by province", "Price data"]
sources = [{"path": p, "sha256": sha(os.path.join(ROOT, p)), "views": sorted(v)} for p, v in sorted(USED.items())]

DATA = {
    "title": TITLE, "role": ROLE, "attribution": ATTR, "licence": LICENCE,
    "raw": {"path": rel(RAW, "Region filter; national price series"), "sha256": RAW_SHA,
            "name": "544b2954-2M4ARN01.csv"},
    "demo": {"meta": meta, "rows": demo_rows, "gap8_9": gap, "src": rel(RCSV, "December 2026 list"),
             "src_meta": rel(RMETA, "December 2026 list"), "src_md": rel(RMD, "December 2026 list")},
    "blocks": blocks, "pooled": pooled, "seed": seed, "errors": errors, "never_caught": never_caught,
    "most_missed_both": both, "task2": task2, "sens": sens,
    "eda": {"national": nat, "table": table_eda, "calendar": cal, "broad_months": broad_months,
            "median_line": medline.groups() if medline else None,
            "overlap": overlap.groups() if overlap else None},
    "sources": sources,
}

payload = json.dumps(DATA, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
tpl = open(os.path.join(SRC, "template.html"), encoding="utf-8").read()
css = open(os.path.join(SRC, "styles.css"), encoding="utf-8").read()
js = open(os.path.join(SRC, "app.js"), encoding="utf-8").read()
import base64
font = os.path.join(SRC, "fonts", "manrope-latin.woff2")   # Manrope, SIL Open Font Licence 1.1 (Google Fonts)
css = css.replace("__MANROPE_WOFF2__", base64.b64encode(open(font, "rb").read()).decode("ascii"))
page = (tpl.replace("/*__CSS__*/", css).replace("/*__JS__*/", js).replace("__DATA__", payload)
           .replace("__TITLE__", html.escape(TITLE)))
with open(DST, "w", encoding="utf-8") as f:
    f.write(page)
print(f"written {os.path.relpath(DST, ROOT)} ({len(page)/1024:.0f} KB) from {len(sources)} source files; "
      "all derived counts and means asserted equal to the saved text outputs")
