"""Rice price-spike ranking pipeline (Chapter 3.3 to 3.8). Pre-registered design; see 12_prereg_frozen.md.

Safety rules built into the code:
* train_view() masks every month after a block's parameter window and records an assertion.
* fit_rows() asserts that no training target is later than the forecast cut-off.
* score_blocks() on REAL data refuses to run unless the environment variable GATE_B_APPROVED == "yes".
  The synthetic smoke test (stageB_smoke_test.py) uses synthetic=True and never touches real data.
"""
import os, re, math
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.pipeline import make_pipeline
from sklearn.metrics import average_precision_score

# ---------------- fixed design constants (pre-registered) ----------------
BLOCKS = {"B1": ("2023-12-01", "2024-11-01"), "B2": ("2025-12-01", "2026-11-01")}
PARAM_END = {"B1": "2023-10-01", "B2": "2025-10-01"}        # cleaning and design parameters
EVAL_MONTHS = set()
for a, b in BLOCKS.values():
    EVAL_MONTHS |= set(pd.date_range(a, b, freq="MS"))
SEED = 20261210
ASSERT_LOG = []

def _log(msg):
    ASSERT_LOG.append(msg); print("ASSERT OK:", msg)

# ---------------- data ----------------
def load_panel(csv):
    raw = pd.read_csv(csv, sep=";", skiprows=2, dtype=str, encoding="ascii", keep_default_na=False)
    mc = [c for c in raw.columns if re.match(r"^\d{4} [A-Z][a-z]+$", c) and not c.endswith("Annual")]
    rm = raw[raw["Commodity"] == "RICE, REGULAR-MILLED, 1 KG"]
    dots = rm["Geolocation"].str.len() - rm["Geolocation"].str.lstrip(".").str.len()
    name = rm["Geolocation"].str.lstrip(".")
    city = name.str.match(r"^City of ") | (name == "Zamboanga City")
    P = rm[(dots == 4) & ~city].set_index(name[(dots == 4) & ~city])[mc].apply(pd.to_numeric, errors="coerce").T
    P.index = pd.to_datetime(P.index, format="%Y %B")
    return P.dropna(axis=1, how="all").loc[:"2026-11-01"]

def synthetic_panel(seed=1):
    """Same shape as the real panel (107 months x 79 provinces); random-walk prices rounded to
    centavos, with a common monthly shock and occasional flat runs. Contains no real data."""
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2018-01-01", "2026-11-01", freq="MS")
    common = rng.normal(0.2, 2.0, len(idx))
    P = np.empty((len(idx), 79)); P[0] = rng.uniform(35, 45, 79)
    for t in range(1, len(idx)):
        step = 1 + (common[t] + rng.normal(0, 1.5, 79)) / 100
        hold = rng.random(79) < 0.12
        P[t] = np.where(hold, P[t - 1], P[t - 1] * step)
    return pd.DataFrame(np.round(P, 2), index=idx, columns=[f"SYN{j:02d}" for j in range(79)])

def train_view(df, block, end=None):
    """Rows up to the block's parameter window end (or an earlier end). Asserts that no row is in
    or after the block, and that the maximum date is within the window."""
    end = pd.Timestamp(end or PARAM_END[block])
    assert end <= pd.Timestamp(PARAM_END[block])
    v = df.loc[:end]
    first_eval = pd.Timestamp(BLOCKS[block][0])
    assert v.index.max() <= end and v.index.max() < first_eval
    own = set(pd.date_range(*BLOCKS[block], freq="MS"))
    assert not (set(v.index) & own)
    _log(f"train_view {block}: max date {v.index.max():%Y-%m} <= window end {end:%Y-%m}; no {block} month present")
    return v

# ---------------- cleaning-derived quantities (3.2) ----------------
def mom_of(P):
    return P.pct_change(fill_method=None) * 100

def trailing_run(P):
    same = P.eq(P.shift(1)) & P.notna() & P.shift(1).notna()
    out = np.zeros(P.shape); prev = np.zeros(P.shape[1])
    for t in range(P.shape[0]):
        prev = np.where(same.iloc[t].values, prev + 1, 1.0); out[t] = prev
    return pd.DataFrame(out, index=P.index, columns=P.columns)

def flag_params(mom, block, end=None):
    dev = mom.sub(mom.median(axis=1), axis=0)
    tr = train_view(dev, block, end)
    med = tr.median(); mad = (tr - med).abs().median()
    return med, mad

def extreme_flag(mom, med, mad, thr=3.5):
    dev = mom.sub(mom.median(axis=1), axis=0)
    return ((0.6745 * (dev - med) / mad.replace(0, np.nan)).abs() > thr).astype(float)

# ---------------- regime flags (3.5), by forecast month ----------------
def regime_table(index, include_eo118=False, shift=0):
    f = pd.DataFrame(0.0, index=index, columns=["R1_EO39_ceiling", "R2_EO62_tariff", "R3_emergency",
                                                "R4_import_suspension", "R5_EO105_mechanism"]
                     + (["R6_EO118_ceiling"] if include_eo118 else []))
    def on(col, months): f.loc[f.index.isin(pd.DatetimeIndex(months)), col] = 1.0
    on("R1_EO39_ceiling", ["2023-09-01", "2023-10-01"])
    on("R2_EO62_tariff", pd.date_range("2024-07-01", index.max(), freq="MS"))
    on("R3_emergency", pd.date_range("2025-03-01", index.max(), freq="MS"))
    on("R4_import_suspension", ["2025-09-01", "2025-10-01", "2025-12-01"])
    on("R5_EO105_mechanism", pd.date_range("2026-01-01", index.max(), freq="MS"))
    if include_eo118: on("R6_EO118_ceiling", ["2026-06-01"])
    return f.shift(shift).fillna(0.0) if shift else f

# ---------------- features (3.4) ----------------
FEATURES = ["mom_l1", "mom_l2", "mom_l3", "chg_3m", "chg_12m", "seasonal_same_month", "price_gap",
            "trail_run", "run_end", "extreme_flag", "month_median_mom", "moy_sin", "moy_cos"]

def build_rows(P, horizon, flag_med, flag_mad, include_eo118=False, regime_shift=0, use_log=False):
    """One row per (target month tau, province). Information month i = tau - horizon.
    Every feature uses months <= i, except month-of-year (calendar) and the seasonal feature,
    which uses tau - 12 <= i."""
    mom = mom_of(P) if not use_log else np.log(P / P.shift(1)) * 100
    trail = trailing_run(P)
    run_end = (P.ne(P.shift(1)) & P.shift(1).notna() & (trail.shift(1) >= 5)).astype(float)
    xf = extreme_flag(mom_of(P), flag_med, flag_mad)
    gap = np.log(P.div(P.median(axis=1), axis=0))
    ch3 = (P / P.shift(3) - 1) * 100; ch12 = (P / P.shift(12) - 1) * 100
    reg = regime_table(P.index, include_eo118, regime_shift)
    out = []
    for t_pos in range(len(P.index)):
        tau = P.index[t_pos]; i_pos = t_pos - horizon
        if i_pos < 12: continue                      # needs price at i-12, MoM at i-2 and MoM at tau-12
        i = P.index[i_pos]; f_month = P.index[t_pos - horizon + 1]   # forecast-date month
        d = pd.DataFrame({
            "tau": tau, "province": P.columns, "info_month": i,
            "mom_l1": mom.iloc[i_pos].values, "mom_l2": mom.iloc[i_pos - 1].values, "mom_l3": mom.iloc[i_pos - 2].values,
            "chg_3m": ch3.iloc[i_pos].values, "chg_12m": ch12.iloc[i_pos].values,
            "seasonal_same_month": mom.iloc[t_pos - 12].values,
            "price_gap": gap.iloc[i_pos].values, "trail_run": trail.iloc[i_pos].values,
            "run_end": run_end.iloc[i_pos].values, "extreme_flag": xf.iloc[i_pos].values,
            "month_median_mom": np.nanmedian(mom.iloc[i_pos].values),
            "moy_sin": math.sin(2 * math.pi * tau.month / 12), "moy_cos": math.cos(2 * math.pi * tau.month / 12),
            "y_mom": mom_of(P).iloc[t_pos].values})
        for c in reg.columns: d[c] = reg.loc[f_month, c]
        assert t_pos - 12 <= i_pos                   # seasonal feature is published by the forecast date
        out.append(d)
    return pd.concat(out, ignore_index=True)

# ---------------- targets (3.3) ----------------
def relative_labels(rows, k, tie_rule="random", seed=SEED):
    """Top-k provinces by y_mom within each target month. Ties at the k-th value:
    'random' (default: seeded random split, exactly k positives), 'include' (all tied are positive),
    'exclude' (no tied province is positive)."""
    rng = np.random.default_rng(seed)
    y = np.zeros(len(rows), dtype=int); tie_assigned = 0
    for tau, g in rows.groupby("tau"):
        v = g["y_mom"].values; order = np.argsort(-v, kind="mergesort")
        kth = v[order[k - 1]]
        above = g.index[v > kth]; tied = g.index[v == kth]; need = k - len(above)
        y[rows.index.get_indexer(above)] = 1
        if tie_rule == "include": y[rows.index.get_indexer(tied)] = 1
        elif tie_rule == "random":
            pick = rng.choice(tied, size=need, replace=False); y[rows.index.get_indexer(pick)] = 1
            if len(tied) > need: tie_assigned += need
    return y, tie_assigned

def absolute_labels(rows, t):
    return (rows["y_mom"].values >= t).astype(int)

# ---------------- models (3.7) ----------------
def model_grid(seed=SEED):
    g = []
    for C in (0.01, 0.1, 1.0, 10.0):
        g.append(("logistic", dict(C=C), lambda C=C: make_pipeline(StandardScaler(), LogisticRegression(C=C, max_iter=2000))))
    for d in (2, 3, 4, 6):
        for leaf in (20, 50, 100):
            g.append(("tree", dict(max_depth=d, min_samples_leaf=leaf),
                      lambda d=d, leaf=leaf: DecisionTreeClassifier(max_depth=d, min_samples_leaf=leaf, random_state=seed)))
    for n in (15, 31, 61, 121):
        for pca in (None, 5):
            g.append(("knn", dict(n_neighbors=n, pca=pca),
                      lambda n=n, pca=pca: make_pipeline(StandardScaler(), *( [PCA(n_components=pca, random_state=seed)] if pca else []),
                                                         KNeighborsClassifier(n_neighbors=n))))
    g.append(("naive_bayes", dict(), lambda: make_pipeline(StandardScaler(), GaussianNB())))
    for d in (3, 6, None):
        for leaf in (20, 50):
            g.append(("random_forest", dict(max_depth=d, min_samples_leaf=leaf),
                      lambda d=d, leaf=leaf: RandomForestClassifier(n_estimators=300, max_depth=d, min_samples_leaf=leaf,
                                                                    max_features="sqrt", random_state=seed, n_jobs=-1)))
    return g

SIMPLICITY = {"logistic": 0, "naive_bayes": 1, "tree": 2, "knn": 3, "random_forest": 4}

def usable_columns(train):
    """Feature columns with variation in the training rows (constant regime flags are dropped)."""
    cols = [c for c in FEATURES + [c for c in train.columns if c.startswith("R")] if c in train.columns]
    return [c for c in cols if train[c].nunique(dropna=True) > 1]

def fit_rows(rows, y, cutoff_tau, label):
    """Rows whose target month is published by the forecast date of the month being predicted."""
    m = rows["tau"] <= cutoff_tau
    assert rows.loc[m, "tau"].max() <= cutoff_tau
    return m

# ---------------- metrics (3.8) ----------------
def precision_at_k(scores, y, k, rng):
    order = np.lexsort((rng.random(len(scores)), -scores))     # ties broken by a seeded random key
    return y[order[:k]].sum() / k

def month_metrics(rows_m, scores, y, k, rng):
    p = precision_at_k(np.asarray(scores, float), y, k, rng)
    ap = average_precision_score(y, scores) if 0 < y.sum() < len(y) else np.nan
    return p, ap

def block_bootstrap(diffs, n=2000, seed=SEED):
    rng = np.random.default_rng(seed); d = np.asarray(diffs, float)
    means = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(n)]
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))

# ---------------- tuning (3.6) ----------------
def tune(rows, block, horizon, k, n_folds=12, grid=None, tie_rule="random"):
    """Time-ordered validation inside the parameter window only: the last n_folds target months
    whose information month is within the window are one-month folds; each fold trains on targets
    published by that fold's forecast date."""
    end = pd.Timestamp(PARAM_END[block])
    inwin = rows[rows["tau"] <= end].copy()
    assert inwin["tau"].max() <= end
    _log(f"tune {block} h{horizon}: max target month used {inwin['tau'].max():%Y-%m} <= {end:%Y-%m}")
    y, _ = relative_labels(inwin, k, tie_rule)
    months = sorted(inwin["tau"].unique())[-n_folds:]
    res = []
    for name, params, make in (grid or model_grid()):
        ps = []
        for tau in months:
            cutoff = tau - pd.DateOffset(months=horizon)
            tr = fit_rows(inwin, y, cutoff, name).values; te = (inwin["tau"] == tau).values
            cols = usable_columns(inwin[tr])
            mdl = make().fit(inwin.loc[tr, cols].fillna(0), y[tr])
            s = mdl.predict_proba(inwin.loc[te, cols].fillna(0))[:, 1]
            ps.append(precision_at_k(s, y[te], k, np.random.default_rng(SEED)))
        res.append((name, params, float(np.mean(ps))))
    return res

def select(res, k):
    """Highest mean validation precision@k; within 1/k of the best, prefer the simpler model family."""
    best = max(r[2] for r in res)
    near = [r for r in res if best - r[2] < 1.0 / k]
    return sorted(near, key=lambda r: (SIMPLICITY[r[0]], -r[2]))[0]

# ---------------- business-rule baseline from DC 07 Annex A-1 (B2 only; public from April 2025) ----------------
DC07_DIRECT = ["Cagayan", "Isabela", "Nueva Vizcaya", "Bulacan", "Nueva Ecija", "Batangas", "Laguna", "Oriental Mindoro",
               "Palawan", "Camarines Sur", "Camarines Norte", "Sorsogon", "Albay", "Masbate", "Capiz", "Iloilo", "Antique",
               "Negros Occidental", "Bohol", "Cebu", "Negros Oriental", "Samar", "Leyte", "Zamboanga Sibugay",
               "Zamboanga del Sur", "Zamboanga del Norte", "Davao del Norte", "Cotabato (North Cotabato)", "South Cotabato",
               "Sultan Kudarat", "Cavite", "Rizal", "Surigao del Norte", "Agusan del Norte"]          # 34 (file 05, 3c)
DC07_MAPPED = DC07_DIRECT + ["Occidental Mindoro", "Misamis Oriental", "Davao del Sur"]          # 37; mappings [VERIFY]

# ---------------- block scoring (Stage C only on real data) ----------------
def score_blocks(rows, block, horizon, k, make, synthetic, tie_rule="random"):
    if not synthetic:
        assert os.environ.get("GATE_B_APPROVED") == "yes", "Real-data scoring is locked until Gate B is approved."
    y, _ = relative_labels(rows, k, tie_rule)
    out = []
    for tau in pd.date_range(*BLOCKS[block], freq="MS"):
        cutoff = tau - pd.DateOffset(months=horizon)
        tr = fit_rows(rows, y, cutoff, "score").values; te = (rows["tau"] == tau).values
        if te.sum() == 0: continue
        cols = usable_columns(rows[tr])
        mdl = make().fit(rows.loc[tr, cols].fillna(0), y[tr])
        s = mdl.predict_proba(rows.loc[te, cols].fillna(0))[:, 1]
        rng = np.random.default_rng(SEED)
        p, ap = month_metrics(rows[te], s, y[te], k, rng)
        base = {}
        for bname, bs in (("same_as_last_month", rows.loc[te, "mom_l1"].values),
                          ("seasonal_naive", rows.loc[te, "seasonal_same_month"].values),
                          ("no_spike", np.zeros(te.sum()))) + (
                         (("dc07_list", rows.loc[te, "province"].isin(DC07_MAPPED if k == 37 else DC07_DIRECT).astype(float).values),)
                         if block == "B2" and k in (34, 37) else ()):
            base[bname] = precision_at_k(np.nan_to_num(bs, nan=-1e9), y[te], k, np.random.default_rng(SEED))
        out.append(dict(tau=tau, precision=p, avg_precision=ap, **{f"base_{b}": v for b, v in base.items()}))
    return pd.DataFrame(out)
