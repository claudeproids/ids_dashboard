# Rice price ranking dashboard

A static, self-contained dashboard for the frozen study **"Ranking Philippine Provinces by Risk of the Largest Next-Month Rice Price Rises With Logistic Regression: Decision Support for NFA Buffer-Stock Release Review."**

Nonbinding decision support for the DA's review of release areas; not an allocation rule and not a deployed system.

The dashboard shows **saved results only**. It follows the data contract in `chapters/22_dashboard_value_manifest.md` and the guardrails in `chapters/21_stageL_review_report.md` (section 5). The build fits no model, makes no new monthly list, does not run B3 and changes no frozen file. There is no saved model artifact, so nothing is refit or rescored.

## Files

| Path | What it is |
|---|---|
| `dashboard/build_dashboard.py` | Build step (Python 3.9+, standard library only). Reads the saved outputs, checks them, writes `index.html`. |
| `dashboard/src/template.html`, `styles.css`, `app.js` | Page shell, styles (light and dark themes) and the client-side views. Inlined into `index.html` by the build. |
| `dashboard/src/fonts/manrope-latin.woff2` | Manrope (latin subset), SIL Open Font License 1.1. Inlined into `index.html` by the build. |
| `dashboard/index.html` | The built dashboard. One file, no network access; the font is embedded, no external libraries. |

## Setup and run

No install is needed beyond Python 3.9 or later.

```bash
# from the project root (the folder that contains chapters/, submission/ and uploads/)
python -I dashboard/build_dashboard.py
```

Then open `dashboard/index.html` in any current browser (double-click it, or `open dashboard/index.html` on macOS, `start dashboard\index.html` on Windows). It works offline from `file://`. To serve it instead:

```bash
python -m http.server --directory dashboard 8000   # then visit http://localhost:8000
```

The build stops with an `AssertionError` if:

- any mean or count it computes from saved rows differs from the value printed in `stageC2_scoring.txt` or `stageC4_derived.txt`;
- the headline values differ from the manifest (B1 0.250 / B2 0.167, baselines, verdicts, DC 07 values);
- the raw PSA file's SHA-256 differs from the frozen pre-registration (`7d1638cf…0373bd9`);
- the December 2026 list in `chapters/prospective/` differs from its copy in `scripts/outputs/prospective_real_h1.csv`.

## Views

| View | Content kind | Main sources |
|---|---|---|
| Overview | Observed results (B1, B2), data description | `stageC2_scoring.txt`, `stageC2_months_*_h1.csv`, raw PSA file (national row) |
| Latest ranking (December 2026) | Demonstration, not evaluated, with open [VERIFY] items | `chapters/prospective/ranking_2026-12_h1.{csv,json,md}`; error table from `stageC2_errors_by_province_*_primary_h1.csv`, `stageC4_derived.txt` |
| Evaluation | Observed (horizon 1) and sensitivity (horizon 2), diagnostic, exploratory | `stageC2_scoring.txt`, `stageC2_months_*`, `stageC2_kcurve_*`, `stageG_bootstrap_seed_check.txt`, `stageC2_task2_*_h1_primary.csv`, `stageC3_sensitivity.txt` |
| Errors by province | Observed | `stageC2_errors_by_province_B1/B2_primary_h1.csv`, `stageC2_scoring.txt` |
| Price data | Data description | raw PSA file (national row), `submission/build_scripts/table_eda.json`, `eda_stats.txt`, `stageC4_derived.txt` |
| Method & sources | Definitions, limitations, [VERIFY] items, every source file with its SHA-256 | `14_full_paper.md` 5.4, `21_stageL_review_report.md` 6 |

All output paths above are under `chapters/scripts/outputs/` unless stated. Every panel names its source file (and line numbers where the value comes from a text output). Files with `synthetic` in the name are never read.

## Interactions

- Theme toggle (light/dark). The first visit follows the system setting; a choice is remembered in `localStorage`.
- Latest ranking: search, region filter (regions read from the row nesting of the PSA table), group filter (never caught, BARMM, long flat-run), "Top 8 only", "Extreme November change", sortable columns, row selection by click or Enter for a province detail panel.
- Evaluation: block (B1/B2), horizon (1 primary / 2 sensitivity), list-size slider limited to the saved k = 8–37 curve, table views for charts.
- Errors by province: block (B1 + B2, B1, B2), search, group filter, sortable columns.
- Charts: hover, or focus and use the arrow keys (Home/End on line charts) to read values in a live text readout. Each chart has a text description and a table view or table next to it.

## What is static or not available

- No saved fitted model exists by design, so there is no "what if" scoring and no list for any month other than December 2026. The January 2027 run is blocked as coded and needs its own logged approval.
- The December 2026 list has no outcome yet. It will not be scored here; scoring follows the frozen B3 plan only.
- The errors-by-province table exists only for horizon 1; Task 2 is shown for horizon 1 (primary) only.
- Province price histories are not shown; the manifest lists only the national row and the latest three monthly changes per province.
- Re-run the build after any change to the source files; the page does not read files at run time.

## Design system

Version 2 of the layout came from a design pass in Lovable. Only its colour tokens, spacing and type scale were reused. Lovable was given no data files, and none of its code or values are in this build. Every number still comes from the saved outputs through `build_dashboard.py`.

- Type: Manrope. Body text is 16px with a line height of 1.6. Labels are 13 to 14px, and no text is smaller than 12px.
- Spacing: an 8px scale. Panels have 32px padding (24px on phones), with 24px gaps and a 24px corner radius.
- Colour: oklch tokens for the light and dark themes. Baselines in charts use both a colour and a dash pattern.
- Badges: one style throughout, a pill with a dot for each kind (observed, sensitivity, demonstration, data description, not met).
