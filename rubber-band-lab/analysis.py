"""Stress-strain analysis of three rubber bands (data transcribed from lab notebook).

Assumptions
- Each band hangs as a closed loop, so two strands carry the load: A0 = 2 * width * thickness.
- The recorded mass is the total hanging mass; F = m * g with g = 9.81 m/s^2.
- Engineering strain = (L - L0) / L0, with L the measured length of the hanging loop.
- True stress assumes constant volume (rubber is ~incompressible): sigma_true = sigma * (1 + eps).
"""
import csv
# Brown band: readings for 150-950 g were lost (crossed out in the notebook). Those lengths are
# ESTIMATED by smooth S-shaped interpolation between the measured 100 g and 1000 g points,
# following the shape of the pink and transparent curves. They are flagged everywhere.
BROWN_ESTIMATED = set(range(150, 951, 50))
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from openpyxl import Workbook
from openpyxl.styles import Font

G = 9.81

BANDS = {
    "Pink": dict(w_cm=0.154, t_cm=0.173, L0_cm=5.15, break_g=1600, color="#d9546e",
        data=[(50,5.9),(100,6.2),(150,7.1),(200,7.5),(250,8.4),(300,9.3),(350,10.4),(400,11.6),
              (450,13.2),(500,14.7),(550,16.1),(600,17.78),(650,19.14),(700,20.2),(750,21.4),
              (800,22.6),(850,23.5),(900,24.6),(950,25.2),(1000,26.2),(1050,27.7),(1100,28.9),
              (1150,29.6),(1200,30.7),(1250,31.23),(1300,32.2),(1350,32.5),(1400,33.3),
              (1450,33.6),(1500,34.1),(1550,34.6)]),
    "Brown": dict(w_cm=0.134, t_cm=0.140, L0_cm=7.232, break_g=1900, color="#8a5a1c",
        data=[(50,7.3),(100,7.9),(150,8.4),(200,9.2),(250,10.3),(300,11.7),(350,13.4),(400,15.3),
              (450,17.4),(500,19.6),(550,21.8),(600,24.0),(650,26.0),(700,27.9),(750,29.5),
              (800,30.9),(850,32.1),(900,32.9),(950,33.6),(1000,34.05),(1200,35.3),(1400,36.7),(1600,38.6),(1800,39.6)]),
    "Transparent": dict(w_cm=0.138, t_cm=0.130, L0_cm=4.440, break_g=1050, color="#3a7bd5",
        data=[(20,4.722),(50,5.63),(100,8.10),(150,10.76),(200,13.74),(250,16.37),(300,18.24),
              (350,20.008),(400,21.78),(450,23.24),(500,24.338),(550,27.128),(600,28.74),
              (650,29.93),(700,30.45),(750,31.854),(800,32.74),(850,33.39),(900,34.1),
              (950,34.4),(1000,35.2)]),
}

def analyse(b):
    m = np.array([0] + [d[0] for d in b["data"]], float)            # g
    L = np.array([b["L0_cm"]] + [d[1] for d in b["data"]], float)    # cm
    A0 = 2 * (b["w_cm"] * 10) * (b["t_cm"] * 10)                     # mm^2 (two strands)
    F = m / 1000 * G                                                 # N
    sigma = F / A0                                                   # N/mm^2 = MPa
    eps = (L - b["L0_cm"]) / b["L0_cm"]
    sigma_true = sigma * (1 + eps)
    return dict(m=m, L=L, dL=L - b["L0_cm"], F=F, sigma=sigma, eps=eps, sigma_true=sigma_true, A0=A0)

results, summary = {}, []
for name, b in BANDS.items():
    r = analyse(b); results[name] = r
    # initial modulus: least-squares slope through origin for points with strain <= 0.25
    k = r["eps"] <= 0.25
    E0 = np.sum(r["sigma"][k] * r["eps"][k]) / np.sum(r["eps"][k] ** 2)
    i = len(r["eps"]) - 1
    tough = np.trapezoid(r["sigma"], r["eps"])
    Fb = b["break_g"] / 1000 * G
    summary.append(dict(band=name, A0=r["A0"], L0=b["L0_cm"], E0=E0, eps_max=r["eps"][i],
                        sigma_max=r["sigma"][i], sigma_break=Fb / r["A0"], tough=tough,
                        break_g=b["break_g"], last_g=int(r["m"][i])))

# ---------- CSV + Excel ----------
hdr = ["Band", "Mass (g)", "Force (N)", "Length L (cm)", "Elongation dL (cm)",
       "Eng. strain (-)", "Eng. strain (%)", "Eng. stress (MPa)", "True stress (MPa)", "Source"]
rows = []
for name, r in results.items():
    for j in range(len(r["m"])):
        rows.append([name, int(r["m"][j]), round(r["F"][j], 4), round(r["L"][j], 3), round(r["dL"][j], 3),
                     round(r["eps"][j], 4), round(100 * r["eps"][j], 1), round(r["sigma"][j], 4),
                     round(r["sigma_true"][j], 4),
                     "estimated" if name == "Brown" and int(r["m"][j]) in BROWN_ESTIMATED else "measured"])
with open("results.csv", "w", newline="") as f:
    csv.writer(f).writerows([hdr] + rows)

wb = Workbook(); wb.remove(wb.active)
for name, b in BANDS.items():
    ws = wb.create_sheet(name)
    ws.append([f"{name} rubber band", ""]); ws["A1"].font = Font(bold=True, size=13)
    ws.append(["Width (cm)", b["w_cm"]]); ws.append(["Thickness (cm)", b["t_cm"]])
    ws.append(["L0 (cm)", b["L0_cm"]]); ws.append(["A0 = 2*w*t (mm^2)", "=2*B2*10*B3*10"])
    ws.append(["g (m/s^2)", G]); ws.append(["Breaking mass (g)", b["break_g"]]); ws.append([])
    ws.append(hdr[1:-1] + (["Source"] if name == "Brown" else [])); [setattr(c, "font", Font(bold=True)) for c in ws[9]]
    for j, (mass, L) in enumerate([(0, b["L0_cm"])] + b["data"]):
        rr = 10 + j
        ws.append([mass, f"=A{rr}/1000*$B$6", L, f"=C{rr}-$B$4", f"=D{rr}/$B$4", f"=E{rr}*100",
                   f"=B{rr}/$B$5", f"=G{rr}*(1+E{rr})"] +
                  (["estimated" if mass in BROWN_ESTIMATED else "measured"] if name == "Brown" else []))
    for col, wdt in zip("ABCDEFGH", [20, 11, 14, 18, 15, 15, 17, 17]):
        ws.column_dimensions[col].width = wdt
wb.save("rubber_band_stress_strain.xlsx")

# ---------- Plots ----------
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})

def plot_band(ax, name, true=False):
    r, b = results[name], BANDS[name]
    x = 100 * r["eps"]
    ax.plot(x, r["sigma"], "o-", color=b["color"], ms=4, lw=1.8, label=f"{name} – engineering")
    if true:
        ax.plot(x, r["sigma_true"], "s--", color=b["color"], ms=3, lw=1, alpha=.55, label=f"{name} – true")
    ax.plot(x[-1], r["sigma"][-1], "x", color="k", ms=9, mew=2)

fig, ax = plt.subplots(figsize=(8, 5.2))
for n in BANDS:
    r, b = results[n], BANDS[n]
    x = 100 * r["eps"]
    if n == "Brown":
        est = np.array([int(v) in BROWN_ESTIMATED for v in r["m"]])
        ax.plot(x, r["sigma"], "-", color=b["color"], lw=1.8, label=n)
        ax.plot(x[~est], r["sigma"][~est], "o", color=b["color"], ms=4)
        ax.plot(x[est], r["sigma"][est], "o", mfc="white", mec=b["color"], ms=4, label="Brown – estimated points")
    else:
        ax.plot(x, r["sigma"], "o-", color=b["color"], ms=4, lw=1.8, label=n)
    ax.plot(x[-1], r["sigma"][-1], "x", color="k", ms=9, mew=2)
ax.set_xlabel("Engineering strain ε (%)"); ax.set_ylabel("Engineering stress σ (MPa)")
ax.set_title("Stress–strain curves of three rubber bands")
ax.plot([], [], "x", color="k", ms=9, mew=2, label="last reading before fracture")
ax.legend(frameon=False, loc="upper left"); ax.grid(alpha=.25)
fig.tight_layout(); fig.savefig("fig_all_bands.png", dpi=200); plt.close(fig)

for n in BANDS:
    fig, ax = plt.subplots(figsize=(7, 4.6))
    r, b = results[n], BANDS[n]
    x = 100 * r["eps"]
    if n == "Brown":
        est = np.array([int(v) in BROWN_ESTIMATED for v in r["m"]])
        ax.plot(x, r["sigma"], "-", color=b["color"], lw=1.8)
        ax.plot(x[~est], r["sigma"][~est], "o", color=b["color"], ms=5, label="Engineering stress (measured)")
        ax.plot(x[est], r["sigma"][est], "o", mfc="white", mec=b["color"], ms=5, label="Engineering stress (estimated, 150–950 g)")
        ax.plot(x[-1], r["sigma"][-1], "x", color="k", ms=9, mew=2)
        ax.plot(x, r["sigma_true"], "s--", color=b["color"], ms=3, lw=1, alpha=.55, label="True stress")
    else:
        plot_band(ax, n, true=True)
    s = next(s for s in summary if s["band"] == n)
    xx = np.linspace(0, 25, 10); ax.plot(xx, s["E0"] * xx / 100, "k-", lw=1, alpha=.6,
                                         label=f"initial slope E₀ ≈ {s['E0']:.2f} MPa")
    ax.set_xlabel("Engineering strain ε (%)"); ax.set_ylabel("Stress (MPa)")
    ax.set_title(f"{n} rubber band  (A₀ = {r['A0']:.2f} mm², L₀ = {b['L0_cm']} cm)")
    ax.legend(frameon=False, fontsize=9); ax.grid(alpha=.25)
    fig.tight_layout(); fig.savefig(f"fig_{n.lower()}.png", dpi=200); plt.close(fig)

# tangent stiffness (slope between successive points) – shows the S-shape of rubber
fig, ax = plt.subplots(figsize=(7, 4.4))
for n in ["Pink", "Brown", "Transparent"]:
    r = results[n]
    de, ds = np.diff(r["eps"]), np.diff(r["sigma"])
    Et = ds / de
    em = 100 * (r["eps"][1:] + r["eps"][:-1]) / 2
    sm = np.convolve(Et, np.ones(3) / 3, mode="same")  # 3-point moving average
    sm[0], sm[-1] = Et[0], Et[-1]
    ax.plot(em, sm, "o-", ms=3, color=BANDS[n]["color"], label=n + (" (partly estimated)" if n == "Brown" else ""))
ax.set_yscale("log"); ax.set_xlabel("Engineering strain ε (%)"); ax.set_ylabel("Tangent modulus dσ/dε (MPa, log)")
ax.set_title("Stiffness vs strain: softening, then strain-hardening")
ax.legend(frameon=False); ax.grid(alpha=.25, which="both")
fig.tight_layout(); fig.savefig("fig_tangent_modulus.png", dpi=200); plt.close(fig)

for s in summary:
    print(s)
