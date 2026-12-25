"""Recalculate the flow numbers in the report's introduction. Run: python flow_checks.py"""
import calendar
import csv

from analyze import read, year_metrics

rows = read("kotri_ten_day.csv")
years = year_metrics(rows)
official = {int(r["year"]): float(r["annual_maf"]) for r in read("ffc_annual.csv")}

diff = [abs(y["annual_maf"] - official[y["year"]]) for y in years]
met = [y for y in years if official[y["year"]] >= 10]
long_low = [y for y in met if y["longest_below_span_days"] >= 60]
print(f"Official annual totals: {len(official)} years; ten-day records: {len(years)} years")
print(f"Mean absolute difference from official totals: {sum(diff) / len(diff):.3f} MAF")
print(f"Years with 10 MAF or more: {len(met)}")
print(f"... of these, years with 60 or more days in a row below 5,000 cusecs: {len(long_low)}")

month_volume = {}
for r in rows:
    y, m, p = int(r["water_year_start"]), int(r["month"]), int(r["period"])
    days = 10 if p < 3 else calendar.monthrange(y + (m < 4), m)[1] - 20
    month_volume[m] = month_volume.get(m, 0) + float(r["thousand_cusecs"]) * days
print(f"Share of water in July to September: {sum(month_volume[m] for m in (7, 8, 9)) / sum(month_volume.values()):.1%}")

# Natural flow: approximate values read from a chart in Awais et al. (2022), Fig. 2A.
nat = {int(r["month"]): float(r["cwatm_chart_mcm_day"]) for r in read("cwatm_seasonal_comparison.csv")}
vol = {m: q * calendar.monthrange(2001, m)[1] for m, q in nat.items()}
print(f"The same share for natural flow (approximate): {sum(vol[m] for m in (7, 8, 9)) / sum(vol.values()):.1%}")
