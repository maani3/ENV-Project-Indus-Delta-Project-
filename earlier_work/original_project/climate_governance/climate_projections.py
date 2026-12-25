"""Fetch/cache World Bank CCKP CMIP6 climatologies; produce paired model changes."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import csv
import json
import math
import statistics
import time
import requests

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "source_json"
BASE = "https://datacatalogapi.worldbank.org/ddhxext/v3/cckp"
MODELS = ("access-cm2", "canesm5", "gfdl-esm4", "miroc6", "mpi-esm1-2-hr", "mri-esm2-0")
SCENARIOS = {"historical": "1995-2014", "ssp245": "2040-2059", "ssp585": "2040-2059"}
SEASONS = {"JAS": (7, 8, 9), "Rabi": (10, 11, 12, 1, 2, 3)}
DAYS = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)

def pull(job):
    region, model, scenario, variable, aggregation, rank = job
    period = SCENARIOS[scenario]
    member = "all" if model == "ensemble" else "r1i1p1f1"
    key = f"cmip6-x0.25_climatology_{variable}_climatology_{aggregation}_{period}_{rank}_{scenario}_{model}_{member}_mean"
    url = f"{BASE}/{key}/{region}"
    path = CACHE / ("_".join(job) + ".json")
    if path.exists():
        packet = json.loads(path.read_text())
    else:
        for attempt in range(3):
            try:
                response = requests.get(url, timeout=18)
                response.raise_for_status()
                packet = response.json()
                assert packet["metadata"]["status"] == "success"
                if region not in packet["data"]:
                    raise ValueError(f"CCKP supplied no values: {url}")
                path.write_text(json.dumps(packet, indent=2) + "\n")
                break
            except requests.RequestException:
                if attempt == 2:
                    raise
                time.sleep(attempt + 1)
    values = {int(date[-2:]): float(v) for date, v in packet["data"][region].items()}
    expected = 12 if aggregation == "monthly" else 1
    assert len(values) == expected and all(math.isfinite(x) for x in values.values()), url
    return job, values, url

def write(name, records):
    with (ROOT / name).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(records[0]))
        w.writeheader()
        w.writerows(records)

def aggregate(values, months, variable):
    if variable == "pr":
        return sum(values[m] for m in months)
    return sum(values[m] * DAYS[m-1] for m in months) / sum(DAYS[m-1] for m in months)

def main():
    CACHE.mkdir(exist_ok=True)
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--regions", nargs="+", default=["PAK"])
    regions = parser.parse_args().regions
    jobs = [
        (r, m, s, v, "monthly", "mean")
        for r in regions for m in MODELS for s in SCENARIOS for v in ("pr", "tas")
    ]
    jobs += [
        (r, "ensemble", s, v, "annual", q)
        for r in regions for s in SCENARIOS for v in ("rx1day",)
        for q in (("median",) if s == "historical" else ("median", "p10", "p90"))
    ]
    with ThreadPoolExecutor(max_workers=10) as pool:
        raw = list(pool.map(pull, jobs))
    indexed = {job: vals for job, vals, url in raw}
    write("climate_sources.csv", [
        dict(geocode=r, model=m, scenario=s, variable=v, aggregation=a, statistic=q, url=url,
             archive="source_json/" + "_".join((r,m,s,v,a,q)) + ".json")
        for (r,m,s,v,a,q), vals, url in raw
    ])
    model_rows, summary = [], []
    for r in regions:
        for s in ("ssp245", "ssp585"):
            for season, months in SEASONS.items():
                for var in ("pr", "tas"):
                    rows = []
                    for m in MODELS:
                        hist = aggregate(indexed[r,m,"historical",var,"monthly","mean"], months, var)
                        future = aggregate(indexed[r,m,s,var,"monthly","mean"], months, var)
                        change = 100*(future/hist-1) if var=="pr" else future-hist
                        rows.append(dict(region=r, scenario=s, season=season, variable=var, model=m,
                                         historical=round(hist,4), future=round(future,4),
                                         change=round(change,4), units="percent" if var=="pr" else "deg C"))
                    model_rows.extend(rows)
                    values = [x["change"] for x in rows]
                    summary.append(dict(region=r, scenario=s, season=season, variable=var, models=len(values),
                                        median=round(statistics.median(values),3), minimum=round(min(values),3),
                                        maximum=round(max(values),3), positive=sum(x>0 for x in values),
                                        units=rows[0]["units"]))
    write("paired_gcm_changes.csv", model_rows)
    write("gcm_change_summary.csv", summary)
    print(*summary, sep="\n")
    write("extreme_rainfall.csv", [
        dict(region=r, scenario=s, period=SCENARIOS[s], statistic=q, rx1day_mm=next(iter(vals.values())))
        for (r,m,s,v,a,q), vals, url in raw if v=="rx1day"
    ])

if __name__ == "__main__":
    main()
