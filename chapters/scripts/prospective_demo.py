"""PROSPECTIVE, NONBINDING DEMONSTRATION RANKING (not part of B1, B2 or B3; not a result of the paper).

Implements the monthly process described in 3.9 for ONE forecast date, using the frozen code unchanged
(rice_pipeline.py is imported, never edited):
  - target month tau = month after the latest published month; horizon 1 (primary) or 2 (sensitivity);
  - frozen settings: logistic regression, C as last selected in the paper (B2, h1: C = 0.01; h2: C = 10),
    13 features, regime flags R1-R5 (R6 excluded, Table 4.3), extreme-flag median/MAD from the B2 parameter
    window (no cleaning parameter is re-derived), k = 8 labels with tie rule and seed 20261210;
  - NO tuning. The only fitting is the monthly refit that 3.9 specifies: the scaler and coefficients are
    fitted on every target month published by the forecast date, exactly as score_blocks does.

To read real data it requires PROSPECTIVE_APPROVED=yes, because the group's instruction forbade refitting
and a refit is unavoidable (no fitted model was saved by design). Without it, only --synthetic runs.
Usage: python -I prospective_demo.py <csv> [--h 1|2]        python -I prospective_demo.py --synthetic"""
import importlib.util, os, sys, hashlib, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("rp", os.path.join(HERE, "rice_pipeline.py"))
rp = importlib.util.module_from_spec(spec); spec.loader.exec_module(rp)
FROZEN = {"rice_pipeline.py": "0483be06ee90f6f9015f4a78a6bf9b84e47e05e57144aeaa142ea41490edb438"}
for f, hsh in FROZEN.items():
    assert hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest() == hsh, f"{f} changed"
K, C_BY_H = 8, {1: 0.01, 2: 10.0}              # stageC1_selection.json, B2 (latest selection in the paper)

def run(P, h, tag):
    last = P.index.max()                                   # latest published month
    tau = last + pd.DateOffset(months=h)                   # target month
    forecast_month = last + pd.DateOffset(months=1)        # forecast date = first working day of this month
    ext = P.reindex(pd.date_range(P.index.min(), tau, freq="MS"))   # empty rows for unpublished months
    med, mad = rp.flag_params(rp.mom_of(P), "B2")          # frozen B2-window cleaning parameters
    rows = rp.build_rows(ext, h, med, mad, include_eo118=False)
    pub = rows["tau"] <= last                              # targets published by the forecast date
    assert rows.loc[pub, "y_mom"].notna().all() and rows.loc[rows["tau"] == tau, "y_mom"].isna().all()
    te = (rows["tau"] == tau).values
    assert (rows.loc[te, "info_month"] == last - pd.DateOffset(months=h - 1)).all()
    y, _ = rp.relative_labels(rows[pub].reset_index(drop=True), K, "random")
    tr = rows[pub].reset_index(drop=True)
    cols = rp.usable_columns(tr)
    make = [m for n, p, m in rp.model_grid() if n == "logistic" and p == {"C": C_BY_H[h]}][0]
    mdl = make().fit(tr[cols].fillna(0), y)
    s = mdl.predict_proba(rows.loc[te, cols].fillna(0))[:, 1]
    rng = np.random.default_rng(rp.SEED)
    order = np.lexsort((rng.random(len(s)), -s))           # same tie rule as the paper
    out = rows.loc[te, ["province", "mom_l1", "mom_l2", "mom_l3", "trail_run", "extreme_flag"]].reset_index(drop=True)
    out["ranking_score"] = s
    out = out.iloc[order].reset_index(drop=True); out.insert(0, "rank", range(1, len(out) + 1))
    out["top8"] = out["rank"] <= K
    meta = dict(tag=tag, latest_month=f"{last:%Y-%m}", target_month=f"{tau:%Y-%m}", horizon=h,
                forecast_date_month=f"{forecast_month:%Y-%m}", C=C_BY_H[h], train_target_months=f"{tr['tau'].min():%Y-%m}..{tr['tau'].max():%Y-%m}",
                n_train_rows=int(len(tr)), features=cols, flags_on=[c for c in cols if c.startswith("R") and rows.loc[te, c].iloc[0] == 1])
    return out, meta

if __name__ == "__main__":
    h = int(sys.argv[sys.argv.index("--h") + 1]) if "--h" in sys.argv else 1
    if "--synthetic" in sys.argv:
        P = rp.synthetic_panel(1); tag = "synthetic"
    else:
        assert os.environ.get("PROSPECTIVE_APPROVED") == "yes", "Real-data demonstration is locked until the group approves the refit."
        P = rp.load_panel(sys.argv[1]); tag = "real"
    out, meta = run(P, h, tag)
    dst = os.path.join(HERE, "outputs", f"prospective_{tag}_h{h}")
    out.to_csv(dst + ".csv", index=False); json.dump(meta, open(dst + ".json", "w"), indent=1, default=str)
    print(json.dumps(meta, default=str)); print(out.head(10).to_string())
