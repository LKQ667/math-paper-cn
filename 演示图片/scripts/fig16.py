# -*- coding: utf-8 -*-
import sys
from pathlib import Path

sys.path.insert(0, r"F:\github装饰\math-paper-cn\演示图片\scripts")
import fig_common as fc

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.sankey import Sankey

fc.apply_style()
rng = np.random.default_rng(20260716)

OUT = Path(r"F:\github装饰\math-paper-cn\演示图片")
fig, axs = fc.make_canvas(180, 170, 3, 2, hspace=0.38)

GW = 1000.0  # MW per GW for clarity; values below in MW
IN = 2000.0

# ---------------------------------------------------------------- A: schematic
axA = axs[0, 0]
axA.set_xlim(0, 10)
axA.set_ylim(0, 8)
axA.axis("off")
fc.flow_box(axA, 1.0, 6.5, 1.8, 1.1, "Coal supply\n2.0 GW", fc="#FDF2E9", ec="#B64342")
fc.flow_box(axA, 3.6, 6.5, 1.7, 1.2, "Boiler\n(combustion)", fc="#F2F4F8")
fc.flow_box(axA, 6.1, 6.5, 1.7, 1.2, "Steam turbine\n(Rankine)", fc="#F2F4F8")
fc.flow_box(axA, 8.6, 6.5, 1.7, 1.2, "Generator", fc="#F2F4F8")
fc.flow_box(axA, 9.7, 3.2, 0.5, 1.2, "Grid", fc="#E7F0F9", ec="#0F4D92", fs=6.5, bold=True)
fc.flow_box(axA, 3.6, 1.6, 1.7, 1.0, "Flue gas\nloss", fc="#FBEAEA", ec="#B64342")
fc.flow_box(axA, 6.1, 1.6, 1.7, 1.0, "Condenser\nrejected heat", fc="#FBEAEA", ec="#B64342")
fc.flow_box(axA, 8.6, 1.6, 1.7, 1.0, "Aux. power\n& losses", fc="#FBEAEA", ec="#B64342")
fc.flow_arrow(axA, 1.9, 6.5, 2.75, 6.5)
fc.flow_arrow(axA, 4.45, 6.5, 5.25, 6.5)
fc.flow_arrow(axA, 6.95, 6.5, 7.75, 6.5)
fc.flow_arrow(axA, 9.45, 6.5, 9.45, 3.8)
fc.flow_arrow(axA, 3.6, 5.9, 3.6, 2.1)
fc.flow_arrow(axA, 6.1, 5.9, 6.1, 2.1)
fc.flow_arrow(axA, 8.6, 5.9, 8.6, 2.1)
fc.flow_arrow(axA, 0.1, 2.4, 0.1, 4.9, color="#777777")
axA.plot([0.28, 9.9], [2.75, 2.75], color="#777777", lw=0.6, ls="--")
axA.plot([9.9, 9.9], [2.75, 2.15], color="#777777", lw=0.6, ls="--")
axA.plot([9.9, 0.28], [2.15, 2.15], color="#777777", lw=0.6, ls="--")
axA.plot([0.28, 0.28], [2.15, 2.75], color="#777777", lw=0.6, ls="--")
axA.text(0.35, 2.45, "study boundary", fontsize=5.5, color="#555555", rotation=90,
         va="center")
axA.text(5.0, 7.85, "Functional unit: 1 MWh$_e$ delivered  ·  Reference year: 2020  ·  flow unit: MW",
         fontsize=4.8, va="top", ha="center")
axA.text(5.0, 0.5, "Losses = physical + conversion losses (no recycling in baseline)",
         fontsize=5.5, ha="center", color="#555555")
fc.add_panel_label(axA, "A")

# ---------------------------------------------------------------- B: Sankey
axB = axs[1, 0]
sankey = Sankey(ax=axB, scale=0.0028, offset=0.08, unit="", format="",
                head_angle=115, shoulder=0.03, margin=0.18)
d0 = sankey.add(flows=[2000, -1850, -150],
                labels=["", "", ""],
                orientations=[0, 0, 1],
                pathlengths=[0.65, 0.55, 0.65],
                trunklength=2.0,
                facecolor=fc.CB[4])
d1 = sankey.add(flows=[1850, -1500, -350],
                labels=["", "", ""],
                orientations=[0, 0, 1],
                pathlengths=[0.55, 0.55, 0.55],
                prior=0, connect=(1, 0),
                facecolor=fc.CB[0])
d2 = sankey.add(flows=[1500, -1425, -75],
                labels=["", "", ""],
                orientations=[0, 0, 1],
                pathlengths=[0.55, 0.55, 0.55],
                prior=1, connect=(1, 0),
                facecolor=fc.CB[2])
diagrams = d0.finish()
# 手动放置标签，避免重叠
lbls = [
    (0.08, 0.55, "Coal input\n2000 GW", "#5A3A20"),
    (0.52, 0.82, "Flue-gas loss\n150 GW", "#884444"),
    (0.48, 0.60, "Shaft power\n1850 GW", "#553300"),
    (0.80, 0.82, "Condenser heat\n350 GW", "#884444"),
    (0.72, 0.50, "Grid delivery\n1425 GW", "#005533"),
    (0.88, 0.72, "Aux. power\n75 GW", "#884444"),
    (0.10, 0.85, "BOILER", fc.CB[4]),
    (0.42, 0.72, "TURBINE", fc.CB[0]),
    (0.68, 0.85, "GENERATOR", fc.CB[2]),
]
for x, y, txt, col in lbls:
    axB.text(x, y, txt, transform=axB.transAxes, fontsize=4.5, color=col,
             ha="left", va="center", fontweight="bold")
axB.set_xlim(-4.5, 5.5)
axB.set_ylim(-7.0, 7.0)
axB.set_xticks([])
axB.set_yticks([])
for sp in axB.spines.values():
    sp.set_visible(False)
axB.text(0.03, 0.01, "Flow width ∝ value (MW, 1 unit = 250 MW)\n"
         "Other threshold: flows < 2% of input aggregated\n"
         "max node balance error = 0 MW (tol. 0.1%)",
         transform=axB.transAxes, fontsize=4.2, va="bottom")
fc.add_panel_label(axB, "B")

# ---------------------------------------------------------------- C: stage efficiency
axC = axs[0, 1]
stages = ["Boiler", "Turbine", "Generator", "Overall system"]
eta = np.array([92.5, 81.1, 95.0, 71.25])
err = np.array([1.2, 1.5, 0.8, 1.8])
ypos = np.arange(len(stages))[::-1]
axC.errorbar(eta, ypos, xerr=err, fmt="none", ecolor="#666666", elinewidth=1.2,
             capsize=3, zorder=2)
axC.scatter(eta, ypos, s=34, c=[fc.CB[4], fc.CB[0], fc.CB[2], "#222222"],
            edgecolors="white", lw=0.5, zorder=3)
axC.axvline(eta[-1], color="#9AA0A6", ls="--", lw=0.9)
axC.text(eta[-1] + 0.4, -0.35, "system overall {:.1f}%".format(eta[-1]),
         fontsize=5.5, color="#555555")
axC.set_yticks(ypos)
axC.set_yticklabels(stages)
axC.set_xlabel("Stage efficiency (%)")
axC.set_xlim(60, 100)
axC.set_title("Stage-wise conversion efficiency", fontsize=7.0)
axC.text(0.03, 0.97, "point ± 95% uncertainty\n(propagated from flow SDs)\n"
         "efficiency ≠ share of total output",
         transform=axC.transAxes, fontsize=5.5, va="top")
fc.add_panel_label(axC, "C")

# ---------------------------------------------------------------- D: loss decomposition
axD = axs[1, 1]
loss_names = ["Rejected heat\n(condenser)", "Flue-gas\nloss", "Aux. power\n& generator",
              "Balance error"]
loss_v = np.array([350.0, 150.0, 75.0, 0.0])
loss_er = np.array([24.0, 13.0, 8.0, 5.0])
order = np.argsort(-loss_v)
ln = np.array(loss_names)[order]
lv = loss_v[order]
le = loss_er[order]
ypos = np.arange(len(ln))
axD.axvline(0, color="#8A8A8A", lw=0.7)
axD.hlines(ypos, np.zeros_like(lv), lv, color="#9AA0A6", lw=1.3)
axD.errorbar(lv, ypos, xerr=le, fmt="none", ecolor="#666666", elinewidth=0.9,
             capsize=2.5, zorder=2)
axD.scatter(lv, ypos, s=40, c=fc.PALETTE["coral"], edgecolors="#222222", lw=0.4,
            zorder=3)
for yi, (v, e) in zip(ypos, zip(lv, le)):
    if v > 1:
        axD.text(v + e + 12, yi, "{:.0f} MW · {:.1f}% of input".format(
            v, v / IN * 100), va="center", fontsize=5.0)
    else:
        axD.text(v + e + 8, yi + 0.25, "{:.0f} MW · {:.1f}%".format(
            v, v / IN * 100), va="bottom", fontsize=4.5, color="#888888")
axD.set_yticks(ypos)
axD.set_yticklabels(ln)
axD.set_xlabel("Loss (MW)")
axD.set_xlim(0, 560)
axD.set_title("Loss decomposition (ranked by magnitude)", fontsize=7.0, pad=14)
axD.text(0.03, 0.97, "uncertainty bars: ±10% of loss ± 5 MW\n"
         "balance error 0.0% — conservation holds",
         transform=axD.transAxes, fontsize=4.2, va="top")
fc.add_panel_label(axD, "D")

# ---------------------------------------------------------------- E: scenario comparison
axE = axs[2, 0]
rows = ["Total input", "Useful output", "Emissions", "System efficiency"]
base = np.array([100.0, 100.0, 100.0, 100.0])
sc1 = np.array([94.0, 97.0, 96.0, 103.0])
sc2 = np.array([108.0, 92.0, 62.0, 85.0])
sc3 = np.array([78.0, 95.0, 40.0, 122.0])
scols = {1: fc.CB[0], 2: fc.CB[3], 3: fc.CB[2]}
scname = {1: "S1 efficiency", 2: "S2 CCS", 3: "S3 decarbon."}
ypos = np.arange(len(rows))[::-1]
for s, arr in ((1, sc1), (2, sc2), (3, sc3)):
    for yi, (b0, v) in zip(ypos, zip(base, arr)):
        axE.plot([b0, v], [yi, yi], color=scols[s], lw=1.0, alpha=0.9, zorder=1)
axE.scatter([100] * 4, ypos, s=26, c="#222222", edgecolors="white", lw=0.4, zorder=3,
            label="Baseline")
for s, arr in ((1, sc1), (2, sc2), (3, sc3)):
    axE.scatter(arr, ypos, s=26, c=scols[s], edgecolors="white", lw=0.4, zorder=3,
                label=scname[s])
for yi, (n, v1, v2, v3) in zip(ypos, zip(rows, sc1, sc2, sc3)):
    axE.text(v1 + 1.5, yi + 0.28, "{:+.0f}%".format(v1 - 100), fontsize=4.5, color=scols[1])
    axE.text(v3 + 1.5, yi - 0.28, "{:+.0f}%".format(v3 - 100), fontsize=4.5, color=scols[3])
    axE.text(112.5, yi + 0.35, "{:+.0f}%".format(v2 - 100), fontsize=4.5, color=scols[2])
axE.text(110, 3.95, "S2 violates node balance\n(in > out + losses)", fontsize=3.8,
         color=scols[2], va="bottom")
axE.scatter([108], [3.0], s=90, facecolor="none", edgecolor=fc.PALETTE["red"], lw=1.1)
axE.set_yticks(ypos)
axE.set_yticklabels(rows)
axE.set_xlabel("Value relative to baseline (%)")
axE.set_xlim(30, 135)
axE.set_title("Scenario comparison (baseline = 100)", fontsize=7.0, pad=18)
axE.legend(loc="lower left", fontsize=5.0, frameon=False, ncol=2)
axE.text(0.03, 0.97, "absolute Δ (MW): input 2000→1760 (S3); output 1425→1354 (S3)",
         transform=axE.transAxes, fontsize=5.0, va="top")
fc.add_panel_label(axE, "E")

# ---------------------------------------------------------------- F: temporal transition
axF = axs[2, 1]
yr = np.arange(2005, 2036)
t = (yr - 2005) / 30.0
inp = 17.5 + 3.6 * np.exp(-((t - 0.5) / 0.42) ** 2) - 1.4 * np.maximum(t - 0.62, 0)
eff = 0.685 + 0.085 * (1 - np.exp(-(t + 0.15) / 0.5))
out = inp * eff
loss = inp - out
un = 0.025 + 0.065 * t
for yv, col, lab in ((inp, fc.CB[4], "Input (coal + biomass)"),
                     (out, fc.CB[2], "Useful output"),
                     (loss, fc.CB[0], "Total losses")):
    axF.plot(yr, yv, color=col, lw=1.3, label=lab)
    axF.fill_between(yr, yv * (1 - un), yv * (1 + un), color=col, alpha=0.16, lw=0)
miles = [(2012, "Renewable\nstd."), (2020, "Grid\nparity"),
         (2027, "CCS\nmandate"), (2030, "Carbon\npeak"), (2034, "Phase-out")]
for my, mlab in miles:
    axF.axvline(my, color="#8A8A8A", lw=0.7, ls=":")
    axF.text(my, 29.0, mlab, fontsize=3.2, ha="center", color="#444444")
axF.set_xlim(2005, 2035)
axF.set_ylim(0, 30)
axF.set_xlabel("Year")
axF.set_ylabel("Energy (TWh / yr)")
axF.set_title("Temporal energy transition (baseline plant, 2005–2035)",
              fontsize=7.0)
axF.legend(loc="upper right", fontsize=4.5, frameon=False, ncol=1)
axF.text(0.03, 0.02, "bands: ±2.5% (2005) → ±9% (2035) uncertainty",
         transform=axF.transAxes, fontsize=3.8, va="bottom")
fc.add_panel_label(axF, "F")

fc.save_fig(fig, OUT / "fig16_EnergyMaterialSankey")
print("fig16 done")
