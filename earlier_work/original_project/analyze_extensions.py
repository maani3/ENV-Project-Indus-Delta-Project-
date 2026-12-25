"""Rebuild the rainfall, reservoir and published CWatM comparisons."""
import calendar
from collections import defaultdict

import numpy as np
import pandas as pd

from analyze import CFS_DAY_TO_MAF, ROOT, plt, read, write

RAIN_COLS = ("lower_indus_mm", "upper_indus_mm")
LAGS = (0, 7, 14, 21, 28, 35)


def historical_monthly():
    volume, days = defaultdict(float), defaultdict(int)
    for row in read("kotri_ten_day.csv"):
        year, month, period = (int(row[k]) for k in ("water_year_start", "month", "period"))
        year += month < 4
        n_days = 10 if period < 3 else calendar.monthrange(year, month)[1] - 20
        key = (year, month)
        volume[key] += float(row["thousand_cusecs"]) * 1000 * n_days * CFS_DAY_TO_MAF
        days[key] += n_days
    for key, n in days.items():
        assert n == calendar.monthrange(*key)[1]
    return pd.DataFrame([dict(year=y, month=m, maf=v, days=days[y, m]) for (y, m), v in volume.items()])


def rho(a, b):
    return float(a.rank().corr(b.rank()))


def rainfall(flow):
    rain = pd.read_csv(ROOT / "gpcc_monthly.csv")
    months = [7, 8, 9]
    matched = flow.merge(rain, on=["year", "month"], validate="one_to_one")
    seasons = (matched[matched.month.isin(months)].groupby("year")
               .agg(kotri_maf=("maf", "sum"), lower_indus_mm=("lower_indus_mm", "sum"),
                    upper_indus_mm=("upper_indus_mm", "sum"), months=("month", "size")))
    assert len(seasons) == 44 and seasons.months.eq(3).all()
    seasons.drop(columns="months").round(5).to_csv(ROOT / "monsoon_rainfall_kotri.csv")
    samples = {"all": seasons, "exclude_2010": seasons.drop(2010),
               "1976–1998": seasons.loc[:1998], "1999–2019": seasons.loc[1999:]}
    metrics = [dict(sample=name, n=len(values), region=region, rho=rho(values[region], values.kotri_maf))
               for name, values in samples.items() for region in RAIN_COLS]
    return seasons, metrics


def reservoir_lags():
    kotri = pd.read_csv(ROOT / "wapda_kotri_daily.csv", parse_dates=["date"]).set_index("date")
    releases = pd.read_csv(ROOT / "wapda_reservoir_daily.csv", parse_dates=["date"]).set_index("date")
    data = kotri.join(releases, validate="one_to_one")
    assert data.index.equals(pd.date_range("2023-10-01", "2024-12-19")) and data.notna().all().all()
    smooth = data.rolling(7, min_periods=7).mean()
    changed = np.log1p(smooth).diff(7)
    results = []
    for col in releases:
        for lag in LAGS:
            # Use the same dates at every lag, even where shorter lags could use extra data.
            for name, signal in (("seven_day_mean", smooth), ("week_over_week_log_change", changed)):
                pairs = pd.concat([signal.cusecs.rename("kotri"), signal[col].shift(lag).rename("release")], axis=1)
                pairs = pairs.iloc[max(LAGS) + 13:]
                assert pairs.notna().all().all() and len(pairs) == 398
                results.append(dict(station=col.split("_")[0], lead_days=lag, method=name, n=len(pairs),
                                    start=pairs.index[0].date(), end=pairs.index[-1].date(),
                                    rho=rho(pairs.kotri, pairs.release)))
    return results


def cwatm(flow):
    observed = flow[flow.year.between(1977, 2018)].groupby("month").sum(numeric_only=True)
    assert len(flow[flow.year.between(1977, 2018)]) == 42 * 12
    observed_rate = observed.maf * 1233.4818375 / observed.days  # MAF to million m³
    raw = read("awais_cwatm_figure2a.csv")
    # Figure 2A coordinates on a scale=2 raster of PDF page 5. 0 and 1000 gridlines
    # are at y=523 and y=210. In September the legend masks the green curve.
    model = [round(((523 - float(r["y_pixel"])) / (523 - 210) * 1000 /
                    float(r["curve_fraction"])) / 10) * 10 for r in raw]
    result = [dict(month=i, observed_mcm_day=observed_rate[i], cwatm_chart_mcm_day=model[i-1],
                   reference_trace=("70% divided by 0.70" if i == 9 else "naturalized"))
              for i in range(1, 13)]
    print("CWatM shares", *[sum(v[6:9] * np.array([31, 31, 30])) /
                             sum(v * np.array([calendar.monthrange(2001, m)[1] for m in range(1, 13)]))
                             for v in (observed_rate.to_numpy(), np.array(model))])
    return result


def figures(seasons, rain_stats, lags, profile):
    colors = ("#286d83", "#ad5737")
    fig, axes = plt.subplots(2, 2, figsize=(10, 8), layout="constrained")
    fig.suptitle("Rainfall and reservoir releases versus Kotri discharge", fontsize=16, fontweight="bold")
    for ax, col, title, color in zip(axes[0], RAIN_COLS, ("Lower Indus box", "Upper Indus box"), colors):
        ax.scatter(seasons[col], seasons.kotri_maf, s=25, color=color, alpha=.75)
        ax.annotate("2010", (seasons.at[2010, col], seasons.at[2010, "kotri_maf"]),
                    xytext=(4, 5), textcoords="offset points")
        v = next(r["rho"] for r in rain_stats if r["region"] == col and r["sample"] == "all")
        ax.set(title=f"{title} · Spearman ρ = {v:.2f}", xlabel="July–September rain (mm)",
               ylabel="July–September Kotri volume (MAF)")
    for ax, method, title in zip(axes[1], ("seven_day_mean", "week_over_week_log_change"),
                                 ("Seven-day mean flows", "Week-to-week changes in log flow")):
        for station, color in zip(("tarbela", "mangla"), colors):
            sel = [r for r in lags if r["station"] == station and r["method"] == method]
            ax.plot([r["lead_days"] for r in sel], [r["rho"] for r in sel], color=color,
                    label=station.title(), marker="o")
        ax.axhline(0, color="#555", lw=.75)
        ax.set(title=title, xlabel="Reservoir release leads Kotri by (days)", ylabel="Spearman ρ",
               xticks=LAGS, ylim=(-.4, 1.0))
        ax.legend(frameon=False)
    for ax in axes.flat:
        ax.grid(alpha=.16)
        ax.spines[["top", "right"]].set_visible(False)
    for ext in ("png", "pdf"):
        fig.savefig(ROOT / f"kotri_driver_associations.{ext}", dpi=220)

    fig, axes = plt.subplots(2, 1, figsize=(10, 8), sharex=True, layout="constrained")
    fig.suptitle("Observed Kotri flows and the published CWatM reference", fontsize=16, fontweight="bold")
    months = list(range(1, 13))
    day_counts = np.array([calendar.monthrange(2001, m)[1] for m in months])
    for key, color, label in zip(("observed_mcm_day", "cwatm_chart_mcm_day"), colors,
                                 ("Kotri observations · 1977–2018", "Awais et al. Fig. 2A · chart estimate")):
        values = np.array([r[key] for r in profile])
        axes[0].plot(months, values, color=color, marker="o", label=label)
        shares = values * day_counts
        axes[1].plot(months, shares / shares.sum() * 100, color=color, marker="o")
    axes[0].legend(frameon=False)
    axes[0].set(title="A   Monthly mean rate", ylabel="Million m³/day")
    axes[1].set(title="B   Monthly share of the corresponding annual total", ylabel="Percent",
                xticks=months, xticklabels=list(calendar.month_abbr)[1:])
    for ax in axes:
        ax.grid(alpha=.16)
        ax.spines[["top", "right"]].set_visible(False)
    for ext in ("png", "pdf"):
        fig.savefig(ROOT / f"kotri_cwatm_comparison.{ext}", dpi=220)


if __name__ == "__main__":
    flow = historical_monthly()
    seasons, rain_stats = rainfall(flow)
    lags = reservoir_lags()
    profile = cwatm(flow)
    write("rainfall_association_metrics.csv", rain_stats)
    write("reservoir_association_metrics.csv", lags)
    write("cwatm_seasonal_comparison.csv", profile)
    figures(seasons, rain_stats, lags, profile)
    print(pd.DataFrame(rain_stats).to_string(index=False))
    print(pd.DataFrame(lags).pivot(index=["station", "lead_days"], columns="method", values="rho").round(3))
    print(pd.DataFrame(profile).round(2).to_string(index=False))
