# -*- coding: utf-8 -*-
import sys
from pathlib import Path

sys.path.insert(0, r"F:\github装饰\math-paper-cn\演示图片\scripts")
import fig_common as fc

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.cm import ScalarMappable
from matplotlib.colors import Normalize
from matplotlib.patches import Circle
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401

fc.apply_style()
rng = np.random.default_rng(20260614)


def label3d(ax, s, x=0.03, y=1.02):
    ax.text2D(x, y, s, transform=ax.transAxes, fontsize=11.0, fontweight="bold",
              color="#222222", ha="left", va="bottom")

OUT = Path(r"F:\github装饰\math-paper-cn\演示图片")
fig, axs = fc.make_canvas(180, 160, 3, 2)

D = 2.0
A = D / 2.0
U = 10.0
RHO = 1.2
QINF = 0.5 * RHO * U ** 2

L = 6.0
n_ph = 30
n_ax = 15
ph = np.linspace(0.0, 2 * np.pi, n_ph)
zv = np.linspace(-L / 2, L / 2, n_ax)
PH, ZG = np.meshgrid(ph, zv)
XS = A * np.cos(PH)
YS = A * np.sin(PH)

# ---------------------------------------------------------------- A: mesh geometry
axs[0, 0].remove()
axA = fig.add_subplot(3, 2, 1, projection="3d")
axs[0, 0] = axA
axA.plot_wireframe(XS, YS, ZG, rstride=1, cstride=1, color="#8A8A8A", lw=0.35)
axA.plot_wireframe(XS, YS, ZG, rstride=n_ax, cstride=1, color="#444444", lw=0.9)
axA.quiver(0, 0, 0, 1.6, 0, 0, color="#B64342", lw=1.4, arrow_length_ratio=0.18)
axA.quiver(0, 0, 0, 0, 1.6, 0, color="#4F8A4B", lw=1.4, arrow_length_ratio=0.18)
axA.quiver(0, 0, 0, 0, 0, 1.6, color="#0F4D92", lw=1.4, arrow_length_ratio=0.18)
axA.text(1.8, 0, 0, "x", fontsize=7)
axA.text(0, 1.8, 0, "y", fontsize=7)
axA.text(0, 0, 1.9, "z", fontsize=7)
axA.text(0, 0, -L / 2 - 1.1, "Inlet\nU = 10 m/s", fontsize=6.5, ha="center", color="#0F4D92")
axA.text(0, 0, L / 2 + 0.7, "Outlet\np = 0 (gauge)", fontsize=6.5, ha="center", color="#B64342")
axA.set_xlim(-1.8, 1.8)
axA.set_ylim(-1.8, 1.8)
axA.set_zlim(-4.5, 4.5)
axA.set_box_aspect((1, 1, 2.2))
axA.set_xlabel("x (m)", fontsize=6.5)
axA.set_ylabel("y (m)", fontsize=6.5)
axA.set_zlabel("z (m)", fontsize=6.5)
axA.tick_params(labelsize=6.0)
for pane in (axA.xaxis.pane, axA.yaxis.pane, axA.zaxis.pane):
    pane.set_facecolor("white")
axA.xaxis.pane.set_edgecolor("#DDDDDD")
axA.yaxis.pane.set_edgecolor("#DDDDDD")
axA.zaxis.pane.set_edgecolor("#DDDDDD")
label3d(axA, "A")

# ---------------------------------------------------------------- B: pressure field
axs[0, 1].remove()
axB = fig.add_subplot(3, 2, 2, projection="3d")
axs[0, 1] = axB
p_surf = (1.0 - 4.0 * np.sin(PH) ** 2) * QINF
p_face = 0.25 * (p_surf[:-1, :-1] + p_surf[1:, :-1] + p_surf[:-1, 1:] + p_surf[1:, 1:])
vmin_p, vmax_p = p_surf.min(), p_surf.max()
cmapP = plt.cm.viridis
facecolors = cmapP((p_face - vmin_p) / (vmax_p - vmin_p))
axB.plot_surface(XS, YS, ZG, facecolors=facecolors, rstride=1, cstride=1,
                 linewidth=0.15, edgecolor="#222222", antialiased=False)
sm = ScalarMappable(Normalize(vmin_p, vmax_p), cmap=cmapP)
sm.set_array(np.linspace(vmin_p, vmax_p, 64))
cb = fig.colorbar(sm, ax=axB, fraction=0.028, pad=0.06)
cb.set_label("Pressure (Pa)", fontsize=7.0)
cb.ax.tick_params(labelsize=6.0)
axB.set_box_aspect((1, 1, 2.2))
axB.set_xlim(-1.8, 1.8)
axB.set_ylim(-1.8, 1.8)
axB.set_zlim(-4.5, 4.5)
axB.set_xlabel("x (m)", fontsize=6.5)
axB.set_ylabel("y (m)", fontsize=6.5)
axB.set_zlabel("z (m)", fontsize=6.5)
axB.tick_params(labelsize=6.0)
for pane in (axB.xaxis.pane, axB.yaxis.pane, axB.zaxis.pane):
    pane.set_facecolor("white")
axB.xaxis.pane.set_edgecolor("#DDDDDD")
axB.yaxis.pane.set_edgecolor("#DDDDDD")
axB.zaxis.pane.set_edgecolor("#DDDDDD")
axB.text(0, 0, L / 2 + 1.2, "Potential flow,\ninstantaneous",
         fontsize=6.0, ha="center")
label3d(axB, "B")

# ---------------------------------------------------------------- C: streamlines
axC = axs[1, 0]
nx, ny = 150, 110
xg = np.linspace(-4 * A, 6 * A, nx)
yg = np.linspace(-3 * A, 3 * A, ny)
X, Y = np.meshgrid(xg, yg)
R2 = X ** 2 + Y ** 2
A2 = A ** 2
ux = U * (1.0 + A2 * (Y ** 2 - X ** 2) / R2 ** 2)
uy = -2.0 * U * A2 * X * Y / R2 ** 2
wake = np.exp(-((X - 0.6 * A) / (1.6 * A)) ** 2) * np.exp(-(Y / (0.75 * A)) ** 2)
ux = ux - 0.62 * U * wake
uy = uy + 0.10 * U * wake * np.sin(np.pi * Y / (2 * A))
mag = np.hypot(ux, uy)
lw = np.clip(mag / U, 0.15, 1.0)
lp = axC.streamplot(X, Y, ux, uy, color=mag, cmap="viridis", linewidth=lw,
                    density=(1.25, 1.2), arrowsize=0.7, zorder=3)
seedy = np.linspace(-2.2 * A, 2.2 * A, 12)
axC.plot(-3.2 * A * np.ones_like(seedy), seedy, "o", ms=2.0, color="#222222", zorder=5)
axC.text(-3.2 * A, -2.6 * A, "seeds: x = −3.2D, uniform y", fontsize=4.8, ha="center")
axC.add_patch(Circle((0, 0), A, fc="#E8E8E8", ec="#222222", lw=1.2, zorder=4))
axC.set_xlabel("x (m)")
axC.set_ylabel("y (m)")
axC.set_title("Streamwise velocity field (steady, 2-D slice)", fontsize=7.0)
fc.colorbar(fig, lp.lines, ax=axC, label="|u| (m/s)", size=0.03, pad=0.02)
fc.add_panel_label(axC, "C")

# ---------------------------------------------------------------- D: centerline profile
axD = axs[1, 1]
xd = np.linspace(-3.5 * A, 5.5 * A, 400)
simU = np.where(xd < 0, U * (1.0 - A2 / xd ** 2),
                U * (1.0 - 0.52 * np.exp(-(xd - 0.4 * A) / (1.35 * A))))
xexp = np.linspace(-3 * A, 5 * A, 24)
selexp = np.where(xexp < 0, U * (1.0 - A2 / xexp ** 2),
                  U * (1.0 - 0.52 * np.exp(-(xexp - 0.4 * A) / (1.35 * A))))
exp = selexp + rng.normal(0.00, 0.045 * U, len(xexp)) + 0.02 * U * (xexp > 1.0)
errs = 0.06 * U * np.ones_like(xexp) + 0.03 * U * (xexp > 1.0)
axD.plot(xd, simU / U, color="#222222", lw=1.5, label="CFD (steady RANS)")
axD.errorbar(xexp, exp / U, yerr=errs / U, fmt="o", ms=3.0, lw=0.8,
             color=fc.CB[0], capsize=2.0, label="Experiment (PIV)", zorder=4)
axD.axvline(-A, color="#999999", ls=":", lw=0.8)
axD.axvline(A, color="#999999", ls=":", lw=0.8)
diff = np.interp(xexp, xd, simU) / U - exp / U
rmse = np.sqrt(np.mean(diff ** 2))
bias = float(np.mean(diff))
se_b = float(np.std(diff, ddof=1) / np.sqrt(len(diff)))
nrmse = rmse * 100.0
axD.text(0.04, 0.96, "NRMSE = {:.1f}%\nbias = {:+.3f} (u/U)\n95% CI = {:+.3f} ± {:.3f}".format(
    nrmse, bias, bias, 1.96 * se_b), transform=axD.transAxes, fontsize=5.5, va="top")
axD.set_xlabel("x / D")
axD.set_ylabel("u / U$_{\\infty}$")
axD.set_ylim(0.0, 1.35)
axD.set_title("Centerline profile (y = 0)", fontsize=7.0)
axD.legend(loc="lower left", fontsize=5.5, frameon=False)
fc.add_panel_label(axD, "D")

# ---------------------------------------------------------------- E: convergence
axE = axs[2, 0]
it = np.arange(0, 600)
base = np.array([0.32, 0.30, 0.28])
slope = np.array([1.0 / 75, 1.0 / 82, 1.0 / 96])
res = 10.0 ** (-(base[:, None] + slope[:, None] * it))
res *= 10.0 ** (0.10 * np.sin(it[None, :] / 18.0 + np.array([0.3, 1.1, 2.0])[:, None]))
res = np.maximum(res, 2e-7)
for r, lab, col in zip(res, ["u-residual", "v-residual", "p-residual"],
                        [fc.CB[4], fc.CB[0], fc.CB[2]]):
    axE.semilogy(it, r, lw=1.0, color=col, label=lab)
axE.set_xlabel("Nonlinear iteration")
axE.set_ylabel("Residual")
axE.set_ylim(1e-7, 1.0)
axE.legend(fontsize=5.5, frameon=False, loc="upper right")
axE.set_title("Solver convergence (steady, SIMPLE)", fontsize=7.0)

ins = axE.inset_axes([0.42, 0.40, 0.55, 0.52])
cells = np.array([0.4, 1.2, 3.6])
cd = np.array([1.253, 1.226, 1.217])
ins.plot(cells, cd, "-", color="#9AA0A6", lw=0.8, zorder=1)
ins.scatter(cells, cd, s=16, color="#222222", zorder=3)
ins.scatter([1.2], [1.226], s=70, facecolor="none", edgecolor=fc.PALETTE["red"],
            lw=1.4, zorder=4)
ins.annotate("mesh selected:\n1.2M cells", xy=(1.2, 1.226), xytext=(2.1, 1.205),
             fontsize=5.5, arrowprops=dict(arrowstyle="-", lw=0.6, color="#222222"))
ins.set_xlabel("Cell count (M)", fontsize=6.0)
ins.set_ylabel("C$_D$", fontsize=6.0)
ins.tick_params(labelsize=5.5)
ins.text(0.4, 1.216 + 0.012, "GCI ≈ 1.4%", fontsize=5.0, ha="center")
fc.add_panel_label(axE, "E")

# ---------------------------------------------------------------- F: error field
axF = axs[2, 1]
xerr = np.linspace(-3.5 * A, 5.5 * A, 180)
yerr = np.linspace(-3 * A, 3 * A, 130)
Xe, Ye = np.meshgrid(xerr, yerr)
R2e = Xe ** 2 + Ye ** 2
uxe = U * (1.0 + A2 * (Ye ** 2 - Xe ** 2) / R2e ** 2)
uye = -2.0 * U * A2 * Xe * Ye / R2e ** 2
wakee = np.exp(-((Xe - 0.6 * A) / (1.6 * A)) ** 2) * np.exp(-(Ye / (0.75 * A)) ** 2)
uxe = uxe - 0.62 * U * wakee
magsim = np.hypot(uxe, uye)
masexp = magsim * (1.0 - 0.14 * wakee) + rng.normal(0, 0.02 * U, magsim.shape)
errf = (magsim - masexp) / U
levels = np.linspace(-0.30, 0.30, 25)
imF = axF.contourf(Xe, Ye, errf, levels=levels, cmap="RdBu_r", extend="both")
csT = axF.contour(Xe, Ye, errf, levels=[-0.1, 0.1], colors=[fc.PALETTE["red"]],
                  linewidths=1.1)
axF.add_patch(Circle((0, 0), A, fc="#E8E8E8", ec="#222222", lw=1.2, zorder=5))
axF.clabel(csT, fontsize=5.0, fmt="±0.10")
fc.colorbar(fig, imF, ax=axF, label="(sim − exp) Δu / U", size=0.03, pad=0.02)
axF.set_xlabel("x (m)")
axF.set_ylabel("y (m)")
axF.set_title("Signed error field vs experiment", fontsize=7.0)

hax = axF.inset_axes([0.50, 0.08, 0.47, 0.34])
aerr = np.abs(errf[(Xe ** 2 + Ye ** 2) > A ** 2]).ravel()
hax.hist(aerr, bins=np.linspace(0, 0.35, 24), color="#9AA0A6", alpha=0.9, lw=0)
hax.axvline(0.10, color=fc.PALETTE["red"], lw=1.0, ls="--")
hax.text(0.115, hax.get_ylim()[1] * 0.75, "tolerance\n0.10", fontsize=4.2, color=fc.PALETTE["red"])
hax.set_xlabel("|Δu| / U", fontsize=5.5)
hax.set_ylabel("Count", fontsize=5.5)
hax.tick_params(labelsize=5.0)
frac_bad = float((aerr > 0.10).mean())
hax.set_title("abs. error hist — {:.1f}% cells > tol".format(frac_bad * 100),
              fontsize=5.0, pad=6)
fc.add_panel_label(axF, "F")

fc.save_fig(fig, OUT / "fig14_CFD_FEA_Simulation")
print("fig14 done")
