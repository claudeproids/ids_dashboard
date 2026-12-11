"""EDA for the ACM submission copy. DESCRIPTION ONLY: reads the raw PSA CSV read-only, uses the same
panel definition as rice_pipeline.load_panel, writes figures and a stats text file to an output dir.
No model, flag, parameter or result is computed or changed.
Usage: python3 -I eda.py <2M4ARN01.csv> <outdir>"""
import sys, re
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

csv, out = sys.argv[1], sys.argv[2]
raw = pd.read_csv(csv, sep=";", skiprows=2, dtype=str, encoding="ascii", keep_default_na=False)
mc = [c for c in raw.columns if re.match(r"^\d{4} [A-Z][a-z]+$", c) and not c.endswith("Annual")]
rm = raw[raw["Commodity"] == "RICE, REGULAR-MILLED, 1 KG"]
dots = rm["Geolocation"].str.len() - rm["Geolocation"].str.lstrip(".").str.len()
name = rm["Geolocation"].str.lstrip(".")
city = name.str.match(r"^City of ") | (name == "Zamboanga City")
P = rm[(dots == 4) & ~city].set_index(name[(dots == 4) & ~city])[mc].apply(pd.to_numeric, errors="coerce").T
P.index = pd.to_datetime(P.index, format="%Y %B")
P = P.dropna(axis=1, how="all").loc[:"2026-11-01"]
M = P.pct_change(fill_method=None) * 100
M = M.iloc[1:]
o = open(out + "/eda_stats.txt", "w")
def pr(*a):
    print(*a); print(*a, file=o)
pr("panel", P.shape, "province-months", P.notna().sum().sum(), "MoM", M.notna().sum().sum())
pr("missing prices", int(P.isna().sum().sum()))

def desc(s):
    s = s.dropna()
    return dict(n=len(s), mean=s.mean(), median=s.median(), sd=s.std(ddof=1), min=s.min(), max=s.max(),
                q1=s.quantile(.25), q3=s.quantile(.75), skew=s.skew(), kurt=s.kurt())
pr("\n== Price (PHP/kg), all province-months")
pr(desc(P.stack()))
pr("\n== Price by year")
for y, g in P.groupby(P.index.year):
    d = desc(g.stack()); pr(y, {k: round(v, 2) for k, v in d.items()})
pr("\n== MoM % all")
d = desc(M.stack()); pr({k: round(v, 3) for k, v in d.items()})
s = M.stack()
pr("share zero", round((s == 0).mean(), 4), "share >0", round((s > 0).mean(), 4), "share <0", round((s < 0).mean(), 4))
pr("share |MoM|<=1", round((s.abs() <= 1).mean(), 4), "share >5", round((s > 5).mean(), 4), "share < -5", round((s < -5).mean(), 4))
pr("\n== MoM by year (changes dated by month t)")
for y, g in M.groupby(M.index.year):
    d = desc(g.stack()); z = (g.stack() == 0).mean()
    pr(y, {k: round(v, 3) for k, v in d.items()}, "zero", round(z, 3))
# national: median across provinces
med = P.median(axis=1); p10 = P.quantile(.1, axis=1); p90 = P.quantile(.9, axis=1)
pr("\n== cross-province median price: first", med.iloc[0], "min", med.min(), med.idxmin().date(), "max", med.max(), med.idxmax().date(), "last", med.iloc[-1])
pr("cross-province spread p90-p10: mean", round((p90 - p10).mean(), 2), "min", round((p90 - p10).min(), 2), "max", round((p90 - p10).max(), 2), (p90 - p10).idxmax().date())
mm = M.median(axis=1)
pr("median MoM across provinces: top 5 months", mm.sort_values(ascending=False).head(5).round(2).to_dict())
# seasonality: mean of province MoM by calendar month (whole file, description only)
cal = M.stack().groupby(level=0).mean().groupby(lambda d: d.month)
monthly = M.stack().reset_index(); monthly.columns = ["date", "prov", "mom"]; monthly["m"] = monthly.date.dt.month
sm = monthly.groupby("m").mom.agg(["mean", "median", "std", "count"])
pr("\n== MoM by calendar month (all years, all provinces)")
pr(sm.round(3).to_string())
# share of months with rise, per calendar month of the national median MoM
# province-level: SD of MoM per province, share zero per province
ps = pd.DataFrame({"sd": M.std(), "zero": (M == 0).mean(), "mean": M.mean()})
pr("\n== per-province MoM SD: min", ps.sd.min().round(2), ps.sd.idxmin(), "median", ps.sd.median().round(2), "max", ps.sd.max().round(2), ps.sd.idxmax())
pr("per-province zero share: min", ps.zero.min().round(3), "median", ps.zero.median().round(3), "max", ps.zero.max().round(3), ps.zero.idxmax())
pr("provinces with zero share >= 0.25:", int((ps.zero >= .25).sum()))
# correlation of MoM between provinces
c = M.corr().values; iu = np.triu_indices_from(c, 1)
pr("pairwise MoM correlation across provinces: median", round(np.median(c[iu]), 3), "IQR", np.round(np.percentile(c[iu], [25, 75]), 3))
# lag-1 autocorrelation of MoM per province
ac = M.apply(lambda x: x.autocorr(1))
pr("lag-1 autocorrelation of MoM per province: median", round(ac.median(), 3), "IQR", np.round(ac.quantile([.25, .75]).values, 3))
# outliers via modified z on whole-file (description only)
x = s.values; madv = np.median(np.abs(x - np.median(x)))
mz = 0.6745 * (x - np.median(x)) / madv
pr("whole-file modified z>3.5 share (description only):", round((np.abs(mz) > 3.5).mean(), 4), "count", int((np.abs(mz) > 3.5).sum()))
o.close()

# ---------- Figure: 2x2 EDA panels, grayscale ----------
plt.rcParams.update({"font.family": "serif", "font.size": 8, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(2, 2, figsize=(7.2, 4.4))
a = ax[0, 0]
a.fill_between(P.index, p10, p90, color="0.82", lw=0, label="10th–90th percentile of provinces")
a.plot(P.index, med, color="black", lw=1.4, label="Median province")
import matplotlib.dates as mdates; a.xaxis.set_major_locator(mdates.YearLocator(2)); a.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
a.set_ylabel("Price (₱ per kg)"); a.set_title("(a) Regular-milled rice price, 79 provinces", fontsize=8)
a.legend(frameon=False, fontsize=7, loc="upper left")
a = ax[0, 1]
bins = np.arange(-12, 12.5, 0.5)
a.hist(np.clip(s.values, -12, 12), bins=bins, color="0.45", edgecolor="white", lw=0.3)
a.set_xlabel("Month-on-month change (%), clipped at ±12"); a.set_ylabel("Province-months")
a.set_title("(b) Distribution of monthly changes", fontsize=8)
a.annotate(f"{(s == 0).mean()*100:.1f}% exactly zero", xy=(0, (np.abs(s.values) < 0.25).sum()), xytext=(3.5, (np.abs(s.values) < 0.25).sum() * 0.85),
           arrowprops=dict(arrowstyle="->", color="black", lw=0.7), fontsize=7)
a = ax[1, 0]
data = [monthly.loc[monthly.m == m, "mom"].values for m in range(1, 13)]
a.boxplot(data, showfliers=False, widths=0.6, medianprops=dict(color="black"), boxprops=dict(color="0.3"),
          whiskerprops=dict(color="0.3"), capprops=dict(color="0.3"))
a.plot(range(1, 13), sm["mean"].values, "k^", ms=4, label="Mean")
a.axhline(0, color="0.5", lw=0.6, ls=":")
a.set_xticks(range(1, 13)); a.set_xticklabels(list("JFMAMJJASOND"))
a.set_ylabel("MoM change (%)"); a.set_title("(c) Monthly change by calendar month, 2018–2026", fontsize=8)
a.legend(frameon=False, fontsize=7, loc="upper left")
a = ax[1, 1]
a.scatter(ps.zero * 100, ps.sd, s=10, facecolors="white", edgecolors="black", lw=0.6)
for nm in [ps.sd.idxmax(), ps.zero.idxmax()]:
    a.annotate(nm.title(), (ps.zero[nm] * 100, ps.sd[nm]), xytext=(4, -2), textcoords="offset points", fontsize=6.5)
a.set_xlabel("Share of months with no price change (%)"); a.set_ylabel("SD of MoM change (pp)")
a.set_title("(d) Volatility and repeated prices by province", fontsize=8)
fig.tight_layout()
fig.savefig(out + "/fig3_eda.png", dpi=300)
