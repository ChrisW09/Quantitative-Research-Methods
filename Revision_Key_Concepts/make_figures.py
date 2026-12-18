#!/usr/bin/env python3
# =====================================================================
# make_figures.py
# Regenerates the figures of "Quantitative Research -- Revision: Key
# Concepts of the Course" with the course colour palette.
#
# Output: images/*.png  (referenced by Revision_Key_Concepts.tex)
#   rev_ecdf_heights.png        body heights: empirical CDF
#   rev_hist_heights.png        body heights: density histogram
#   rev_boxplot_heights.png     body heights: labelled boxplot with fences
#   rev_boxplot_processing.png  exercise "processing times": boxplot
#   rev_single_vs_mean.png      single values vs. the mean of n = 16
#   rev_cafe_test.png           two-sided t-test: rejection regions, T
#   rev_cafe_pvalue.png         two-sided p-value as two tail areas
#   rev_bottling_test.png       exercise "bottling plant": test picture
#
# The regression scatter plots, the roadmap and the confusion matrix are
# drawn directly in the .tex file (pgfplots / TikZ). The figures re-used
# from Parts 3 and 5 are read from their image folders.
#
# All boxplots use the course quartiles x_(ceil(n*p)) (drawn with
# Axes.bxp from exactly these statistics, not with plt.boxplot, which
# interpolates). Requires numpy, scipy and matplotlib.
#
# Sizes: every figure is drawn at about 1.5 times the size at which the
# slide shows it (text area 433 x 233 pt), so that a 12 pt label appears
# at about 8 pt on the slide -- readable in the lecture hall.
# =====================================================================
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

# --------------------------------------------------------------------
# Course colour palette (matches the LaTeX \definecolor commands)
# --------------------------------------------------------------------
BLUE = "#3333B2"        # hsbiblau
BLUE_DARK = "#1C1C6E"   # hsbiblaudunkel
ORANGE = "#E69F00"      # hsbiorange
GRAY = "#9A9A9A"        # hsbigrau
RED = "#C0392B"         # hsbirot
GREEN = "#2E8B57"       # hsbigruen
LINE = "#3366B8"        # ECDF lines (as in Part 2)
BAR = "#4472C4"         # histogram bars (as in Part 2)
BOX = "#3B6FB6"         # boxplot boxes (as in Part 2)
GREY_TXT = "#6B6B6B"

OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")
os.makedirs(OUTDIR, exist_ok=True)
DPI = 200
WBOX = dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.9)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 12,
    "axes.titlesize": 12.5,
    "axes.labelsize": 12,
    "xtick.labelsize": 11.5,
    "ytick.labelsize": 11.5,
    "axes.edgecolor": "#444444",
    "axes.linewidth": 1.0,
    "axes.grid": True,
    "grid.color": "#CFCFCF",
    "grid.linewidth": 0.8,
    "grid.alpha": 0.7,
    "axes.axisbelow": True,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
    "legend.framealpha": 0.95,
    "legend.edgecolor": "#BBBBBB",
})


def tidy(ax):
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)


def save(fig, name):
    fig.savefig(os.path.join(OUTDIR, name), dpi=DPI, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    print("wrote", name)


def course_quantile(x, p):
    """Course rule x_(ceil(n*p)) = np.quantile(..., method="inverted_cdf")."""
    xs = np.sort(np.asarray(x))
    pos = max(1, math.ceil(round(len(xs) * p, 9)))
    return xs[pos - 1]


def box_stats(x, k=1.5):
    x = np.asarray(x)
    q1, med, q3 = (course_quantile(x, p) for p in (0.25, 0.5, 0.75))
    lo, hi = q1 - k * (q3 - q1), q3 + k * (q3 - q1)
    inside = x[(x >= lo) & (x <= hi)]
    return dict(q1=q1, med=med, q3=q3, lo=lo, hi=hi, whislo=inside.min(),
                whishi=inside.max(), fliers=x[(x < lo) | (x > hi)])


def draw_box(ax, bs, y=0.0, height=0.5):
    """Horizontal boxplot from the course statistics."""
    ax.bxp([dict(med=bs["med"], q1=bs["q1"], q3=bs["q3"], whislo=bs["whislo"],
                 whishi=bs["whishi"], fliers=bs["fliers"])],
           positions=[y], widths=height, vert=False, patch_artist=True,
           boxprops=dict(facecolor=BOX, edgecolor="black", lw=1.4),
           medianprops=dict(color="black", lw=2.2),
           whiskerprops=dict(color="black", lw=1.4),
           capprops=dict(color="black", lw=1.4),
           flierprops=dict(marker="o", markersize=9, markerfacecolor="white",
                           markeredgecolor=RED, markeredgewidth=2))


# =====================================================================
# Section 2 -- describing data: body heights (Part 2 exercise)
# =====================================================================
heights = np.array([164, 162, 168, 198, 166, 166, 192, 160, 151, 175,
                    180, 160, 168, 175, 168])
n_h = len(heights)

# ---- empirical CDF (left column of the slide) --------------------------
fig, axe = plt.subplots(figsize=(5.0, 2.9))
vals, cnt = np.unique(heights, return_counts=True)
F = np.cumsum(cnt) / n_h
xlim = (145, 205)
xs = np.concatenate([[xlim[0]], vals, [xlim[1]]])
Fs = np.concatenate([[0], F, [1]])
axe.step(xs, Fs, where="post", color=LINE, lw=2.0)
axe.plot(vals, F, "o", color=LINE, ms=4.5)
# reading off F(180) = 13/15 (forwards: x -> F(x))
F180 = np.mean(heights <= 180)
axe.vlines(180, 0, F180, colors=ORANGE, linestyles="--", lw=1.6)
axe.annotate("", xy=(xlim[0], F180), xytext=(180, F180),
             arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.6, ls="--"))
axe.text(181, 0.05, r"$x = 180$", color="#B07800", fontsize=12)
axe.text(146, F180 + 0.035, r"$F(180) = 13/15$", color="#B07800", fontsize=12)
# median: F jumps above 0.5 at 168
axe.hlines(0.5, xlim[0], 168, colors=RED, linestyles="--", lw=1.3)
axe.annotate("", xy=(168, 0), xytext=(168, 0.5),
             arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.3, ls="--"))
axe.text(146, 0.53, r"$p = 0.5$", color=RED, fontsize=12)
axe.text(169, 0.20, r"$\tilde{x} = 168$", color=RED, fontsize=12, ha="left")
axe.set_xlim(*xlim)
axe.set_ylim(-0.03, 1.06)
axe.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
axe.set_xlabel("Body height (cm)")
axe.set_ylabel(r"$F(x)$")
tidy(axe)
fig.tight_layout()
save(fig, "rev_ecdf_heights.png")

# ---- density histogram (right column of the slide) -------------------
edges = np.arange(150, 201, 10)
counts = [np.sum((heights >= 150) & (heights <= 160))]
counts += [np.sum((heights > a) & (heights <= b)) for a, b in zip(edges[1:-1], edges[2:])]
dens = np.array(counts) / n_h / 10
fig, axh = plt.subplots(figsize=(5.0, 2.9))
axh.bar(edges[:-1], dens, width=10, align="edge", color=BAR, edgecolor="black",
        lw=1.0, zorder=3)
for a, h, d in zip(edges[:-1], counts, dens):
    if h:
        axh.text(a + 5, d + 0.0012, f"{h}/15", ha="center", va="bottom", fontsize=12)
axh.set_xticks(edges)
axh.set_ylim(0, 0.058)
axh.set_yticks([0, 0.01, 0.02, 0.03, 0.04, 0.05])
axh.grid(axis="x", visible=False)
axh.set_xlabel("Body height (cm)")
axh.set_ylabel(r"Density $f_j/\Delta x_j$")
tidy(axh)
fig.tight_layout()
save(fig, "rev_hist_heights.png")

# ---- labelled boxplot (full width) -----------------------------------
bs = box_stats(heights)
fig, ax = plt.subplots(figsize=(8.4, 2.3))
draw_box(ax, bs, y=0, height=0.40)
ax.vlines([bs["lo"], bs["hi"]], -0.21, 0.42, colors=RED, linestyles="--", lw=1.3)
ax.text(bs["lo"], 0.46, f"lower fence {bs['lo']:g}", color=RED, ha="center", va="bottom",
        fontsize=12)
ax.text(bs["hi"], 0.46, f"upper fence {bs['hi']:g}", color=RED, ha="center", va="bottom",
        fontsize=12)
ax.text(bs["med"], 0.25, r"$\tilde{x} = 168$", color="black", ha="center", va="bottom",
        fontsize=12)
for xv, txt, col in ((bs["whislo"], "whisker\n151", GREY_TXT),
                     (bs["q1"], "$Q_1$\n162", "black"),
                     (bs["q3"], "$Q_3$\n175", "black"),
                     (bs["whishi"], "whisker\n192", GREY_TXT),
                     (198, "outlier\n198", RED)):
    ax.text(xv, -0.27, txt, color=col, ha="center", va="top", fontsize=12,
            linespacing=1.15)
ax.set_ylim(-0.95, 0.72)
ax.set_xlim(136, 204)
ax.set_yticks([])
ax.set_xlabel("Body height (cm)")
ax.grid(axis="y", visible=False)
for sp in ("top", "right", "left"):
    ax.spines[sp].set_visible(False)
fig.tight_layout()
save(fig, "rev_boxplot_heights.png")

# ---- exercise: processing times (full width) ---------------------------
proc = np.array([6, 3, 22, 4, 8, 2, 9, 5, 4, 7])
bp = box_stats(proc)
fig, ax = plt.subplots(figsize=(8.4, 2.0))
draw_box(ax, bp, y=0, height=0.40)
ax.vlines([bp["hi"]], -0.26, 0.40, colors=RED, linestyles="--", lw=1.3)
ax.text(bp["hi"], 0.44, f"upper fence {bp['hi']:g}", color=RED, ha="center",
        va="bottom", fontsize=12)
# above the box: median, mean and the two whisker ends
for xv, txt, col in ((2, "2", GREY_TXT), (bp["med"], r"$\tilde{x} = 5$", "black"),
                     (7, r"$\bar{x} = 7$", "#B07800"), (9, "9", GREY_TXT)):
    ax.text(xv, 0.25, txt, color=col, ha="center", va="bottom", fontsize=12)
# below the box: quartiles and the outlier
for xv, txt, col in ((bp["q1"], r"$Q_1 = 4$", "black"), (bp["q3"], r"$Q_3 = 8$", "black"),
                     (22, "outlier 22", RED)):
    ax.text(xv, -0.25, txt, color=col, ha="center", va="top", fontsize=12)
ax.plot([7], [0], marker="D", color=ORANGE, ms=7, zorder=5)
ax.set_ylim(-0.62, 0.72)
ax.set_xlim(0, 24)
ax.set_xticks(range(0, 25, 2))
ax.set_yticks([])
ax.set_xlabel("Processing time (hours)")
ax.grid(axis="y", visible=False)
for sp in ("top", "right", "left"):
    ax.spines[sp].set_visible(False)
fig.tight_layout()
save(fig, "rev_boxplot_processing.png")

# =====================================================================
# Section 3 -- inference
# =====================================================================
# ---- single values vs. the mean of n = 16 (cafe waiting times) --------
sigma, n_c = 1.2, 16
se = sigma / math.sqrt(n_c)
x = np.linspace(-4.2, 4.2, 800)
fig, ax = plt.subplots(figsize=(4.9, 3.0))
ax.fill_between(x, stats.norm.pdf(x, 0, sigma), color=GRAY, alpha=0.25)
ax.plot(x, stats.norm.pdf(x, 0, sigma), color=GRAY, lw=2.2)
ax.fill_between(x, stats.norm.pdf(x, 0, se), color=BLUE, alpha=0.18)
ax.plot(x, stats.norm.pdf(x, 0, se), color=BLUE_DARK, lw=2.4)
# direct labels instead of a legend
ax.annotate("single value $X$\nsd $\\sigma = 1.2$", xy=(-1.9, stats.norm.pdf(-1.9, 0, sigma)),
            xytext=(-4.1, 0.62), color="#5A5A5A", fontsize=12, ha="left",
            arrowprops=dict(arrowstyle="-", color="#5A5A5A", lw=1.0))
ax.annotate("mean $\\bar X$ of $n = 16$\nSE $= 1.2/\\sqrt{16} = 0.3$",
            xy=(0.45, stats.norm.pdf(0.45, 0, se)), xytext=(1.1, 0.95),
            color=BLUE_DARK, fontsize=12, ha="left",
            arrowprops=dict(arrowstyle="-", color=BLUE_DARK, lw=1.0))
ax.set_xticks(range(-4, 5, 2))
ax.set_xticklabels([r"$\mu$" if k == 0 else rf"$\mu{k:+d}$" for k in range(-4, 5, 2)])
ax.set_xlabel("Waiting time (minutes)")
ax.set_ylabel("Density")
ax.set_ylim(0, 1.45)
tidy(ax)
fig.tight_layout()
save(fig, "rev_single_vs_mean.png")


def test_picture(df, tcrit, tobs, fname, xmax=4.2, obs_label=None, crit_fmt="{:.4f}",
                 obs_xy=(0.0, 0.30)):
    """t-density with acceptance region, two rejection regions and observed T."""
    x = np.linspace(-xmax, xmax, 900)
    y = stats.t.pdf(x, df)
    fig, ax = plt.subplots(figsize=(4.9, 2.9))
    mid = (x >= -tcrit) & (x <= tcrit)
    ax.fill_between(x[mid], y[mid], color=BLUE, alpha=0.16, lw=0)
    for side in (x <= -tcrit, x >= tcrit):
        ax.fill_between(x[side], y[side], color=ORANGE, alpha=0.9, lw=0)
    ax.plot(x, y, color=BLUE_DARK, lw=2.4)
    for c in (-tcrit, tcrit):
        ax.axvline(c, color=BLUE_DARK, ls="--", lw=1.2)
    ax.text(0, 0.14, "keep $H_0$\n$1-\\alpha = 0.95$", ha="center", va="center",
            color=BLUE_DARK, fontsize=12)
    for xx, ha in ((-xmax + 0.05, "left"), (xmax - 0.05, "right")):
        ax.text(xx, 0.11, "reject\n$\\alpha/2$", ha=ha, va="bottom",
                color="#B07800", fontsize=12, fontweight="bold")
    ax.set_xticks([-tcrit, 0, tcrit])
    ax.set_xticklabels([f"$-${crit_fmt.format(tcrit)}", "0", crit_fmt.format(tcrit)])
    ax.plot([tobs], [0], marker="v", color=RED, ms=10, clip_on=False, zorder=6)
    ax.annotate(obs_label or f"observed\n$T = {tobs:.3f}$",
                xy=(tobs, 0.005), xytext=obs_xy, ha="center", color=RED,
                fontsize=12, arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.4),
                bbox=WBOX)
    ax.set_xlim(-xmax, xmax)
    ax.set_ylim(0, 0.43)
    ax.set_yticks([0, 0.1, 0.2, 0.3, 0.4])
    ax.set_xlabel(f"$T$ under $H_0$: $t$-distribution, $\\mathrm{{df}} = {df}$")
    ax.set_ylabel("Density")
    tidy(ax)
    fig.tight_layout()
    save(fig, fname)


# ---- cafe: H0: mu = 5, T = -2.667, df = 15 ------------------------------
t15 = stats.t.ppf(0.975, 15)
T_cafe = (4.2 - 5) / 0.3
test_picture(15, t15, T_cafe, "rev_cafe_test.png",
             obs_label="observed\n$T = -2.667$", obs_xy=(-3.2, 0.31))

# ---- cafe: p-value as two tail areas ------------------------------------
x = np.linspace(-4.2, 4.2, 900)
y = stats.t.pdf(x, 15)
a = abs(T_cafe)
p_val = 2 * stats.t.sf(a, 15)
fig, ax = plt.subplots(figsize=(4.9, 2.9))
ax.plot(x, y, color=BLUE_DARK, lw=2.4)
for side in (x <= -a, x >= a):
    ax.fill_between(x[side], y[side], color=ORANGE, alpha=0.9, lw=0)
ax.vlines([-a, a], 0, 0.13, colors=BLUE_DARK, linestyles="--", lw=1.2)
for xx in (-3.45, 3.45):
    ax.text(xx, 0.045, f"$p/2$\n${p_val / 2:.4f}$", ha="center", color="#B07800", fontsize=12)
for yy, txt in ((0.37, "$p$ = both tail areas"), (0.31, f"$= 2\\cdot{p_val / 2:.4f}$"),
                (0.25, f"$= {p_val:.4f}$")):
    ax.text(-4.15, yy, txt, ha="left", va="center", color=BLUE_DARK, fontsize=12)
ax.set_xticks([-a, 0, a])
ax.set_xticklabels(["$-2.667$", "0", "$2.667$"])
ax.set_xlim(-4.2, 4.2)
ax.set_ylim(0, 0.43)
ax.set_yticks([0, 0.1, 0.2, 0.3, 0.4])
ax.set_xlabel("$T$ under $H_0$: $t$-distribution, $\\mathrm{df} = 15$")
ax.set_ylabel("Density")
tidy(ax)
fig.tight_layout()
save(fig, "rev_cafe_pvalue.png")

# ---- exercise: bottling plant, T = 2.4, df = 63 -------------------------
t63 = stats.t.ppf(0.975, 63)
test_picture(63, t63, 2.4, "rev_bottling_test.png", obs_label="observed\n$T = 2.40$",
             obs_xy=(3.25, 0.31))
