# ids_dashboard

Code for the study **"Ranking Philippine Provinces by Risk of the Largest Next-Month Rice Price Rises With Logistic Regression: Decision Support for NFA Buffer-Stock Release Review"**, together with the static results dashboard.

> Nonbinding decision support for the DA's review of release areas; not an allocation rule and not a deployed system.

The model, its settings and its results are frozen. This repository holds the code that produced them and the saved outputs the dashboard reads. The dashboard does not retrain, retune or rescore anything.

## Folder layout

The folders keep the same relative layout as the research project, so every script runs without path changes.

```
ids_dashboard/
├── dashboard/                     Static results dashboard
│   ├── build_dashboard.py         Build step: reads saved outputs, checks them, writes index.html
│   ├── src/                       template.html, styles.css, app.js, fonts/ (inlined by the build)
│   ├── index.html                 Built dashboard (one self-contained file, works offline)
│   ├── screenshots/               Desktop, tablet and mobile captures, light and dark
│   └── README.md                  Dashboard views, sources and interactions
├── chapters/
│   ├── scripts/                   Analysis pipeline and stage scripts (Python)
│   │   ├── rice_pipeline.py       Frozen pipeline (hash-checked by the stage scripts)
│   │   ├── stageA_* … stageC_*    Data checks, parameters, scoring, sensitivity
│   │   ├── prospective_demo.py    December 2026 demonstration list
│   │   ├── build_results_display.py  Older defence results page
│   │   ├── build_paper.py, build_refs.py, stage*_fix_*.py  Paper assembly and logged text fixes
│   │   └── outputs/               Saved outputs of the scoring run (the dashboard's inputs)
│   ├── prospective/               December 2026 demonstration list (csv, meta json, notes)
│   ├── 22_dashboard_value_manifest.md   Data contract: every value the dashboard may show
│   └── 21_stageL_review_report.md       Guardrails the dashboard follows
├── submission/build_scripts/      EDA and figure scripts for the ACM submission copy,
│                                  plus table_eda.json and eda_stats.txt used by the dashboard
└── data/
    ├── raw/544b2954-2M4ARN01.csv  PSA OpenSTAT table 2M4ARN01 (the study's input data)
    └── cleaned/                   Cleaned panel (Chapter 3.2): 79 provinces x 107 months
        ├── rice_regular_milled_79prov_2018-01_2026-11_cleaned.csv / .xlsx
        ├── README.md              Cleaning steps, data dictionary, checks against the paper
        └── scripts/               make_export.py, write_out.py (rebuild from the raw file)
```

Files with `synthetic` in their name under `chapters/scripts/outputs/` are pipeline tests on synthetic data. They are not results and the dashboard never reads them.

## Cleaned dataset

`data/cleaned/` holds the study panel after the cleaning steps in Chapter 3.2: 8,453 rows (79 provinces x 107 months, Jan 2018 to Nov 2026), long format, as CSV and XLSX. Prices are as published, with nothing imputed or corrected; runs of identical prices and extreme changes are flagged only. The XLSX adds a data dictionary and a verification sheet; all 20 checks against the paper's counts pass. `flag_whole_run_ge5_expost` looks ahead and is for description only, never a model feature. It is produced by the frozen `rice_pipeline.py`, and rebuilding it from the raw file gives an identical CSV (see `data/cleaned/README.md`).

## Run the dashboard

Needs Python 3.9 or later; standard library only.

```bash
python -I dashboard/build_dashboard.py     # rebuilds dashboard/index.html
```

Open `dashboard/index.html` in a browser, or serve it with `python -m http.server --directory dashboard 8000`. The build stops if any value it counts or averages differs from the saved text outputs, or if the raw data's SHA-256 differs from the frozen pre-registration (`7d1638cf…0373bd9`). See `dashboard/README.md` for the views and the source of each value.

## Run the analysis scripts

Needs Python 3.11+ with `pandas`, `numpy`, `scikit-learn` and `openpyxl` (for the xlsx checks). Most scripts take the raw data path as the first argument, for example:

```bash
python -I chapters/scripts/profile_regular_milled.py data/raw/544b2954-2M4ARN01.csv
python -I chapters/scripts/stageC4_derived.py data/raw/544b2954-2M4ARN01.csv
```

Notes:

- `rice_pipeline.py` is frozen. `prospective_demo.py` and `stageC0_gate.py` check its SHA-256 and stop if it has changed.
- The stage C scoring (`stageC_run.py`) was run once under the pre-registered plan. Re-running it is not needed to use the dashboard, and its outputs are already saved in `chapters/scripts/outputs/`.
- Some scripts expect project files that are not in this repository: the paper chapters (for example `12_prereg_frozen.md`, `paper_parts/`, `14_full_paper.md`) for the gate checks and paper assembly, the xlsx copy of the PSA table for `profile_quality_checks.py` and `stageA_xlsx_vs_csv.py`, and `/tmp/acm` working files for `submission/build_scripts/build_docx.py`. These scripts are kept as a record of how the paper was produced.

## Data and licence

Source: Philippine Statistics Authority, OpenSTAT, table 2M4ARN01, latest update 1 December 2026, accessed 9 December 2026; calculations by the researchers. The data are used under CC BY 4.0 per the OpenSTAT Terms of Use (table metadata checked 11 Dec 2026).
