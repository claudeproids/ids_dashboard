"""Stage C: tuning (C1), one-time scoring (C2) and the pre-registered sensitivity list (C3).

Usage:
  python -I stageC_run.py <csv | SYNTHETIC> tune     # C1: inside parameter windows only (no lock needed)
  python -I stageC_run.py <csv | SYNTHETIC> score    # C2: real data needs GATE_B_APPROVED=yes
  python -I stageC_run.py <csv | SYNTHETIC> sens     # C3: real data needs GATE_B_APPROVED=yes

Implements 12_prereg_frozen.md as clarified by 12b_prereg_amendment.md (pre-scoring, A3 specifications).
Uses rice_pipeline.py (hashed) for every pre-registered building block. Nothing here selects a model,
parameter or feature from an evaluation-block value: selection happens only in `tune`, whose rows are
restricted to target months <= the block's parameter-window end (asserted).
"""
import os, sys, json, time, warnings
warnings.filterwarnings("ignore", category=FutureWarning)   # scikit-learn 1.10: C -> alpha notice only
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from sklearn.metrics import average_precision_score, silhouette_score
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
import rice_pipeline as rp

SRC, PHASE = sys.argv[1], sys.argv[2]
SYN = SRC == "SYNTHETIC"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
TAG = "stageC_synthetic" if SYN else "stageC"
K = 8                                   # headline k (pre-registered default; kept in 12b, A1)
K_RANGE = range(8, 38)                  # 8..37
A_T2, B_T2 = 3.17, 0.225                # Task 2 cut-offs (B1 window)
A_T2_B2W, B_T2_B2W = 3.12, 0.238        # sensitivity item 13 (B2 window)
T_ABS = {2.64: 8, 1.34: 16, 0.67: 24}   # absolute target t -> matching list size k
NULL95_K8 = {12: 0.055, 24: 0.034, 9: 0.052, 6: 0.065}      # stageB_params.txt (data-free)
BARMM = ["Basilan", "Lanao del Sur", "Maguindanao", "Tawi-Tawi"]   # Sulu excluded (all "..")
OTHER_SEEDS = [20261211, 20261212, 20261213, 20261214, 20261215]
FAM_ORDER = ["logistic", "naive_bayes", "tree", "knn", "random_forest"]

P = rp.synthetic_panel(seed=1) if SYN else rp.load_panel(SRC)
MOM = rp.mom_of(P)
LOG = []
def say(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print(s, flush=True)

def lock():
    if not SYN:
        assert os.environ.get("GATE_B_APPROVED") == "yes", "Real-data scoring is locked until Gate B is approved."

def block_months(block):
    return list(pd.date_range(*rp.BLOCKS[block], freq="MS"))

def make_of(name, params):
    return [m for n, p, m in rp.model_grid() if n == name and p == params][0]

def rows_for(block, h, use_log=False, include_eo118=False, regime_shift=0, drop=None):
    med, mad = rp.flag_params(MOM, block)
    P_ = P.drop(columns=drop) if drop else P
    mom_ = rp.mom_of(P_)
    if drop:
        med, mad = med.drop(drop), mad.drop(drop)
    return rp.build_rows(P_, h, med, mad, include_eo118=include_eo118, regime_shift=regime_shift, use_log=use_log)

def ranked_list(scores, k):
    rng = np.random.default_rng(rp.SEED)
    order = np.lexsort((rng.random(len(scores)), -np.asarray(scores, float)))
    return order[:k]

def prec(scores, y, k):
    return y[ranked_list(scores, k)].sum() / k

def ap(scores, y):
    return average_precision_score(y, scores) if 0 < y.sum() < len(y) else np.nan

# ---------------------------------------------------------------- C1 tuning
def tune_full(rows, block, h, k=K, n_folds=12):
    """Same folds and precision as rp.tune; also records within-month AP (priority 2, tie-break only)
    and the validation probabilities (reliability table, description)."""
    end = pd.Timestamp(rp.PARAM_END[block])
    inwin = rows[rows["tau"] <= end].copy()
    assert inwin["tau"].max() <= end
    rp._log(f"tune_full {block} h{h}: max target month used {inwin['tau'].max():%Y-%m} <= {end:%Y-%m}")
    y, _ = rp.relative_labels(inwin, k, "random")
    months = sorted(inwin["tau"].unique())[-n_folds:]
    res = []
    for name, params, make in rp.model_grid():
        ps, aps, probs = [], [], []
        for tau in months:
            cutoff = tau - pd.DateOffset(months=h)
            tr = rp.fit_rows(inwin, y, cutoff, name).values; te = (inwin["tau"] == tau).values
            cols = rp.usable_columns(inwin[tr])
            mdl = make().fit(inwin.loc[tr, cols].fillna(0), y[tr])
            s = mdl.predict_proba(inwin.loc[te, cols].fillna(0))[:, 1]
            ps.append(rp.precision_at_k(s, y[te], k, np.random.default_rng(rp.SEED)))
            aps.append(ap(s, y[te])); probs.append(np.c_[s, y[te]])
        res.append(dict(family=name, params=params, mean_prec=float(np.mean(ps)), mean_ap=float(np.nanmean(aps)),
                        fold_prec=[float(x) for x in ps], probs=np.vstack(probs), folds=[f"{m:%Y-%m}" for m in months]))
    return res

def select_full(res, k=K):
    """rp.select rule; exact ties on mean precision within the chosen family broken by mean AP (12b, A2)."""
    sel = rp.select([(r["family"], r["params"], r["mean_prec"]) for r in res], k)
    fam = [r for r in res if r["family"] == sel[0] and r["mean_prec"] == sel[2]]
    if len(fam) > 1:
        top = max(r["mean_ap"] for r in fam)
        fam2 = [r for r in fam if r["mean_ap"] == top]
        assert len(fam2) == 1, "priority (1) and (2) both tie exactly: stop and report (12b, A2)"
        return fam2[0], True
    return [r for r in res if r["family"] == sel[0] and r["params"] == sel[1]][0], False

def phase_tune():
    sel_out = {}
    for block in ("B1", "B2"):
        for h in (1, 2):
            rows = rows_for(block, h)
            res = tune_full(rows, block, h)
            # consistency with the hashed rp.tune (precision only)
            chk = rp.tune(rows, block, h, K)
            assert all(abs(a[2] - b["mean_prec"]) < 1e-12 for a, b in zip(chk, res)), "tune_full != rp.tune"
            best, tiebreak = select_full(res)
            say(f"\n==== C1 tuning {block} h{h}: folds {res[0]['folds'][0]}..{res[0]['folds'][-1]} (12 one-month folds, inside window)")
            say(f"{'family':14s} {'params':38s} mean_prec@8  mean_AP")
            for r in res:
                say(f"{r['family']:14s} {str(r['params']):38s} {r['mean_prec']:.3f}       {r['mean_ap']:.3f}")
            best_overall = max(r["mean_prec"] for r in res)
            say(f"Best mean precision@8 (any setting): {best_overall:.3f}; band 1/k = {1/K:.3f}")
            say(f"SELECTED: {best['family']} {best['params']} mean precision@8 {best['mean_prec']:.3f}, mean AP {best['mean_ap']:.3f}"
                + ("  (AP tie-break used)" if tiebreak else ""))
            fam_best = {}
            for f in FAM_ORDER:
                fr = sorted([r for r in res if r["family"] == f], key=lambda r: (-r["mean_prec"], -r["mean_ap"]))[0]
                fam_best[f] = dict(params=fr["params"], mean_prec=fr["mean_prec"], mean_ap=fr["mean_ap"])
                say(f"  best in family {f}: {fr['params']} {fr['mean_prec']:.3f} / AP {fr['mean_ap']:.3f}; fold SD {np.std(fr['fold_prec'], ddof=1):.3f}")
            # reliability table (description only) for the selected setting
            pr = best["probs"]; bins = [0, 0.05, 0.10, 0.20, 0.40, 1.0001]
            say("  Reliability (validation folds, selected setting; not calibrated, description only):")
            for lo, hi in zip(bins[:-1], bins[1:]):
                m = (pr[:, 0] >= lo) & (pr[:, 0] < hi)
                if m.sum():
                    say(f"    predicted [{lo:.2f},{min(hi,1):.2f}): n={int(m.sum())}, mean predicted {pr[m,0].mean():.3f}, observed {pr[m,1].mean():.3f}")
            sel_out[f"{block}_h{h}"] = dict(family=best["family"], params=best["params"], val_prec=best["mean_prec"],
                                            val_ap=best["mean_ap"], family_best=fam_best,
                                            fold_prec=best["fold_prec"])
    # six folds (sensitivity item 12) -- tuning only, inside the window
    for block in ("B1", "B2"):
        rows = rows_for(block, 1)
        res6 = tune_full(rows, block, 1, n_folds=6)
        b6, _ = select_full(res6)
        say(f"Item 12 (six folds) {block} h1: selected {b6['family']} {b6['params']} (mean precision@8 {b6['mean_prec']:.3f})")
        sel_out[f"{block}_h1_sixfold"] = dict(family=b6["family"], params=b6["params"], val_prec=b6["mean_prec"])
    json.dump(sel_out, open(os.path.join(OUT, f"{TAG}1_selection.json"), "w"), indent=1, default=str)

# ---------------------------------------------------------------- C2 scoring helpers
def run_block(rows, y_train, block, h, make, drop_regime=False, origin_flags=False):
    """Expanding-window rolling origin; hyperparameters fixed. Returns per-month records with scores."""
    lock()
    recs = []
    for tau in block_months(block):
        cutoff = tau - pd.DateOffset(months=h)
        R = rows
        if origin_flags:                       # item 11: extreme-flag parameters from months published by the origin
            R = rows.copy()
            i_month = tau - pd.DateOffset(months=h)
            dev = MOM[R_cols(R)].sub(MOM[R_cols(R)].median(axis=1), axis=0).loc[:i_month]
            assert dev.index.max() <= i_month
            med = dev.median(); mad = (dev - med).abs().median()
            xf = rp.extreme_flag(MOM[R_cols(R)], med, mad)
            R["extreme_flag"] = [xf.at[im, pv] for im, pv in zip(R["info_month"], R["province"])]
        tr = rp.fit_rows(R, y_train, cutoff, "score").values; te = (R["tau"] == tau).values
        if te.sum() == 0: continue
        assert R.loc[tr, "tau"].max() <= cutoff
        cols = rp.usable_columns(R[tr])
        if drop_regime: cols = [c for c in cols if not c.startswith("R")]
        mdl = make().fit(R.loc[tr, cols].fillna(0), y_train[tr])
        s = mdl.predict_proba(R.loc[te, cols].fillna(0))[:, 1]
        recs.append(dict(tau=tau, idx=np.where(te)[0], scores=s, provinces=R.loc[te, "province"].values,
                         y_mom=R.loc[te, "y_mom"].values, mom_l1=R.loc[te, "mom_l1"].values,
                         seas=R.loc[te, "seasonal_same_month"].values))
    return recs

def R_cols(R):
    return list(pd.unique(R["province"]))

BASES = ("same_as_last_month", "seasonal_naive", "no_spike")
def base_scores(rec, name, k=None, block=None):
    if name == "same_as_last_month": return np.nan_to_num(rec["mom_l1"], nan=-1e9)
    if name == "seasonal_naive": return np.nan_to_num(rec["seas"], nan=-1e9)
    if name == "no_spike": return np.zeros(len(rec["scores"]))
    if name == "dc07_list":
        lst = rp.DC07_MAPPED if k == 37 else rp.DC07_DIRECT
        return np.isin(rec["provinces"], lst).astype(float)

def evaluate(recs, y_eval_full, k, block, keep=None, extra_bases=()):
    """Per-month metrics; y_eval_full is indexed like rows. keep: optional boolean mask over rows
    (evaluation-only exclusions)."""
    out = []
    for rec in recs:
        idx = rec["idx"]; m = np.ones(len(idx), bool) if keep is None else keep[idx]
        y = y_eval_full[idx][m]; s = rec["scores"][m]
        row = dict(tau=rec["tau"], n_eval=int(m.sum()), positives=int(y.sum()),
                   precision=prec(s, y, k), avg_precision=ap(s, y))
        for b in BASES + tuple(extra_bases):
            bs = base_scores(rec, b, k, block)[m]
            row[f"base_{b}"] = prec(bs, y, k); row[f"ap_{b}"] = ap(bs, y)
        out.append(row)
    return pd.DataFrame(out)

def broad_flags(a=A_T2, b=B_T2):
    share = (MOM >= a).mean(axis=1)      # provinces with a MoM value; panel is complete after month 1
    return share, (share > b).astype(int)

def summarise(df, k, label, block, bases=BASES, null95=None):
    s = k / 79
    say(f"\n---- {label}: {block}, k={k}, months={len(df)}")
    say(f"mean precision@{k} {df['precision'].mean():.3f} (lift {df['precision'].mean()-s:+.3f}); "
        f"mean AP {df['avg_precision'].mean():.3f} (base rate {s:.3f})")
    for b in bases:
        d = df["precision"] - df[f"base_{b}"]
        lo, hi = rp.block_bootstrap(d.values)
        w, t, l = int((d > 0).sum()), int((d == 0).sum()), int((d < 0).sum())
        say(f"  vs {b:20s}: baseline precision {df[f'base_{b}'].mean():.3f}, AP {df[f'ap_{b}'].mean():.3f}; "
            f"mean diff {d.mean():+.3f}; D1 option A (per-block bootstrap 95%) [{lo:+.3f}, {hi:+.3f}]; "
            f"D1 option B (months won/tied/lost) {w}/{t}/{l}")
    zero = df.loc[df["precision"] == 0, "tau"].dt.strftime("%Y-%m").tolist()
    say(f"  months with no positive in the top {k} (BSC3): {len(zero)} {zero}")
    return df

# ---------------------------------------------------------------- errors by province / cluster
def province_summaries(block):
    end = pd.Timestamp(rp.PARAM_END[block])
    m = rp.train_view(MOM, block).loc["2018-02-01":]
    gap = rp.train_view(np.log(P.div(P.median(axis=1), axis=0)), block)
    trail = rp.train_view(rp.trailing_run(P), block)
    X = pd.DataFrame({"mean_mom": m.mean(), "sd_mom": m.std(), "zero_share": (m == 0).mean(), "mean_gap": gap.mean()})
    return X, (trail.max() >= 5)

def clusters(block):
    X, flat = province_summaries(block)
    Z = StandardScaler().fit_transform(X.values)
    best = None
    for c in (3, 4, 5):
        lab = KMeans(n_clusters=c, n_init=10, random_state=rp.SEED).fit_predict(Z)
        sil = silhouette_score(Z, lab)
        say(f"  k-means {block} window: c={c}, silhouette {sil:.3f}")
        if best is None or sil > best[1]: best = (c, sil, lab)
    say(f"  chosen c={best[0]} (highest silhouette)")
    return pd.Series(best[2], index=X.index), flat, X

def errors_by_province(recs, y_full, k, block, label):
    rows = []
    for rec in recs:
        y = y_full[rec["idx"]]; lst = np.zeros(len(y), bool); lst[ranked_list(rec["scores"], k)] = True
        for pv, yy, ll in zip(rec["provinces"], y, lst):
            rows.append(dict(province=pv, pos=yy, listed=ll))
    tmp = pd.DataFrame(rows); tmp["caught"] = tmp["pos"] & tmp["listed"]; tmp["false_alarm"] = (~tmp["pos"].astype(bool)) & tmp["listed"]
    E = tmp.groupby("province").agg(positives=("pos", "sum"), listed=("listed", "sum"), caught=("caught", "sum"),
                                    false_alarms=("false_alarm", "sum"))
    E["missed"] = E["positives"] - E["caught"]
    cl, flat, X = clusters(block)
    E["cluster"] = cl; E["flat_run_province"] = flat; E["barmm"] = E.index.isin(BARMM)
    E.to_csv(os.path.join(OUT, f"{TAG}2_errors_by_province_{block}_{label}.csv"))
    say(f"\n---- Errors by province ({label}, {block}, k={k}); full table in CSV")
    top = E.sort_values(["missed", "positives"], ascending=False).head(8)
    say("  most-missed provinces: " + "; ".join(f"{i} missed {int(r.missed)} of {int(r.positives)}" for i, r in top.iterrows()))
    say(f"  provinces never positive: {int((E['positives']==0).sum())}; never listed: {int((E['listed']==0).sum())}")
    for grp, m in (("BARMM", E["barmm"]), ("long flat-run provinces", E["flat_run_province"]), ("all others", ~(E["barmm"] | E["flat_run_province"]))):
        g = E[m]; pos = int(g["positives"].sum()); c = int(g["caught"].sum())
        say(f"  {grp} ({len(g)} provinces): positives {pos}, caught {c} ({(c/pos if pos else float('nan')):.2f}), "
            f"listed {int(g['listed'].sum())}, false alarms {int(g['false_alarms'].sum())}")
    if E["barmm"].any():
        say("  BARMM rows: " + "; ".join(f"{i}: pos {int(r.positives)}, caught {int(r.caught)}, listed {int(r.listed)}" for i, r in E[E['barmm']].iterrows()))
    for c, g in E.groupby("cluster"):
        pos = int(g["positives"].sum()); cc = int(g["caught"].sum())
        say(f"  cluster {c} ({len(g)} provinces; mean training MoM {X.loc[g.index,'mean_mom'].mean():.2f}%, zero share {X.loc[g.index,'zero_share'].mean():.2f}): "
            f"positives {pos}, caught {cc} ({(cc/pos if pos else float('nan')):.2f}), listed {int(g['listed'].sum())}")
    return E

# ---------------------------------------------------------------- Task 2
def task2(block, h, a=A_T2, b=B_T2, label="primary"):
    lock()
    share, broad = broad_flags(a, b)
    med = MOM.median(axis=1)
    months = block_months(block)
    say(f"\n---- Task 2 ({label}; a={a}%, b={b}) {block} h{h}")
    tab = []
    for tau in months:
        i = tau - pd.DateOffset(months=h)
        # logistic regression (exploratory, appendix): trained on target months published by the forecast date
        tgt = [t for t in MOM.index if t <= i and (t - pd.DateOffset(months=h)) >= pd.Timestamp("2018-02-01")]
        Xtr = np.c_[[share[t - pd.DateOffset(months=h)] for t in tgt], [med[t - pd.DateOffset(months=h)] for t in tgt]]
        ytr = np.array([broad[t] for t in tgt])
        if 0 < ytr.sum() < len(ytr):
            lr = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=2000)).fit(Xtr, ytr)
            p = lr.predict_proba([[share[i], med[i]]])[0, 1]
        else:
            p = float(ytr.mean())                     # no event in training: model not fitted; probability = base rate
        base = ytr.mean()
        tab.append(dict(tau=f"{tau:%Y-%m}", share_at_target=round(float(share[tau]), 3), actual=int(broad[tau]),
                        persistence=int(broad[i]), never=0, lr_prob=round(float(p), 3),
                        lr_alarm_baserate=int(p > base), lr_alarm_05=int(p > 0.5), train_events=int(ytr.sum()), train_months=len(ytr)))
    T = pd.DataFrame(tab)
    for c in ("persistence", "never", "lr_alarm_baserate", "lr_alarm_05"):
        hit = int(((T[c] == 1) & (T.actual == 1)).sum()); miss = int(((T[c] == 0) & (T.actual == 1)).sum())
        fa = int(((T[c] == 1) & (T.actual == 0)).sum()); cn = int(((T[c] == 0) & (T.actual == 0)).sum())
        say(f"  {c:18s}: hits {hit}, misses {miss}, false alarms {fa}, correct calm {cn}")
    say(T.to_string(index=False))
    T.to_csv(os.path.join(OUT, f"{TAG}2_task2_{block}_h{h}_{label}.csv"), index=False)
    return T

# ---------------------------------------------------------------- C2
def phase_score():
    lock()
    sel = json.load(open(os.path.join(OUT, f"{TAG}1_selection.json")))
    _, broad = broad_flags()
    pooled = {}
    for block in ("B1", "B2"):
        for h in (1, 2):
            S = sel[f"{block}_h{h}"]; make = make_of(S["family"], S["params"])
            rows = rows_for(block, h)
            y, _ = rp.relative_labels(rows, K, "random")
            recs = run_block(rows, y, block, h, make)
            df = evaluate(recs, y, K, block)
            # consistency with hashed rp.score_blocks
            chk = rp.score_blocks(rows, block, h, K, make, synthetic=SYN)
            assert np.allclose(chk["precision"].values, df["precision"].values), "evaluate != rp.score_blocks"
            for b in BASES: assert np.allclose(chk[f"base_{b}"].values, df[f"base_{b}"].values)
            label = "PRIMARY (h1)" if h == 1 else "Horizon 2 (sensitivity item 2)"
            say(f"\n==== C2 {label}: {block}, selected {S['family']} {S['params']}")
            summarise(df, K, label, block)
            # broad-rise / calm split (target month, evaluation stratification)
            df["broad"] = [int(broad[t]) for t in df["tau"]]
            for v, nm in ((1, "broad-rise"), (0, "calm")):
                g = df[df["broad"] == v]
                if len(g):
                    say(f"  {nm} months ({len(g)}): model {g['precision'].mean():.3f}; last-month {g['base_same_as_last_month'].mean():.3f}; "
                        f"seasonal {g['base_seasonal_naive'].mean():.3f}; random {g['base_no_spike'].mean():.3f}")
                else:
                    say(f"  {nm} months: none")
            # DSC3
            n_ev = int((df["n_eval"] >= 75).sum()); lift = df["precision"].mean() - K / 79
            best_b = max(BASES, key=lambda b: df[f"base_{b}"].mean())
            lo, hi = rp.block_bootstrap((df["precision"] - df[f"base_{best_b}"]).values)
            c1, c2, c3 = n_ev >= 10, lift > NULL95_K8.get(len(df), np.nan), lo > 0 or hi < 0
            say(f"  DSC3: evaluable months {n_ev}/12 ({c1}); mean lift {lift:+.3f} vs null 95th pct {NULL95_K8.get(len(df))} ({c2}); "
                f"interval vs best baseline ({best_b}) [{lo:+.3f}, {hi:+.3f}] excludes 0: {c3} -> "
                f"{'INFERENTIAL' if (c1 and c2 and c3) else 'DESCRIPTIVE ONLY'}")
            # BSC2 / DSC1 against every baseline
            bsc2 = all((df["precision"].mean() > df[f"base_{b}"].mean()) and rp.block_bootstrap((df["precision"] - df[f"base_{b}"]).values)[0] > 0 for b in BASES)
            dsc1 = (df["avg_precision"].mean() > K / 79) and all(df["avg_precision"].mean() > df[f"ap_{b}"].mean() for b in BASES)
            ap_iv = {b: rp.block_bootstrap((df["avg_precision"] - df[f"ap_{b}"]).values) for b in BASES}
            say(f"  BSC2 met (beats every baseline, per-block interval above 0): {bsc2}")
            say(f"  DSC1 point condition met (mean AP above s and every baseline): {dsc1}; AP-difference intervals: "
                + "; ".join(f"{b} [{v[0]:+.3f}, {v[1]:+.3f}]" for b, v in ap_iv.items()))
            # month table
            mt = df.copy(); mt["tau"] = mt["tau"].dt.strftime("%Y-%m")
            say(mt[["tau", "positives", "precision", "avg_precision", "base_same_as_last_month", "base_seasonal_naive", "base_no_spike", "broad"]].round(3).to_string(index=False))
            df.to_csv(os.path.join(OUT, f"{TAG}2_months_{block}_h{h}.csv"), index=False)
            pooled.setdefault(h, []).append(df)
            if h == 1:
                errors_by_province(recs, y, K, block, "primary_h1")
            # best setting of every other family (secondary; not used for selection)
            for f in FAM_ORDER:
                fb = S["family_best"][f]
                if f == S["family"] and fb["params"] == S["params"]:
                    say(f"  family {f}: selected setting (above)"); continue
                r2 = run_block(rows, y, block, h, make_of(f, fb["params"]))
                d2 = evaluate(r2, y, K, block)
                say(f"  family {f} {fb['params']}: mean precision@8 {d2['precision'].mean():.3f}, mean AP {d2['avg_precision'].mean():.3f}")
            # k curve (retrained at each k; selected family and hyperparameters fixed)
            curve = []
            for k in K_RANGE:
                yk, _ = rp.relative_labels(rows, k, "random")
                rk = run_block(rows, yk, block, h, make)
                extra = ("dc07_list",) if (block == "B2" and k in (34, 37)) else ()
                dk = evaluate(rk, yk, k, block, extra_bases=extra)
                row = dict(k=k, model=dk["precision"].mean(), lift=dk["precision"].mean() - k / 79,
                           ap=dk["avg_precision"].mean(), last_month=dk["base_same_as_last_month"].mean(),
                           seasonal=dk["base_seasonal_naive"].mean(), random=dk["base_no_spike"].mean())
                if extra:
                    d = dk["precision"] - dk["base_dc07_list"]; lo, hi = rp.block_bootstrap(d.values)
                    row.update(dc07=dk["base_dc07_list"].mean(), dc07_diff_lo=lo, dc07_diff_hi=hi,
                               dc07_won=int((d > 0).sum()), dc07_tied=int((d == 0).sum()), dc07_lost=int((d < 0).sum()))
                curve.append(row)
            C = pd.DataFrame(curve)
            C.to_csv(os.path.join(OUT, f"{TAG}2_kcurve_{block}_h{h}.csv"), index=False)
            say(f"  k curve {block} h{h} (k: model / last-month / seasonal / random):")
            say("   " + "; ".join(f"{int(r.k)}: {r.model:.3f}/{r.last_month:.3f}/{r.seasonal:.3f}/{r.random:.3f}" for r in C.itertuples()))
            say(f"  k curve: model above last-month at {int((C.model > C.last_month).sum())} of {len(C)} k values; above seasonal at "
                f"{int((C.model > C.seasonal).sum())}; above random at {int((C.model > C.random).sum())}; mean precision across k {C.model.mean():.3f}")
            if block == "B2":
                for _, r in C[C.k.isin([34, 37])].iterrows():
                    say(f"  DC 07 list (B2 only) k={int(r.k)}: model {r.model:.3f} vs DC07 {r.dc07:.3f}; diff interval [{r.dc07_diff_lo:+.3f}, {r.dc07_diff_hi:+.3f}]; "
                        f"months won/tied/lost {int(r.dc07_won)}/{int(r.dc07_tied)}/{int(r.dc07_lost)}")
    # D1 option C: pooled 24 months (supplementary)
    for h, dfs in pooled.items():
        D = pd.concat(dfs)
        for b in BASES:
            d = D["precision"] - D[f"base_{b}"]; lo, hi = rp.block_bootstrap(d.values)
            say(f"D1 option C (pooled 24 months, supplementary) h{h} vs {b}: mean diff {d.mean():+.3f} [{lo:+.3f}, {hi:+.3f}]")
    for block in ("B1", "B2"):
        for h in (1, 2):
            task2(block, h)

# ---------------------------------------------------------------- C3
def phase_sens():
    lock()
    sel = json.load(open(os.path.join(OUT, f"{TAG}1_selection.json")))
    h = 1
    def line(lbl, df, k=K):
        say(f"  {lbl:58s} model {df['precision'].mean():.3f} | last-month {df['base_same_as_last_month'].mean():.3f} | "
            f"seasonal {df['base_seasonal_naive'].mean():.3f} | random {df['base_no_spike'].mean():.3f} | months won vs last-month "
            f"{int((df['precision'] > df['base_same_as_last_month']).sum())}/12")
    for block in ("B1", "B2"):
        S = sel[f"{block}_h1"]; make = make_of(S["family"], S["params"])
        say(f"\n==== C3 sensitivity list, {block}, h1, k={K}, selected {S['family']} {S['params']} (fixed; not re-tuned except item 12)")
        rows = rows_for(block, h); y, _ = rp.relative_labels(rows, K, "random")
        recs = run_block(rows, y, block, h, make); base_df = evaluate(recs, y, K, block)
        line("PRIMARY (reference)", base_df)
        # item 3 absolute target
        for t, kk in T_ABS.items():
            ya = rp.absolute_labels(rows, t); ra = run_block(rows, ya, block, h, make); da = evaluate(ra, ya, kk, block)
            pos = da["positives"].mean() / 79
            say(f"  item 3 absolute t={t}% (list size k={kk}): model {da['precision'].mean():.3f} | last-month {da['base_same_as_last_month'].mean():.3f} | "
                f"seasonal {da['base_seasonal_naive'].mean():.3f} | random {da['base_no_spike'].mean():.3f} | mean positive share {pos:.3f}; "
                f"months with no positive {int((da['positives']==0).sum())}; mean AP (months with positives) {da['avg_precision'].mean():.3f}")
        # item 4 tie rules
        for rule in ("include", "exclude"):
            yr, _ = rp.relative_labels(rows, K, rule); rr = run_block(rows, yr, block, h, make)
            line(f"item 4 tie rule '{rule}'", evaluate(rr, yr, K, block))
        for sd in OTHER_SEEDS:
            ys, _ = rp.relative_labels(rows, K, "random", seed=sd); rs = run_block(rows, ys, block, h, make)
            line(f"item 4 label seed {sd}", evaluate(rs, ys, K, block))
        # expected-value precision (evaluation only; primary model)
        ev = []
        for rec in recs:
            v = rec["y_mom"]; kth = np.sort(v)[::-1][K - 1]; above = v > kth; tied = v == kth
            need = K - above.sum(); w = above.astype(float) + tied * (need / tied.sum())
            row = dict(model=w[ranked_list(rec["scores"], K)].sum() / K)
            for b in BASES: row[b] = w[ranked_list(base_scores(rec, b), K)].sum() / K
            ev.append(row)
        ev = pd.DataFrame(ev)
        say(f"  {'item 4 expected-value precision (evaluation only)':58s} model {ev['model'].mean():.3f} | last-month {ev['same_as_last_month'].mean():.3f} | "
            f"seasonal {ev['seasonal_naive'].mean():.3f} | random {ev['no_spike'].mean():.3f}")
        # item 5 log-change features
        rl = rows_for(block, h, use_log=True); yl, _ = rp.relative_labels(rl, K, "random")
        assert (yl == y).all()
        line("item 5 log-change features", evaluate(run_block(rl, yl, block, h, make), yl, K, block))
        # item 6 excluding Maguindanao (training and evaluation; k = round(78*8/79) = 8)
        k78 = int(round(78 * K / 79)); rm = rows_for(block, h, drop=["Maguindanao"]) if "Maguindanao" in P.columns else rows_for(block, h, drop=[P.columns[0]])
        ym, _ = rp.relative_labels(rm, k78, "random")
        dm = evaluate(run_block(rm, ym, block, h, make), ym, k78, block)
        line(f"item 6 excluding Maguindanao (k={k78}, 78 provinces)", dm)
        # item 7 run exclusions (evaluation only; labels recomputed among remaining)
        trail = rp.trailing_run(P)
        def keep_mask(flag_df):
            f = np.array([bool(flag_df.at[t, pv]) for t, pv in zip(rows["tau"], rows["province"])])
            return ~f
        def eval_excl(keep, lbl):
            sub = rows[keep].copy(); ys_, _ = rp.relative_labels(sub, K, "random")
            ye = np.zeros(len(rows), int); ye[np.where(keep)[0]] = ys_
            line(lbl, evaluate(recs, ye, K, block, keep=keep))
            return int((~keep[rows["tau"].isin(block_months(block)).values]).sum())
        for L in (4, 5, 6):
            ends = P.ne(P.shift(1)) & P.shift(1).notna() & (trail.shift(1) >= L)
            n = eval_excl(keep_mask((trail >= L) | ends), f"item 7 trailing-run L={L} excluded")
            say(f"      (block province-months excluded: {n})")
        for L in (4, 5, 6):                                    # ex-post whole-run flag (look-ahead; hindsight only)
            whole = pd.DataFrame(False, index=P.index, columns=P.columns)
            for c in P.columns:
                v = P[c].values; st = 0
                for t in range(1, len(v) + 1):
                    if t == len(v) or v[t] != v[st]:
                        if t - st >= L: whole.iloc[st:t, whole.columns.get_loc(c)] = True
                        st = t
            n = eval_excl(keep_mask(whole), f"item 7 EX-POST whole-run L={L} excluded")
            say(f"      (block province-months excluded: {n})")
        # item 8 extreme flags at the target month (evaluation only)
        med, mad = rp.flag_params(MOM, block)
        for thr in (3.5, 3.0, 5.0):
            n = eval_excl(keep_mask(rp.extreme_flag(MOM, med, mad, thr) == 1), f"item 8 month-median extreme |M|>{thr} excluded")
            say(f"      (block province-months excluded: {n})")
        tr = rp.train_view(MOM, block).loc["2018-02-01":]; rmed = tr.median(); rmad = (tr - rmed).abs().median()
        zraw = (0.6745 * (MOM - rmed) / rmad.replace(0, np.nan)).abs() > 3.5
        n = eval_excl(keep_mask(zraw), "item 8 raw-change extreme |M|>3.5 excluded")
        say(f"      (block province-months excluded: {n})")
        # item 9 Quirino April 2026 (ex-post; B2 only)
        if block == "B2":
            q = pd.DataFrame(False, index=P.index, columns=P.columns)
            if "Quirino" in P.columns: q.loc["2026-04-01", "Quirino"] = True
            eval_excl(keep_mask(q), "item 9 EX-POST excluding Quirino April 2026")
        # item 10 regime flags
        rs = rows_for(block, h, regime_shift=1); line("item 10 regime flags shifted one month later", evaluate(run_block(rs, y, block, h, make), y, K, block))
        line("item 10 regime flags all dropped", evaluate(run_block(rows, y, block, h, make, drop_regime=True), y, K, block))
        r6 = rows_for(block, h, include_eo118=True); line("item 10 R6 (EO 118) included", evaluate(run_block(r6, y, block, h, make), y, K, block))
        # item 11 cleaning parameters recomputed at every rolling origin
        line("item 11 extreme-flag parameters per rolling origin", evaluate(run_block(rows, y, block, h, make, origin_flags=True), y, K, block))
        # item 12 six validation folds
        S6 = sel[f"{block}_h1_sixfold"]
        if S6["family"] == S["family"] and S6["params"] == S["params"]:
            say(f"  item 12 six folds: same selection ({S6['family']} {S6['params']}); results identical to primary")
        else:
            line(f"item 12 six folds -> {S6['family']} {S6['params']}", evaluate(run_block(rows, y, block, h, make_of(S6['family'], S6['params'])), y, K, block))
    # item 13 B2-window design parameters (B2 only): k range 8..32 is a subset of the reported curve; Task 2 with B2-window a, b
    say("\n  item 13: B2-window k_max = 32 -> see the k curve restricted to k = 8..32 (stageC2_kcurve_B2_h1.csv)")
    C = pd.read_csv(os.path.join(OUT, f"{TAG}2_kcurve_B2_h1.csv")); C = C[C.k <= 32]
    say(f"  item 13 B2 k curve 8..32: model above last-month at {int((C.model > C.last_month).sum())} of {len(C)}; mean precision {C.model.mean():.3f}")
    _, broad13 = broad_flags(A_T2_B2W, B_T2_B2W)
    df = pd.read_csv(os.path.join(OUT, f"{TAG}2_months_B2_h1.csv"), parse_dates=["tau"])
    df["broad13"] = [int(broad13[t]) for t in df["tau"]]
    for v, nm in ((1, "broad-rise"), (0, "calm")):
        g = df[df["broad13"] == v]
        say(f"  item 13 B2 split with a=3.12%, b=0.238 -> {nm} months {len(g)}: model {g['precision'].mean() if len(g) else float('nan'):.3f}, last-month {g['base_same_as_last_month'].mean() if len(g) else float('nan'):.3f}")
    task2("B2", 1, A_T2_B2W, B_T2_B2W, label="item13_B2window")
    # Task 2 multiplier grid (pre-registered: 0.5, 1, 2), rules table counts only
    say("\n  Task 2 multiplier grid (B1-window a, b from stageB_params.txt; counts only):")
    grid = {(0.5, 0.5): (1.69, 0.254), (0.5, 1.0): (1.69, 0.341), (0.5, 2.0): (1.69, 0.515), (1.0, 0.5): (3.17, 0.153),
            (1.0, 1.0): (3.17, 0.225), (1.0, 2.0): (3.17, 0.370), (2.0, 0.5): (6.12, 0.081), (2.0, 1.0): (6.12, 0.132), (2.0, 2.0): (6.12, 0.234)}
    for (ma, mb), (a, b) in grid.items():
        _, br = broad_flags(a, b)
        parts = []
        for block in ("B1", "B2"):
            ms = block_months(block); act = br.loc[ms]; per = br.shift(1).loc[ms]
            parts.append(f"{block}: events {int(act.sum())}, persistence hits {int(((per==1)&(act==1)).sum())}, false alarms {int(((per==1)&(act==0)).sum())}")
        say(f"   ma={ma}, mb={mb} (a={a}%, b={b}): " + "; ".join(parts))

t0 = time.time()
say(f"Stage C {PHASE} on {'SYNTHETIC panel (no real data)' if SYN else 'REAL panel'}; shape {P.shape}")
{"tune": phase_tune, "score": phase_score, "sens": phase_sens}[PHASE]()
say(f"\nMasking assertions recorded: {len(rp.ASSERT_LOG)}; runtime {time.time()-t0:.0f} s; rc=0")
open(os.path.join(OUT, f"{TAG}{ {'tune':'1_tuning','score':'2_scoring','sens':'3_sensitivity'}[PHASE] }.txt"), "w").write("\n".join(LOG) + "\n")
