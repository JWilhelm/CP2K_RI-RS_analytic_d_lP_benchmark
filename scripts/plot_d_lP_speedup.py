import re, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 9, "mathtext.fontset": "custom",
                     "mathtext.it": "Liberation Sans:italic", "mathtext.rm": "Liberation Sans"})
leg = dict(frameon=True, fancybox=False, edgecolor="black", facecolor="white", framealpha=1)
W = 6.5
cB, cF, cM = "#c0392b", "#2e86c1", "#7f8c8d"

def bars(ax, names, series, labels, colors, ymax, step, minor):
    x = np.arange(len(names)); w = 0.8 / len(series)
    for i, (s, l, c) in enumerate(zip(series, labels, colors)):
        b = ax.bar(x + (i - (len(series) - 1) / 2) * w, s, w, label=l, color=c)
        for r, v in zip(b, s):
            ax.text(r.get_x() + r.get_width() / 2, v + ymax * 0.01, f"{v:.0f}", ha="center", va="bottom", fontsize=7)
    ax.set_xticks(x, names); ax.set_ylim(0, ymax)
    ax.yaxis.set_major_locator(MultipleLocator(step)); ax.yaxis.set_minor_locator(MultipleLocator(minor))
    ax.grid(axis="y", lw=0.4, alpha=0.5); ax.set_axisbelow(True)

# Fig 4: 31 cases, current master vs fixed code (PR1 port), d_lP times
t = {}
# times_31.txt: case, d_lP master [s], d_lP PR [s], total master [s], total PR [s]
for l in open("times_31.txt"):
    c, m, p, tm, tp = l.split(); t[c] = (float(m), float(p))
def label(c):
    c = c.replace("_GTH_q20_q6", "").replace("_GTH_q21_q5", "").replace("_wurtzite", "").replace("BN_cubic", "c-BN").replace("2D_", "")
    c = c.replace("aug-SZ2", "aug-SZV-MOLOPT-GTH-tier-2 12x12x12").replace("aug-TZ2", "aug-TZVP-MOLOPT-GTH-tier-2 12x12x12")
    c = c.replace("MoS2_aug-SZV-MOLOPT-GTH-tier-2 12x12x12", "MoS2_aug-SZV-MOLOPT-GTH-tier-2 16x16x1").replace("MoS2_aug-TZVP-MOLOPT-GTH-tier-2 12x12x12", "MoS2_aug-TZVP-MOLOPT-GTH-tier-2 16x16x1").replace("WSe2_aug-SZV-MOLOPT-GTH-tier-2 12x12x12", "WSe2_aug-SZV-MOLOPT-GTH-tier-2 16x16x1")
    c = c.replace("_k6x6x6", " 6x6x6").replace("gw_", "G0W0 ").replace("rpa_", "RPA ").replace("_", " ").replace("TiO2 anatase", "anatase TiO$_2$").replace("MoS2", "MoS$_2$").replace("WSe2", "WSe$_2$").replace("G0W0", "G$_0$W$_0$")
    return c
cases = sorted(t, key=lambda c: t[c][0] / t[c][1])
fig, ax = plt.subplots(figsize=(W, 5.2))
y = np.arange(len(cases)); r = [t[c][0] / t[c][1] for c in cases]
ax.barh(y, r, color=cF)
for yi, c in zip(y, cases):
    ax.text(t[c][0] / t[c][1] + 0.03, yi, f"{t[c][0]:.1f} s → {t[c][1]:.1f} s", va="center", fontsize=6.5)
ax.set_yticks(y, [label(c) for c in cases], fontsize=6.5)
ax.axvline(1, color="black", lw=0.8); ax.set_xlim(0, 4)
ax.xaxis.set_major_locator(MultipleLocator(1)); ax.xaxis.set_minor_locator(MultipleLocator(0.2))
ax.set_xlabel(r"speedup of $d_{lP}$: time current CP2K master / time with this PR")
ax.grid(axis="x", lw=0.4, alpha=0.5); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig("d_lP_speedup_31_cases.png", dpi=200)
#")
