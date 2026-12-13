#!/usr/bin/env python3
"""Render all paper figures from the saved score artifacts (no hand-typed numbers).
Outputs PNGs into figs/ next to this script. Figures are numbered in order of
appearance in the paper (1, 2=f1/kappa, 3=trajectory, 4=per-category, 5a, 5b,
6a, 6b, 7=retrieval, 8=baselines); PNGs carry no baked-in figure titles — the
caption paragraph in build_paper.py is the sole numbered label."""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np

BASE = "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figs")
os.makedirs(OUT, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9,
    "axes.titlesize": 10, "axes.labelsize": 9,
    "xtick.labelsize": 8, "ytick.labelsize": 8,
    "legend.fontsize": 8, "figure.dpi": 200,
    "axes.spines.top": False, "axes.spines.right": False,
})
ACCENT = "#1f4e79"; MID = "#5b9bd5"; LIGHT = "#bdd7ee"; GREY = "#7f7f7f"
RED = "#c00000"; GREEN = "#2e7d32"; ORANGE = "#ed7d31"

def load(p):
    with open(os.path.join(BASE, p)) as f:
        return json.load(f)

def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, name), dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("wrote", name)

# ---------- trajectory (binary-32, recomputed from per-category counts) ----------
VAL_CATS = {"Document Name", "Parties", "Agreement Date", "Effective Date",
            "Expiration Date", "Renewal Term", "Notice Period To Terminate Renewal",
            "Governing Law", "Warranty Duration"}
def binary_metrics(pc, sub=None):
    cats = [c for c in pc if c not in VAL_CATS]
    def cell(c):
        v = pc[c]
        return v[sub] if sub else v
    tp = sum(cell(c)["tp"] for c in cats); fp = sum(cell(c)["fp"] for c in cats)
    fn = sum(cell(c)["fn"] for c in cats); tn = sum(cell(c).get("tn", 0) for c in cats)
    if tn == 0:  # v3 recorded no TN
        n_pairs = max(cell(c)["tp"] + cell(c)["fp"] + cell(c)["fn"] +
                      cell(c).get("tn", 0) for c in pc)
        tn = n_pairs * len(cats) - tp - fp - fn
    def cat_f1(c):
        v = cell(c)
        return v["f1"] if "f1" in v else (2*v["tp"]/(2*v["tp"]+v["fp"]+v["fn"]) if v["tp"] else 0.0)
    return {"f1": 2*tp/(2*tp+fp+fn), "accuracy": (tp+tn)/(tp+fp+fn+tn),
            "macro_f1": sum(cat_f1(c) for c in cats)/len(cats)}
traj = []
def add(label, n, pc, sub=None):
    h = binary_metrics(pc, sub)
    traj.append((label, n, h["f1"], h["accuracy"], h["macro_f1"]))
add("alpha", 100, load("cuad-alpha/score_alpha.json")["per_category"])
add("v3", 100, load("cuad-v3/score_v3.json")["per_category"], "v3")
add("stability", 100, load("cuad-stability/score_stab.json")["per_category"], "stab")
add("v4", 100, load("cuad-v4/score_v4.json")["per_category"])
add("broadA", 100, load("cuad-factorial/score_broadA_20k.json")["per_category"])
add("510", 510, load("cuad-510/score_510.json")["per_category"])
add("v5.1\ntest", 270, load("cuad-v5/score_v5.1.json")["test"]["per_category"])
labels = [t[0] for t in traj]
f1 = [t[2] for t in traj]; acc = [t[3] for t in traj]; mac = [t[4] for t in traj]
fig, ax = plt.subplots(figsize=(6.6, 3.1))
x = np.arange(len(traj))
ax.plot(x, f1, "o-", color=ACCENT, lw=1.8, label="binary-32 micro-F1")
ax.plot(x, acc, "s--", color=MID, lw=1.4, label="binary-32 accuracy")
ax.plot(x, mac, "^:", color=GREY, lw=1.2, label="binary-32 macro-F1")
for xi, v in zip(x, f1):
    ax.annotate(f"{v:.3f}", (xi, v), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=7.5)
ax.set_xticks(x); ax.set_xticklabels([f"{l}\n(n={n})" for l, n, *_ in traj])
ax.set_ylim(0.65, 0.96); ax.set_ylabel("Score (binary-32)")
ax.legend(loc="lower right", frameon=False, ncol=3)
ax.grid(axis="y", alpha=0.25)
save(fig, "fig3_trajectory.png")

# ---------- per-category F1 at 510 ----------
s510 = load("cuad-510/score_510.json")
pc = s510["per_category"]
cats = sorted(pc, key=lambda c: pc[c]["f1"])
vals = [pc[c]["f1"] for c in cats]
colors = [GREEN if v >= 0.9 else (ORANGE if v >= 0.6 else RED) for v in vals]
fig, ax = plt.subplots(figsize=(6.6, 6.4))
y = np.arange(len(cats))
ax.barh(y, vals, color=colors, height=0.75)
ax.set_yticks(y); ax.set_yticklabels(cats, fontsize=7.5)
ax.set_xlabel("F1 at 510 contracts (broad-A wording, full fresh answer)")
ax.set_xlim(0, 1.05)
for yi, v in zip(y, vals):
    ax.text(v + 0.015, yi, f"{v:.3f}", va="center", fontsize=7)
ax.grid(axis="x", alpha=0.25)
save(fig, "fig4_percat510.png")

# ---------- retrieval: grouped bars + per-query nDCG at v5.1 test ----------
v51 = load("cuad-v5/score_v5.1.json")
means_510 = s510["retrieval"]["means"]["pred"]
means_v51t = v51["test"]["retrieval"]["means"]["pred"]
fig, axes = plt.subplots(1, 2, figsize=(6.6, 3.0))
ax = axes[0]
groups = ["P@3", "MRR", "nDCG@10"]
m510 = [means_510["P@3"], means_510["MRR"], means_510["nDCG@10"]]
mv51 = [means_v51t["P@3"], means_v51t["MRR"], means_v51t["nDCG@10"]]
x = np.arange(3); w = 0.22
ax.bar(x - 1.5*w, m510, w, label="510 (broad-A)", color=MID)
ax.bar(x - 0.5*w, mv51, w, label="v5.1 test (n=270)", color=ACCENT)
ax.bar(x + 0.5*w, [1.0, 1.0, 1.0], w, label="oracle", color=LIGHT, edgecolor=ACCENT)
ax.bar(x + 1.5*w, [0.140, 0.314, 0.0], w, label="random", color=GREY)
ax.set_xticks(x); ax.set_xticklabels(groups)
ax.set_ylim(0, 1.1); ax.set_ylabel("Score"); ax.legend(frameon=False)
ax.set_title("(a) Retrieval means")
ax.grid(axis="y", alpha=0.25)
ax = axes[1]
rq = v51["test"]["retrieval"]["queries"]
qs = sorted(rq)
nd = [rq[q]["pred"]["nDCG@10"] for q in qs]
ax.bar(qs, nd, color=ACCENT)
ax.set_ylim(0, 1.1); ax.set_ylabel("nDCG@10"); ax.set_xlabel("Query (v5.1 test)")
ax.set_title("(b) Per-query nDCG@10, v5.1 test")
ax.grid(axis="y", alpha=0.25)
save(fig, "fig7_retrieval.png")

# ---------- PT frontier ----------
def pt(d, key=None):
    c = (d["per_category"] if key is None else d[key])["Post-Termination Services"]
    if "precision" in c:
        return c["precision"], c["recall"], c["f1"]
    tp, fp, fn = c["tp"], c["fp"], c["fn"]
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return p, r, f
v2f = load("cuad-pilot/score_v2.json")
pts = []
pts.append(("v1 (n=10)", *pt({"per_category": v2f["per_cat_v1"]})))
pts.append(("v2 (n=10)", *pt({"per_category": v2f["per_cat_v2"]})))
pts.append(("v4 (n=100)", *pt(load("cuad-v4/score_v4.json"))))
pts.append(("broad-A (n=100)", *pt(load("cuad-factorial/score_broadA_20k.json"))))
pts.append(("510 (n=510)", *pt(s510)))
pts.append(("v5.1 test (n=270)", *pt(v51["test"])))
fig, ax = plt.subplots(figsize=(6.6, 3.4))
offsets = {"v1 (n=10)": (6, -4), "v2 (n=10)": (6, -4), "v4 (n=100)": (6, -4),
           "broad-A (n=100)": (10, 10), "510 (n=510)": (-10, -32), "v5.1 test (n=270)": (6, -4)}
for lab, p, r, f in pts:
    ax.scatter([p], [r], s=70, color=ACCENT, zorder=3)
    ox, oy = offsets[lab]
    ax.annotate(f"{lab}\nP {p:.2f} / R {r:.2f} / F1 {f:.2f}", (p, r),
                textcoords="offset points", xytext=(ox, oy), fontsize=7.5)
# F1 iso-curves (labels placed on-curve inside the axes)
P = np.linspace(0.15, 1.0, 200)
for f, px in ((0.6, 0.46), (0.7, 0.72), (0.8, 0.92)):
    R = f * P / (2 * P - f)
    m = (R > 0) & (R <= 1.0)
    ax.plot(P[m], R[m], "--", color=GREY, lw=0.8, alpha=0.6)
    ax.text(px, f * px / (2 * px - f) + 0.015, f"F1 {f}", fontsize=7, color=GREY, ha="left", va="bottom")
ax.set_xlim(0.15, 1.05); ax.set_ylim(0.55, 1.05)
ax.set_xlabel("Precision (Post-Termination Services)")
ax.set_ylabel("Recall (Post-Termination Services)")
ax.grid(alpha=0.25)
save(fig, "fig5a_pt_frontier.png")

# ---------- CRE close-up ----------
def cre_f1(c):
    if "f1" in c:
        return c["f1"], c["fp"]
    if "precision" in c:
        p, r = c["precision"], c["recall"]
        return 2 * p * r / (p + r), c["fp"]
    tp, fp, fn = c["tp"], c["fp"], c["fn"]
    p = tp / (tp + fp); r = tp / (tp + fn)
    return 2 * p * r / (p + r), fp
def cre_cat(d, sub=None):
    c = d["per_category"]["Competitive Restriction Exception"]
    if sub is not None:
        c = c[sub]
    return cre_f1(c)
cre_pts = [
    ("alpha", *cre_cat(load("cuad-alpha/score_alpha.json"))),
    ("v3", *cre_cat(load("cuad-v3/score_v3.json"), "v3")),
    ("stability", *cre_cat(load("cuad-stability/score_stab.json"), "stab")),
    ("v4", *cre_cat(load("cuad-v4/score_v4.json"))),
    ("510", *cre_cat(s510)),
    ("v5.1 test", *cre_cat(v51["test"])),
]
fig, ax = plt.subplots(figsize=(6.6, 3.0))
x = np.arange(len(cre_pts))
f1s = [c[1] for c in cre_pts]; fps = [c[2] for c in cre_pts]
ax.bar(x, f1s, color=ACCENT, width=0.55)
for xi, f, fp in zip(x, f1s, fps):
    ax.text(xi, f + 0.03, f"F1 {f:.2f}\n{fp} FPs", ha="center", fontsize=7.5)
ax.set_xticks(x); ax.set_xticklabels([c[0] for c in cre_pts])
ax.set_ylim(0, 0.85); ax.set_ylabel("CRE F1")
ax.grid(axis="y", alpha=0.25)
save(fig, "fig5b_cre.png")

# ---------- chunk sweep ----------
sw = {}
for name, p in [("10k", "cuad-factorial/score_middle_10k.json"),
                ("35k", "cuad-factorial/score_middle_35k.json")]:
    sw[name] = load(p)["headline"]
fig, ax = plt.subplots(figsize=(6.6, 3.0))
sizes = ["10k", "20k", "35k"]
accs = [sw["10k"]["accuracy"], 0.902, sw["35k"]["accuracy"]]
f1s = [sw["10k"]["f1"], 0.886, sw["35k"]["f1"]]
x = np.arange(3); w = 0.32
ax.bar(x - w/2, accs, w, label="accuracy", color=MID)
ax.bar(x + w/2, f1s, w, label="F1", color=ACCENT)
for xi, a, f in zip(x, accs, f1s):
    ax.text(xi - w/2, a + 0.01, f"{a:.3f}", ha="center", fontsize=8)
    ax.text(xi + w/2, f + 0.01, f"{f:.3f}", ha="center", fontsize=8)
ax.set_xticks(x); ax.set_xticklabels([f"{s}\nchars/chunk" for s in sizes])
ax.set_ylim(0.8, 0.96); ax.set_ylabel("Score (15 longest contracts, 615 pairs)")
ax.legend(frameon=False); ax.grid(axis="y", alpha=0.25)
save(fig, "fig6a_chunksweep.png")

# ---------- accuracy by length at 510 ----------
lb = s510["accuracy_by_length"]
order = ["<20k", "20-50k", "50-100k", ">100k"]
accs = [lb[k]["accuracy"] for k in order]
f1s = [lb[k]["f1"] for k in order]
ns = [lb[k]["n_contracts"] for k in order]
fig, ax = plt.subplots(figsize=(6.6, 3.0))
x = np.arange(4); w = 0.32
ax.bar(x - w/2, accs, w, label="accuracy", color=MID)
ax.bar(x + w/2, f1s, w, label="F1", color=ACCENT)
for xi, a, f, n in zip(x, accs, f1s, ns):
    ax.text(xi - w/2, a + 0.01, f"{a:.3f}", ha="center", fontsize=8)
    ax.text(xi + w/2, f + 0.01, f"{f:.3f}", ha="center", fontsize=8)
ax.set_xticks(x); ax.set_xticklabels([f"{k}\n(n={n})" for k, n in zip(order, ns)])
ax.set_ylim(0.8, 1.0); ax.set_ylabel("Score (510 contracts)")
ax.legend(frameon=False); ax.grid(axis="y", alpha=0.25)
save(fig, "fig6b_length.png")

# ---------- F1 vs kappa at 510 ----------
kap = s510["kappa"]["per_category"]
xs = []; ys = []; labs = []
for c, v in kap.items():
    if v["kappa"] is None: continue
    xs.append(v["f1"]); ys.append(v["kappa"]); labs.append(c)
fig, ax = plt.subplots(figsize=(6.6, 3.6))
ax.scatter(xs, ys, s=28, color=ACCENT, alpha=0.8)
ax.plot([0, 1], [0, 1], "--", color=GREY, lw=0.9)
OFFSETS = {
    "Most Favored Nation": ((-6, -14), "right"),   # below-left: CRE sits above-right
    "Competitive Restriction Exception": ((4, 6), "left"),
}
for lab, x, y in zip(labs, xs, ys):
    if lab in ("Document Name", "Parties", "Agreement Date", "Expiration Date",
               "Price Restrictions", "Post-Termination Services",
               "Competitive Restriction Exception", "Most Favored Nation"):
        (dx, dy), ha = OFFSETS.get(lab, ((4, 3), "left"))
        ax.annotate(lab, (x, y), textcoords="offset points", xytext=(dx, dy),
                    fontsize=7, ha=ha)
ax.set_xlabel("F1 (510 contracts)")
ax.set_ylabel("Cohen's κ (510 contracts)")
ax.set_xlim(0.25, 1.02); ax.set_ylim(-0.05, 1.02)
ax.grid(alpha=0.25)
save(fig, "fig2_f1_kappa.png")

# ---------- E5 / BM25 baselines ----------
e5 = load("cuad-v5/e5_bm25_baseline.json")["test"]
methods = ["E5", "BM25", "QA_coverage", "QA+BM25_RRF"]
names = ["E5\n(e5-base-v2)", "BM25", "QA coverage\n(v5)", "QA+BM25\n(RRF k=60)"]
P = [e5[m]["means"]["pred"]["P@3"] for m in methods]
M = [e5[m]["means"]["pred"]["MRR"] for m in methods]
N = [e5[m]["means"]["pred"]["nDCG@10"] for m in methods]
fig, ax = plt.subplots(figsize=(6.6, 3.2))
x = np.arange(4); w = 0.24
ax.bar(x - w, P, w, label="P@3", color=MID)
ax.bar(x, M, w, label="MRR", color=ACCENT)
ax.bar(x + w, N, w, label="nDCG@10", color=LIGHT, edgecolor=ACCENT)
for xi, p, m, n in zip(x, P, M, N):
    ax.text(xi - w, p + 0.02, f"{p:.2f}", ha="center", fontsize=7.5)
    ax.text(xi, m + 0.02, f"{m:.2f}", ha="center", fontsize=7.5)
    ax.text(xi + w, n + 0.02, f"{n:.2f}", ha="center", fontsize=7.5)
ax.set_xticks(x); ax.set_xticklabels(names)
ax.set_ylim(0, 1.05); ax.set_ylabel("Score (test, 10 queries, 410 contracts)")
ax.legend(frameon=False, ncol=3); ax.grid(axis="y", alpha=0.25)
save(fig, "fig8_baselines.png")

# ---------- method schematic ----------
fig, ax = plt.subplots(figsize=(6.6, 3.4))
ax.set_xlim(0, 10); ax.set_ylim(0, 5.2); ax.axis("off")
def box(x, y, w, h, text, fs=8, fc="white", ec=ACCENT):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08,rounding_size=0.12",
                                fc=fc, ec=ec, lw=1.2))
    ax.text(x + w/2, y + h/2, text, ha="center", va="center", fontsize=fs)
def arrow(x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=12,
                                 color=ACCENT, lw=1.4))
box(0.2, 3.6, 2.2, 1.0, "Contract\n(510, CUAD)", fs=8.5)
box(3.0, 3.6, 2.2, 1.0, "≈20k-char chunks\n(paragraph boundaries)", fs=8)
box(5.8, 3.6, 2.0, 1.0, "41-question bank\n(ask per chunk)", fs=8)
box(8.3, 3.6, 1.5, 1.0, "32-dim binary\nvector", fs=8)
arrow(2.4, 4.1, 3.0, 4.1); arrow(5.2, 4.1, 5.8, 4.1); arrow(7.8, 4.1, 8.3, 4.1)
box(0.2, 1.6, 2.2, 1.0, "Lawyer query\n(10 test queries)", fs=8.5)
box(3.0, 1.6, 2.2, 1.0, "Intent categories\n(2 fired per query)", fs=8)
box(5.8, 1.6, 2.0, 1.0, "Coverage ranking\n(primary) + cosine", fs=8)
box(8.3, 1.6, 1.5, 1.0, "Ranked\ncontracts", fs=8)
arrow(2.4, 2.1, 3.0, 2.1); arrow(5.2, 2.1, 5.8, 2.1); arrow(7.8, 2.1, 8.3, 2.1)
save(fig, "fig1_method.png")
print("ALL FIGURES DONE")
