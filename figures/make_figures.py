"""Draw the six report figures (PDF and PNG) from the CSV files in this package.

Run:  python make_figures.py
Output goes to this folder: fig_key, fig_climate, fig_ngfs, fig_cooling, fig_energy, fig_mx.
"""
import calendar
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib.patches import Patch, Rectangle

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CLIMATE, FLOW = ROOT / "climate_energy", ROOT / "flow"

# ---------- style ----------
for f in (HERE / "fonts").glob("*.ttf"):
    fm.fontManager.addfont(str(f))
FONT = "ReportSans" if any(f.name == "ReportSans" for f in fm.fontManager.ttflist) else "DejaVu Sans"
plt.rcParams.update({
    "font.family": FONT, "font.size": 7.5, "axes.labelsize": 8, "legend.fontsize": 7.5,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.title_fontsize": 7, "legend.frameon": False,
    "axes.linewidth": 0.8, "xtick.major.width": 0.8, "ytick.major.width": 0.8,
    "xtick.major.size": 3, "ytick.major.size": 3, "hatch.linewidth": 0.6,
    "mathtext.fontset": "custom", "mathtext.rm": FONT, "mathtext.default": "regular",
    "pdf.fonttype": 42, "savefig.bbox": "tight", "savefig.dpi": 400})
BF, BD = "#A6D3F2", "#1F77B4"      # blue
GF, GD = "#A8DCCB", "#1B8A6B"      # green
RF, RD = "#F8B4A6", "#D1493F"      # coral
OF, OD = "#FCD590", "#E08A12"      # gold
PF, PD = "#CFC2EC", "#7255B5"      # purple
GREYF, GREYD, EDGE, INK = "#DADDE1", "#8A8F98", "#7F7F7F", "#1A1A1A"
MED = {BF: "#0B4A7A", GF: "#0A5943", RF: "#8F1F1A"}      # median lines
FILL, DARK, MARK = [BF, GF, RF], [BD, GD, RD], ["o", "s", "D"]
S = ["ssp126", "ssp245", "ssp585"]
SL = ["SSP1-2.6", "SSP2-4.5", "SSP5-8.5"]
PER, PL = ["2040-2059", "2080-2099"], ["2040–2059", "2080–2099"]

# ---------- data ----------
gcm = pd.read_csv(CLIMATE / "gcm_model_changes.csv")
cdd = pd.read_csv(CLIMATE / "cooling_degree_days.csv")
index = pd.read_csv(CLIMATE / "cooling_energy_index.csv")
tech = pd.read_csv(CLIMATE / "technology_emissions.csv").set_index("technology")
pump = pd.read_csv(CLIMATE / "water_energy_scenarios.csv")
flow = pd.read_csv(FLOW / "kotri_ten_day.csv")
mx = pd.read_csv(ROOT / "messageix" / "results.csv")
ngfs = pd.read_csv(ROOT / "ngfs" / "ngfs_pakistan_series.csv")
mix = pd.read_csv(ROOT / "ngfs" / "ngfs_pakistan_electricity_2050.csv").set_index("scenario")


# ---------- helpers ----------
def save(fig, name):
    fig.savefig(HERE / f"{name}.pdf")
    fig.savefig(HERE / f"{name}.png")
    plt.close(fig)


def letters(axes, dx):
    for a, letter, x in zip(axes, "abc", dx):
        a.text(x, 1.02, letter, transform=a.transAxes, fontsize=9, fontweight="bold", va="bottom")


def box(a, x, lo, hi, med, colour, w):
    a.add_patch(Rectangle((x - w / 2, lo), w, hi - lo, fc=colour, ec=EDGE, lw=0.7, zorder=1))
    a.plot([x - w / 2, x + w / 2], [med, med], color=MED[colour], lw=1.8, zorder=2.5, solid_capstyle="butt")


def dots(a, x, v, j, spread, size=14):
    a.scatter(x + np.linspace(-spread, spread, len(v)), v, s=size, marker=MARK[j],
              color=DARK[j], edgecolor=INK, lw=0.45, zorder=3)


def model_values(s, p, season, var):
    q = (gcm.scenario == s) & (gcm.period == p) & (gcm.season == season) & (gcm.variable == var)
    return gcm[q].change.values


def monthly_mean_flow():
    """Day-weighted mean flow by month, April to March, in thousand cusecs."""
    days = [10 if p < 3 else calendar.monthrange(y + (m < 4), m)[1] - 20
            for y, m, p in zip(flow.water_year_start, flow.month, flow.period)]
    d = flow.assign(days=days, volume=flow.thousand_cusecs * days).groupby("month")[["volume", "days"]].sum()
    return (d.volume / d.days).reindex([4, 5, 6, 7, 8, 9, 10, 11, 12, 1, 2, 3]), d.volume


# ---------- Figure 1: key figure ----------
def fig_key():
    fig, ax = plt.subplots(1, 3, figsize=(7.0, 2.5), layout="constrained", width_ratios=[1.35, 1, 1])
    mean, vol = monthly_mean_flow()
    share = vol[[7, 8, 9]].sum() / vol.sum()
    a = ax[0]
    a.bar(range(12), mean.values, color=[BF if m in (7, 8, 9) else OF for m in mean.index],
          edgecolor=EDGE, lw=0.7, width=0.72)
    a.axhline(5, color=RD, ls="--", lw=0.9)
    a.text(11.45, 11, "5,000 cusecs", ha="right", va="bottom", color="#A8322A")
    a.text(4, mean.max() + 6, f"{share:.0%} of water\nin July–September", ha="center", va="bottom")
    a.set_xticks(range(12), list("AMJJASONDJFM"))
    a.set(xlim=(-0.6, 11.6), ylim=(0, 250), xlabel="Month (April to March)",
          ylabel="Mean flow below Kotri\n(thousand cusecs)")
    a = ax[1]
    for j, s in enumerate(S):
        v = model_values(s, "2080-2099", "Annual", "tas")
        box(a, j, v.min(), v.max(), np.median(v), FILL[j], 0.6)
        dots(a, j, v, j, 0.14, 16)
        a.text(j, v.max() + 0.3, f"+{np.median(v):.1f}", ha="center")
    a.set_xticks(range(3), SL)
    a.set(xlim=(-0.5, 2.5), ylim=(0, 9.6), ylabel="Warming by 2080–2099 (°C)")
    a = ax[2]
    g, so = tech.loc["Gas CCGT"], tech.loc["Utility solar PV"]
    lo, md, hi = [np.array([g[c], (g[c] + so[c]) / 2, so[c]])
                  for c in ("emissions_min_kt", "emissions_median_kt", "emissions_max_kt")]
    a.bar(range(3), md, color=[RF, PF, OF], edgecolor=EDGE, lw=0.7, width=0.6,
          yerr=[md - lo, hi - md], error_kw=dict(lw=0.8, capsize=3, ecolor=INK))
    for j in range(3):
        a.text(j, hi[j] + 4, f"{md[j]:.0f}", ha="center")
    a.set_xticks(range(3), ["Gas", "Half gas,\nhalf solar", "Solar"])
    a.set(ylabel="Pumping 1 MAF (kt CO$_2$e)", ylim=(0, 195))
    letters(ax, [-0.17, -0.2, -0.2])
    save(fig, "fig_key")


# ---------- Figure 2: climate ----------
def fig_climate():
    fig, ax = plt.subplots(1, 2, figsize=(7.0, 2.5), layout="constrained")
    for a, var, season in [(ax[0], "tas", "Annual"), (ax[1], "pr", "Rabi")]:
        for i, p in enumerate(PER):
            for j, s in enumerate(S):
                v, x = model_values(s, p, season, var), i + (j - 1) * 0.27
                box(a, x, v.min(), v.max(), np.median(v), FILL[j], 0.21)
                dots(a, x, v, j, 0.055)
        a.set_xticks([0, 1], PL)
        a.set_xlim(-0.45, 1.45)
        a.margins(y=0.06)
    ax[1].axhline(0, color=GREYD, lw=0.7, ls="--", zorder=0)
    ax[0].set_ylabel("Annual warming (°C)")
    ax[1].set_ylabel("Rabi rainfall change (%)")
    letters(ax, [-0.12, -0.12])
    fig.legend([plt.Line2D([], [], ls="", marker=k, mfc=c, mec=INK, mew=0.5, ms=5) for k, c in zip(MARK, DARK)],
               SL, loc="outside lower center", ncols=3, handletextpad=0.3)
    save(fig, "fig_climate")


# ---------- Figure 3: NGFS scenarios ----------
def fig_ngfs():
    names = list(mix.index)
    colours = [RD, OD, PD, "#A0785A", GD, BD]
    lines, marks = ["-", "--", "-.", ":", (0, (5, 1)), "-"], ["o", "s", "^", "D", "v", "P"]
    fig, ax = plt.subplots(1, 3, figsize=(7.0, 2.7), layout="constrained")
    for k, n in enumerate(names):
        d = ngfs[ngfs.scenario == n]
        kw = dict(color=colours[k], ls=lines[k], marker=marks[k], ms=3.8, mec=INK, mew=0.35, lw=1.3)
        ax[0].plot(d.year, d.co2_Mt, label=n, **kw)
        ax[2].plot(d.year, d.solar_TWh, **kw)
    ax[0].set_ylabel("CO$_2$ emissions (Mt per year)")
    ax[2].set_ylabel("Solar electricity (TWh per year)")
    for a in (ax[0], ax[2]):
        a.set_xticks([2010, 2030, 2050])
        a.margins(0.05)
    a, left = ax[1], np.zeros(6)
    for col, c, h, lab in [("solar_TWh", OF, None, "Solar"), ("hydro_TWh", BF, "///", "Hydro"),
                           ("gas_TWh", RF, "...", "Gas"), ("other_TWh", GREYF, None, "Other")]:
        a.barh(range(6), mix[col], left=left, color=c, hatch=h, edgecolor=EDGE, linewidth=0.5, height=0.66, label=lab)
        left += mix[col].values
    a.set_yticks(range(6), ["NDCs", "Current Pol.", "Below 2 °C", "Delayed", "Divergent NZ", "Net Zero"])
    a.invert_yaxis()
    a.set(xlabel="Electricity in 2050 (TWh)", xlim=(0, 1050))
    a.legend(loc="lower center", bbox_to_anchor=(0.4, 1.0), ncols=4, handlelength=1, columnspacing=0.6, handletextpad=0.3)
    fig.legend(*ax[0].get_legend_handles_labels(), loc="outside lower center", ncols=6,
               handlelength=2, columnspacing=1, handletextpad=0.3)
    letters(ax, [-0.22] * 3)
    save(fig, "fig_ngfs")


# ---------- Figure 4: cooling ----------
def fig_cooling():
    fig, ax = plt.subplots(1, 2, figsize=(7.0, 2.5), layout="constrained", width_ratios=[1.15, 1])
    a = ax[0]
    hist = cdd[(cdd.scenario == "historical") & (cdd.statistic == "median")].cdd_F_days.iloc[0]
    for i, p in enumerate(PER):
        for j, s in enumerate(S):
            v = cdd[(cdd.scenario == s) & (cdd.period == p)].set_index("statistic").cdd_F_days
            x = i + (j - 1) * 0.24
            box(a, x, v["p10"], v["p90"], v["median"], FILL[j], 0.18)
            a.plot(x, v["median"], MARK[j], mfc=DARK[j], mec=INK, mew=0.5, ms=5, zorder=3)
    a.axhline(hist, color=GREYD, ls="--", lw=0.7, zorder=0)
    a.text(1.45, hist - 60, "1995–2014 median", ha="right", va="top")
    a.set_xticks([0, 1], PL)
    a.set(ylim=(3500, 7900), xlim=(-0.45, 1.5), ylabel="Cooling degree days (°F-days per year)")
    a.legend([Patch(fc=f, ec=EDGE, lw=0.7) for f in FILL], SL, loc="upper left")
    a = ax[1]
    tab = index[index.period == "2080-2099"].pivot(
        index="scenario", columns="COP_multiplier", values="constant_service_electricity_index").loc[S]
    cmap = LinearSegmentedColormap.from_list("br", ["#5AA9DE", BF, "#FBFBFB", RF, "#EC7F6E"])
    im = a.imshow(tab.values, cmap=cmap, norm=TwoSlopeNorm(100, vmin=55, vmax=165), aspect="auto")
    for i in range(3):
        for j in range(3):
            a.text(j, i, f"{tab.values[i, j]:.0f}", ha="center", va="center", color=INK)
    a.set_xticks(range(3), ["no gain", "+25%", "+50%"])
    a.set_yticks(range(3), SL)
    a.set_xlabel("Appliance efficiency")
    a.set_xticks([0.5, 1.5], minor=True)
    a.set_yticks([0.5, 1.5], minor=True)
    a.grid(which="minor", color="white", lw=1.5)
    a.tick_params(which="minor", length=0)
    cb = fig.colorbar(im, ax=a, pad=0.02)
    cb.set_label("Index, 2080–2099 (today = 100)")
    cb.outline.set_linewidth(0.6)
    cb.set_ticks([60, 80, 100, 120, 140, 160])
    letters(ax, [-0.13, -0.18])
    save(fig, "fig_cooling")


# ---------- Figure 5: pumping energy ----------
def fig_energy():
    fig, ax = plt.subplots(1, 3, figsize=(7.0, 2.4), layout="constrained")
    a = ax[0]
    for eta, c, mk, ls in [(0.5, RD, "o", "-"), (0.65, PD, "s", "--"), (0.75, BD, "D", ":")]:
        d = pump[(pump.volume_basis == "Unit volume") & (pump.wire_to_water_efficiency == eta)
                 & (pump.upstream_substitution_fraction == 1) & (pump.solar_energy_share == 0)
                 ].sort_values("total_dynamic_head_m")
        a.plot(d.total_dynamic_head_m, d.electricity_GWh, marker=mk, ls=ls, color=c, mec=INK, mew=0.5, ms=5,
               lw=1.4, label=f"{eta:.0%}")
    a.legend(title="Pump efficiency", loc="upper left")
    a.set(xlabel="Pumping head (m)", ylabel="Electricity per MAF (GWh)")
    a.set_xticks([20, 50, 100])
    a.margins(0.06)
    a = ax[1]
    t = tech.loc[["Coal", "Gas CCGT", "Utility solar PV"]]
    md, lo, hi = (t[c].values for c in ("emissions_median_kt", "emissions_min_kt", "emissions_max_kt"))
    a.bar(range(3), md, color=[GREYF, RF, OF], edgecolor=EDGE, lw=0.7, width=0.6, yerr=[md - lo, hi - md],
          error_kw=dict(lw=0.8, capsize=3, ecolor=INK))
    for j in range(3):
        a.text(j, hi[j] + 5, f"{md[j]:.0f}", ha="center")
    a.set_xticks(range(3), ["Coal", "Gas", "Solar"])
    a.set(ylabel="Emissions per MAF (kt CO$_2$e)", ylim=(0, 265))
    a = ax[2]
    energy, gas, solar, limit = tech.energy_GWh.iloc[0], 490, 48, 50       # GWh, g/kWh, g/kWh, kt
    x = np.linspace(0, 1, 101)
    s50 = (gas - limit * 1000 / energy) / (gas - solar)
    a.fill_between(x * 100, 0, limit, color=BF, alpha=0.55, lw=0)
    a.plot(x * 100, energy * (gas * (1 - x) + solar * x) / 1000, color=BD, lw=1.8)
    a.axhline(limit, color=OD, ls="--", lw=1)
    a.plot(s50 * 100, limit, "o", mfc=OD, mec=INK, mew=0.5, ms=6)
    a.annotate(f"{s50:.0%} solar meets\na 50 kt limit", xy=(s50 * 100, limit), xytext=(45, 105),
               arrowprops=dict(arrowstyle="-", lw=0.6))
    a.set(xlabel="Solar share of pumping power (%)", ylabel="Emissions per MAF (kt CO$_2$e)",
          ylim=(0, 140), xlim=(-3, 103))
    letters(ax, [-0.22] * 3)
    save(fig, "fig_energy")


# ---------- Figure 6: MESSAGEix ----------
def fig_mx():
    order = ["A_pump_only_gas", "B_pump_only_leastcost", "C_retime_leastcost", "F_both_drier", "G_both_drier_gwcap"]
    names = ["No retiming\n(gas)", "No retiming\n(solar)", "Retiming", "Drier", "Drier +\npump limit"]
    r = mx[mx.year == 2030].set_index("scenario").loc[order]
    fig, ax = plt.subplots(2, 1, figsize=(3.4, 3.6), layout="constrained")
    a, left = ax[0], np.zeros(5)
    for col, lab, c, h in [("retimed_MAF", "Retimed", BF, None), ("pumped_MAF", "Pumped", OF, "///"),
                           ("unmet_MAF", "Not met", RF, "...")]:
        a.barh(range(5), r[col], left=left, color=c, hatch=h, edgecolor=EDGE, linewidth=0.5, height=0.64, label=lab)
        left += r[col].values
    a.set(xlabel="Rabi deficit covered (MAF)", xlim=(0, 1.45))
    a.legend(loc="lower center", bbox_to_anchor=(0.4, 1.0), ncols=3, handlelength=1.2)
    a, e = ax[1], r.emissions_ktCO2e.values
    a.barh(range(5), e, color=[RF, OF, OF, OF, OF], edgecolor=EDGE, linewidth=0.6, height=0.64)
    for j in range(5):
        a.text(e[j] + 3, j, f"{e[j]:.1f}", va="center")
    a.set(xlabel="Pumping emissions (kt CO$_2$e)", xlim=(0, 200))
    for a in ax:
        a.set_yticks(range(5), names)
        a.invert_yaxis()
    letters(ax, [-0.3, -0.3])
    save(fig, "fig_mx")


if __name__ == "__main__":
    for draw in (fig_key, fig_climate, fig_ngfs, fig_cooling, fig_energy, fig_mx):
        draw()
        print("saved", draw.__name__)
