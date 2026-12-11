import sys, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
plt.rcParams.update({"font.family":"Linux Libertine O","font.size":9})
OUT=sys.argv[1]; SRC=sys.argv[2]
# Figure 1: CRISP-DM pipeline
fig,ax=plt.subplots(figsize=(7.2,2.2),dpi=300); ax.set_xlim(-0.06,6.06); ax.set_ylim(0,2.2); ax.axis("off")
steps=[("1. Business\nunderstanding","Decision: monthly\nNFA release-area\nreview; k = 8 is\na research setting"),
       ("2. Data\nunderstanding","PSA table\n2M4ARN01;\n79 provinces,\n2018–Nov 2026"),
       ("3. Data\npreparation","Flag, do not\nedit; training-\nwindow\nparameters only"),
       ("4. Modelling","5 course\nmodels; tuned\non 12 time-\nordered folds"),
       ("5. Evaluation","B1 and B2\nscored once;\nprecision@8, AP;\nmonth bootstrap"),
       ("6. Deployment","Plan in words\nonly; one\nnonbinding\nDec 2026 list")]
w=0.84; gap=(6-6*w)/5
for i,(h,b) in enumerate(steps):
    x=i*(w+gap)
    ax.add_patch(FancyBboxPatch((x,0.45),w,1.65,boxstyle="round,pad=0.02",fc="#ececec",ec="black",lw=0.8))
    ax.text(x+w/2,1.82,h,ha="center",va="center",fontsize=7.5,fontweight="bold")
    ax.text(x+w/2,1.0,b,ha="center",va="center",fontsize=6.5)
    if i<5: ax.annotate("",xy=(x+w+gap-0.01,1.27),xytext=(x+w+0.01,1.27),arrowprops=dict(arrowstyle="-|>",lw=1.0,mutation_scale=8,color="black"))
ax.text(3,0.18,"Design, code and metrics frozen and hashed before scoring (between steps 4 and 5)",ha="center",fontsize=7.5,style="italic")
fig.savefig(f"{OUT}/fig1_pipeline.png",bbox_inches="tight"); plt.close(fig)
# Figure 2: monthly precision@8, model vs baselines
fig,axs=plt.subplots(1,2,figsize=(6.0,2.4),dpi=300,sharey=True)
for ax,b,title in zip(axs,["B1","B2"],["B1: Dec 2023 – Nov 2024","B2: Dec 2025 – Nov 2026"]):
    d=pd.read_csv(f"{SRC}/stageC2_months_{b}_h1.csv"); x=range(len(d))
    ax.plot(x,d["precision"],"-o",color="black",lw=1.4,ms=3.5,label="Model (logistic regression)")
    ax.plot(x,d["base_same_as_last_month"],"--s",color="#555555",lw=1.0,ms=3,label="Same as last month")
    ax.plot(x,d["base_no_spike"],":^",color="#888888",lw=1.0,ms=3,label="Random list (realised)")
    ax.axhline(8/79,color="#888888",lw=0.6,label="Expected random (0.101)")
    for i,v in enumerate(d["broad"]):
        if v==1: ax.axvspan(i-0.5,i+0.5,color="#e6e6e6",zorder=0,label="Broad-rise month" if i==0 else None)
    ax.set_xticks(list(x)); ax.set_xticklabels([t[2:7] for t in d["tau"]],rotation=90,fontsize=6.5)
    ax.set_title(title,fontsize=8.5); ax.set_ylim(-0.02,0.55); ax.grid(axis="y",lw=0.3,color="#cccccc")
    for s in ["top","right"]: ax.spines[s].set_visible(False)
axs[0].set_ylabel("Precision@8 (share of 8 listed\nprovinces among top 8 risers)",fontsize=7.5)
h,l=axs[0].get_legend_handles_labels(); fig.legend(h,l,loc="upper center",ncol=3,fontsize=6.8,frameon=False,bbox_to_anchor=(0.5,1.12))
fig.tight_layout(); fig.savefig(f"{OUT}/fig2_monthly.png",bbox_inches="tight"); plt.close(fig)
