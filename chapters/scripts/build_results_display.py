"""Static results display for the course defence (Appendix F; deviation 6).
PRESENTATION OF SAVED RESULTS ONLY: reads saved Stage C output files, fits no model, issues no forecast.
The only arithmetic is averaging and counting rows of the saved CSVs; the averages are asserted to equal
the headline values printed in stageC2_scoring.txt (Table 4.5). Run: python -I build_results_display.py"""
import csv, html, os
CH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(CH, "scripts", "outputs")
DST = os.path.join(CH, "results_display")
os.makedirs(DST, exist_ok=True)
rd = lambda f: list(csv.DictReader(open(os.path.join(OUT, f))))
months = {b: rd(f"stageC2_months_{b}_h1.csv") for b in ("B1", "B2")}
kcurve = {b: rd(f"stageC2_kcurve_{b}_h1.csv") for b in ("B1", "B2")}
errs = {b: {r["province"]: r for r in rd(f"stageC2_errors_by_province_{b}_primary_h1.csv")} for b in ("B1", "B2")}
mean = lambda rows, c: sum(float(r[c]) for r in rows) / len(rows)
EXPECT = {"B1": (0.250, 0.198, 0.083, 0.083), "B2": (0.167, 0.094, 0.083, 0.146)}   # Table 4.5 / stageC2_scoring.txt
for b, exp in EXPECT.items():
    got = tuple(round(mean(months[b], c), 3) for c in ("precision", "base_same_as_last_month", "base_seasonal_naive", "base_no_spike"))
    assert got == exp, (b, got, exp)
SER = [("precision", "Model (logistic regression)", "--s1", ""), ("base_same_as_last_month", "Same as last month", "--s2", "6 4"),
       ("base_seasonal_naive", "Seasonal naive", "--s3", "2 3"), ("base_no_spike", "Random list (one fixed seeded list of 8)", "--s4", "8 3 2 3")]
KSER = [("model", *SER[0][1:]), ("last_month", *SER[1][1:]), ("seasonal", *SER[2][1:]), ("random", *SER[3][1:])]
W, H, L, Rm, T, B = 560, 260, 44, 150, 14, 34
def chart(rows, xkey, series, ymax, xlabels, ref=None, title=""):
    n = len(rows); xs = lambda i: L + i * (W - L - Rm) / (n - 1); ys = lambda v: T + (1 - v / ymax) * (H - T - B)
    s = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(title)}">']
    for g in [x / 10 for x in range(0, int(ymax * 10) + 1)]:
        s.append(f'<line x1="{L}" x2="{W-Rm}" y1="{ys(g):.1f}" y2="{ys(g):.1f}" class="grid"/><text x="{L-6}" y="{ys(g)+4:.1f}" class="ax" text-anchor="end">{g:.1f}</text>')
    for i, lab in enumerate(xlabels):
        if lab: s.append(f'<text x="{xs(i):.1f}" y="{H-B+16}" class="ax" text-anchor="middle">{lab}</text>')
    if ref is not None:
        s.append(f'<line x1="{L}" x2="{W-Rm}" y1="{ys(ref):.1f}" y2="{ys(ref):.1f}" class="ref"/><text x="{W-Rm+6}" y="{ys(ref)+4:.1f}" class="lab">expected random 0.101</text>')
    ends = []
    for col, name, var, dash in series:
        pts = [(xs(i), ys(float(r[col]))) for i, r in enumerate(rows)]
        d = " ".join(f"{'M' if i == 0 else 'L'}{x:.1f},{y:.1f}" for i, (x, y) in enumerate(pts))
        s.append(f'<path d="{d}" fill="none" stroke="var({var})" stroke-width="2" stroke-dasharray="{dash}" stroke-linejoin="round"/>')
        for (x, y), r in zip(pts, rows):
            s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="var({var})" stroke="var(--surface)" stroke-width="1.5"><title>{html.escape(name)}, {r[xkey]}: {float(r[col]):.3f}</title></circle>')
        ends.append([pts[-1][1], name, var])
    ends.sort();
    for i in range(1, len(ends)):
        ends[i][0] = max(ends[i][0], ends[i - 1][0] + 13)
    for y, name, var in ends:
        s.append(f'<text x="{W-Rm+6}" y="{y+4:.1f}" class="lab"><tspan fill="var({var})">■</tspan> {html.escape(name.split(" (")[0])}</text>')
    s.append("</svg>")
    return "\n".join(s)
def table(rows, cols, heads):
    h = "".join(f"<th>{c}</th>" for c in heads)
    b = "".join("<tr>" + "".join(f"<td>{r[c] if not c.startswith('_') else r[c]}</td>" for c in cols) + "</tr>" for r in rows)
    return f"<table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>"
f3 = lambda v: f"{float(v):.3f}"
parts = []
for b, lab in (("B1", "B1: December 2023 – November 2024"), ("B2", "B2: December 2025 – November 2026")):
    rows = months[b]
    xl = [r["tau"][:7] if i in (0, 3, 6, 9, 11) else "" for i, r in enumerate(rows)]
    tv = [{"tau": r["tau"][:7], **{c: f3(r[c]) for c, *_ in SER}, "broad": "broad rise" if r["broad"] == "1" else "calm"} for r in rows]
    parts.append(f"""<section><h3>{lab}</h3>
<p class="cap">Monthly precision@8 (share of the 8 listed provinces that were among the month's 8 fastest risers), horizon 1. Block means: model {EXPECT[b][0]:.3f}; same as last month {EXPECT[b][1]:.3f}; seasonal naive {EXPECT[b][2]:.3f}; random draw {EXPECT[b][3]:.3f}.</p>
{chart(rows, "tau", SER, 0.6, xl, ref=8/79, title=f"Monthly precision at 8, {b}")}
<details><summary>Table view</summary>{table(tv, ["tau"] + [c for c, *_ in SER] + ["broad"], ["Month", "Model", "Same as last month", "Seasonal naive", "Random draw", "Month type"])}</details></section>""")
kparts = []
for b in ("B1", "B2"):
    rows = kcurve[b]
    xl = [r["k"] if int(r["k"]) in (8, 12, 16, 20, 24, 28, 34, 37) else "" for r in rows]
    tv = [{"k": r["k"], **{c: f3(r[c]) for c, *_ in KSER}} for r in rows]
    kparts.append(f"""<section><h3>{b}: mean precision at list sizes 8 to 37</h3>
<p class="cap">Dependent comparisons on the same 12 months (Chapter 4, 4.4); not used for any success criterion.</p>
{chart(rows, "k", KSER, 0.6, xl, title=f"k curve {b}")}
<details><summary>Table view</summary>{table(tv, ["k"] + [c for c, *_ in KSER], ["k", "Model", "Same as last month", "Seasonal naive", "Random draw"])}</details></section>""")
prov = []
for p in errs["B1"]:
    a, c = errs["B1"][p], errs["B2"][p]
    pos = int(a["positives"]) + int(c["positives"]); caught = int(a["caught"]) + int(c["caught"])
    prov.append({"p": p, "pos": pos, "caught": caught, "missed": pos - caught, "listed": int(a["listed"]) + int(c["listed"]),
                 "tag": ", ".join(t for t, k in (("BARMM", "barmm"), ("long flat-run", "flat_run_province")) if a[k] == "True")})
prov.sort(key=lambda r: (-r["missed"], r["caught"], r["p"]))
tbl = table(prov[:20], ["p", "pos", "caught", "missed", "listed", "tag"], ["Province", "Times among the 8 fastest risers", "Caught by the list", "Missed", "Months listed", "Group"])
barmm = [r for r in prov if "BARMM" in r["tag"]]
page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Rice price spike ranking: results display (saved results only)</title>
<style>
.viz-root{{color-scheme:light;--surface:#ffffff;--text:#191919;--text2:#666666;--grid:#e6e6e6;--s1:#257de0;--s2:#f47230;--s3:#00b894;--s4:#f2a600;--warn:#8a5a00}}
@media (prefers-color-scheme: dark){{:root:where(:not([data-theme="light"])) .viz-root{{color-scheme:dark;--surface:#191919;--text:#efefef;--text2:#9c9c9c;--grid:#333333;--s1:#338ced;--s2:#e76624;--s3:#00a888;--s4:#d28e05;--warn:#f2c46b}}}}
:root[data-theme="dark"] .viz-root{{color-scheme:dark;--surface:#191919;--text:#efefef;--text2:#9c9c9c;--grid:#333333;--s1:#338ced;--s2:#e76624;--s3:#00a888;--s4:#d28e05;--warn:#f2c46b}}
body{{margin:0}} .viz-root{{background:var(--surface);color:var(--text);font:15px/1.5 system-ui,sans-serif;padding:24px;max-width:1180px;margin:auto}}
h1{{font-size:22px;margin:0 0 4px}} h2{{font-size:18px;margin:28px 0 8px}} h3{{font-size:15px;margin:8px 0}}
.banner{{border:1px solid var(--warn);color:var(--text);padding:10px 14px;border-radius:6px;margin:12px 0}}
.banner b{{color:var(--warn)}} .grid2{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,480px),1fr));gap:20px}}
.tiles{{display:flex;flex-wrap:wrap;gap:12px}} .tile{{border:1px solid var(--grid);border-radius:6px;padding:10px 14px;min-width:200px}}
.tile .v{{font-size:26px;font-weight:600}} .tile .s{{color:var(--text2);font-size:13px}}
svg{{width:100%;height:auto}} .grid{{stroke:var(--grid);stroke-width:1}} .ref{{stroke:var(--text2);stroke-width:1;stroke-dasharray:3 3}}
.ax{{fill:var(--text2);font-size:11px}} .lab{{fill:var(--text);font-size:11px}} .cap{{color:var(--text2);font-size:13px;margin:0}}
table{{border-collapse:collapse;font-size:13px;margin:8px 0}} th,td{{border-bottom:1px solid var(--grid);padding:4px 8px;text-align:left}}
footer{{color:var(--text2);font-size:12px;margin-top:28px}} summary{{cursor:pointer;color:var(--text2);font-size:13px}}
</style></head><body><div class="viz-root">
<h1>Ranking Philippine provinces by risk of a next-month rice price spike: results display</h1>
<div class="banner"><b>Presentation of saved results; not a deployed system.</b> This page reads the saved scoring outputs of the paper (Chapter 4). It fits no model, computes no new metric, and gives no list for any future month. Built by <code>build_results_display.py</code> (Appendix F; deviation 6).</div>
<div class="banner"><b>Verdict (pre-registered rules).</b> Business criterion BSC2 not met in either block; both blocks are <b>descriptive only</b> under the feasibility rule DSC3. Judged by average precision over the whole ranking, the model was reliably better than every baseline in both blocks. The ranking should not be used as an automatic release rule.<br><b>Approval deviation.</b> The written group approval that the pre-registration required before scoring was not given; scoring ran after the researchers' own Gate B checks passed (deviation 1).</div>
<h2>Headline (horizon 1, list of 8 provinces)</h2>
<div class="tiles">
<div class="tile"><div class="s">B1 model precision@8</div><div class="v">{EXPECT['B1'][0]:.3f}</div><div class="s">about 2.0 of 8 correct; same as last month {EXPECT['B1'][1]:.3f}</div></div>
<div class="tile"><div class="s">B2 model precision@8</div><div class="v">{EXPECT['B2'][0]:.3f}</div><div class="s">about 1.3 of 8 correct; same as last month {EXPECT['B2'][1]:.3f}</div></div>
<div class="tile"><div class="s">Random list, expected</div><div class="v">0.101</div><div class="s">8 of 79 provinces; realised draw B1 {EXPECT['B1'][3]:.3f}, B2 {EXPECT['B2'][3]:.3f}</div></div>
<div class="tile"><div class="s">BARMM positives caught</div><div class="v">{sum(r['caught'] for r in barmm)} of {sum(r['pos'] for r in barmm)}</div><div class="s">across both blocks; never listed</div></div>
</div>
<h2>Month by month</h2><div class="grid2">{''.join(parts)}</div>
<h2>List size (the k curve)</h2><div class="grid2">{''.join(kparts)}</div>
<h2>Provinces the list missed most often (both blocks)</h2>
<p class="cap">Counts from <code>stageC2_errors_by_province_B1_primary_h1.csv</code> and <code>_B2_primary_h1.csv</code>, added across the two blocks. Top 20 by misses. The paper requires this table to travel with any list (5.5).</p>
{tbl}
<footer>Source: Philippine Statistics Authority, OpenSTAT, table 2M4ARN01, latest update 1 December 2026, accessed 9 December 2026; calculations by the researchers. Values from saved outputs <code>stageC2_months_*_h1.csv</code>, <code>stageC2_kcurve_*_h1.csv</code>, <code>stageC2_errors_by_province_*_primary_h1.csv</code>. Hover a point for its value; each chart has a table view.</footer>
</div></body></html>"""
open(os.path.join(DST, "results_display.html"), "w", encoding="utf-8").write(page)
print("written results_display/results_display.html; block means asserted equal to Table 4.5")
