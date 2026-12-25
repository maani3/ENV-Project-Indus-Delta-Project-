"""Rebuild Kotri tables and figures. Requires Python 3 and matplotlib."""
import calendar
import csv
from datetime import date, timedelta
from itertools import groupby
from pathlib import Path
from statistics import mean, median

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
CFS_DAY_TO_MAF = 86400 / 43560 / 1_000_000
BASE = 5000

def read(name):
    with (ROOT / name).open(newline="") as handle:
        return list(csv.DictReader(handle))

def write(name, rows):
    with (ROOT / name).open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def year_metrics(rows):
    intervals = []
    for row in rows:
        year, month, period = (int(row[k]) for k in ("water_year_start", "month", "period"))
        days = 10 if period < 3 else calendar.monthrange(year + (month < 4), month)[1] - 20
        intervals.append((year, month, period, float(row["thousand_cusecs"]) * 1000, days))
    intervals.sort(key=lambda x: (x[0], (x[1] - 4) % 12, x[2]))
    result = []
    for year, group in groupby(intervals, key=lambda x: x[0]):
        g = list(group)
        assert {(m, p) for _, m, p, _, _ in g} == {
            (m, p) for m in range(1, 13) for p in range(1, 4)
        } and len(g) == 36
        assert all(q >= 0 for _, _, _, q, _ in g)
        volume = lambda items: sum(x[3] * x[4] for x in items) * CFS_DAY_TO_MAF
        seasons = {"kharif": [x for x in g if 4 <= x[1] <= 9],
                   "rabi": [x for x in g if x[1] < 4 or x[1] >= 10]}
        runs = [sum(x[4] for x in run) for below, run in groupby(g, key=lambda x: x[3] < BASE) if below]
        flood = {}
        for key, months, threshold in (("kharif_excess", range(4, 10), 5000),
                                        ("julsep_excess", range(7, 10), 5000),
                                        ("kharif_high_only", range(4, 10), 20_000)):
            flood[key + "_maf"] = sum(
                (q - BASE) * d for _, m, _, q, d in g if m in months and q > threshold
            ) * CFS_DAY_TO_MAF
        result.append(dict(year=year, annual_maf=volume(g), kharif_maf=volume(seasons["kharif"]),
                           rabi_maf=volume(seasons["rabi"]),
                           kharif_below=sum(x[3] < BASE for x in seasons["kharif"]),
                           rabi_below=sum(x[3] < BASE for x in seasons["rabi"]),
                           zero_rounded_intervals=sum(x[3] == 0 for x in g),
                           longest_below_span_days=max(runs, default=0),
                           total_deficit_maf=sum(max(0, BASE - q) * d for _, _, _, q, d in g) * CFS_DAY_TO_MAF,
                           below_4000=sum(x[3] < 4000 for x in g),
                           below_3000=sum(x[3] < 3000 for x in g), **flood))
    return result

def daily_metrics():
    observations = [(date.fromisoformat(r["date"]), float(r["cusecs"]))
                    for r in read("wapda_kotri_daily.csv")]
    assert len(observations) == (date(2024, 12, 19) - date(2023, 10, 1)).days + 1
    assert all(day == date(2023, 10, 1) + timedelta(days=i) and q >= 0
               for i, (day, q) in enumerate(observations))
    result = []
    for label, group in groupby(observations, key=lambda x:
                               ("Rabi" if x[0].month < 4 or x[0].month >= 10 else "Kharif",
                                x[0].year - (x[0].month < 4))):
        g = list(group)
        runs = [list(run) for below, run in groupby(g, key=lambda x: x[1] < BASE) if below]
        longest = max(runs, key=len, default=[])
        missed = 0
        for _, period in groupby(g, key=lambda x: (x[0].year, x[0].month, min(3, (x[0].day-1)//10+1))):
            block = list(period)
            if mean(q for _, q in block) >= BASE:
                missed += sum(q < BASE for _, q in block)
        result.append(dict(season=label[0], water_year_start=label[1], start=g[0][0], end=g[-1][0],
                           days_observed=len(g), days_below_5000=sum(q < BASE for _, q in g),
                           zero_days=sum(q == 0 for _, q in g), volume_maf=sum(q for _, q in g)*CFS_DAY_TO_MAF,
                           deficit_maf=sum(max(0, BASE-q) for _, q in g)*CFS_DAY_TO_MAF,
                           longest_observed_below_run_days=len(longest),
                           longest_run_start=longest[0][0] if longest else "",
                           longest_run_end=longest[-1][0] if longest else "",
                           low_days_in_periods_averaging_at_least_5000=missed))
    write("wapda_daily_metrics.csv", result)
    for row in result:
        print("WAPDA daily:", row)


def main():
    daily_metrics()
    annual = year_metrics(read("kotri_ten_day.csv"))
    official = {int(row["year"]): float(row["annual_maf"]) for row in read("ffc_annual.csv")}
    assert sorted(official) == list(range(1976, 2025))
    keys = [k for k in annual[0] if k.endswith(("excess_maf", "high_only_maf"))]
    rolling = []
    for end in range(4, len(annual)):
        window = annual[end-4:end+1]
        assert window[-1]["year"] - window[0]["year"] == 4
        rolling.append(dict(start_year=window[0]["year"], end_year=window[-1]["year"],
                            **{k: sum(r[k] for r in window) for k in keys}))
    for r in annual:
        r["ffc_annual_maf"] = official[r["year"]]
        r["difference_maf"] = r["annual_maf"] - r["ffc_annual_maf"]
    write("annual_metrics.csv", annual)
    write("five_year_flood_metrics.csv", rolling)
    annual_met = [r for r in annual if r["ffc_annual_maf"] >= 10]
    print("Annual below:", sum(v < 10 for v in official.values()), len(official),
          "mean", mean(official.values()), "median", median(official.values()))
    print("Recent annual:", {y: official[y] for y in range(2020, 2025)})
    print("Cross-check:", mean(abs(r["difference_maf"]) for r in annual),
          max(annual, key=lambda r: abs(r["difference_maf"])),
          "classification mismatches", [r["year"] for r in annual if (r["annual_maf"] < 10) != (r["ffc_annual_maf"] < 10)])
    print("Seasons below:", *[sum(r[k] for r in annual) for k in ("kharif_below", "rabi_below")],
          "/", len(annual)*18)
    print("Other floors:", *[sum(r[k] for r in annual) for k in ("below_4000", "below_3000")])
    print("Years with some below:", sum(r["kharif_below"] + r["rabi_below"] > 0 for r in annual))
    print("Years met and span at least 30/60/90 days:", len(annual_met),
          [sum(r["longest_below_span_days"] >= i for r in annual_met) for i in (30,60,90)])
    print("Median longest span and interval deficit:", median(r["longest_below_span_days"] for r in annual),
          median(r["total_deficit_maf"] for r in annual))
    for k in keys:
        print(k, [(r["start_year"], round(r[k], 2)) for r in rolling if r[k] < 25])
    for y in (1999, 2000, 2001, 2002, 2004, 2010, 2013, 2018):
        print(next(r for r in annual if r["year"] == y))
    print("Annual before/after 1999:", [(len(v), round(mean(v),2), sum(x<10 for x in v))
          for v in ([v for y,v in official.items() if y < 1999], [v for y,v in official.items() if y >= 1999])])

    fig, ax = plt.subplots(3, 1, figsize=(10, 8), sharex=True, layout="constrained")
    fig.suptitle("Environmental flows below Kotri Barrage", fontsize=17, fontweight="bold")
    years = sorted(official)
    ax[0].bar(years, [official[y] for y in years],
              color=["#bb5a37" if official[y] < 10 else "#286d83" for y in years])
    ax[0].axhline(10, color="#753620", linestyle="--", label="Sindh proposal (10 MAF)")
    ax[0].set(title="A   Annual discharge (IRSA, via FFC)", ylabel="MAF")
    ax[0].legend(frameon=False, loc="upper right")
    years = [r["year"] for r in annual]
    ax[1].plot(years, [r["rabi_below"] for r in annual], label="Rabi · Oct–Mar", color="#9c462d", marker=".", lw=1.4)
    ax[1].plot(years, [r["kharif_below"] for r in annual], label="Kharif · Apr–Sep", color="#286d83", marker=".", lw=1.4)
    ax[1].set(title="B   Ten-day means below 5,000 cusecs", ylabel="Intervals per season", ylim=(0, 19), yticks=[0,6,12,18])
    ax[1].legend(frameon=False, loc="lower left", ncol=2)
    ax[2].plot([r["end_year"] for r in rolling], [r["kharif_excess_maf"] for r in rolling],
               label="April–September excess above 5,000 cusecs", color="#286d83")
    ax[2].plot([r["end_year"] for r in rolling], [r["julsep_excess_maf"] for r in rolling],
               label="July–September sensitivity", color="#81703f", ls=":")
    ax[2].axhline(25, color="#753620", linestyle="--", label="IPOE flood benchmark")
    ax[2].set(title="C   Rolling five-year flood-volume proxy (by final water year)", ylabel="MAF",
              xlabel="Water year start (April to March)")
    ax[2].legend(frameon=False, loc="upper right")
    for axis in ax:
        axis.grid(axis="y", alpha=.2)
        axis.spines[["top","right"]].set_visible(False)
        axis.title.set_position((0,1.0))
        axis.title.set_ha("left")
    for fmt in ("png", "pdf"):
        fig.savefig(ROOT / f"kotri_benchmarks.{fmt}", dpi=220)

if __name__ == "__main__":
    main()
