"""Volume-conserving timing stress test. No reservoir routing or provincial allocation."""
from pathlib import Path
import calendar
import csv
import numpy as np
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parent
CFS_DAY_MAF = 86400 / (43560 * 1e6)
BASE_CFS = 5000
FLOOD_FLOOR = 25
STRESSES = {
    "Historical replay": (1., 1.),
    "Drier Rabi": (1., .70),
    "Wetter Kharif, drier Rabi": (1.20, .70),
    "Both seasons drier": (.75, .75),
}
ROLLING_RULES = {"Rolling flood safeguard": 0, "Rolling safeguard + 5 MAF buffer": 5,
                 "Rolling safeguard + 10 MAF buffer": 10}
RULES = ("Observed timing", "Retiming only", *ROLLING_RULES, "Perfect-foresight bound")
CAPACITY = (0.5, 1.0, 1.5)

def load():
    grouped = {}
    with (ROOT / "kotri_ten_day.csv").open() as f:
        for r in csv.DictReader(f):
            year, month, period = [int(r[k]) for k in ("water_year_start", "month", "period")]
            year_for_month = year + (month < 4)
            days = 10 if period < 3 else calendar.monthrange(year_for_month, month)[1] - 20
            grouped.setdefault(year, {})[month,period] = (float(r["thousand_cusecs"])*1000, days)
    keys = [(m,p) for m in (*range(4,13),1,2,3) for p in (1,2,3)]
    years = sorted(grouped)
    assert years == list(range(1976,2020)) and all(set(v)==set(keys) for v in grouped.values())
    a = np.array([[grouped[y][k] for k in keys] for y in years])
    return years, a[:,:,0]*a[:,:,1]*CFS_DAY_MAF, a[:,:,1]*BASE_CFS*CFS_DAY_MAF

def rolling(values):
    return np.convolve(values, np.ones(5), mode="valid")

def transfers(rule, flood, deficit, cap):
    limit = np.minimum(np.minimum(flood, deficit), cap)
    if rule == "Observed timing":
        return np.zeros_like(limit)
    if rule == "Retiming only":
        limit[:4] = 0
        return limit
    limit[:4] = 0
    if rule in ROLLING_RULES:
        remaining = flood.copy()
        t = np.zeros_like(limit)
        for i in range(4, len(limit)):
            required = max(0, FLOOD_FLOOR + ROLLING_RULES[rule] - remaining[i-4:i].sum())
            t[i] = min(limit[i], max(0, flood[i] - required))
            remaining[i] -= t[i]
        return t
    assert rule == "Perfect-foresight bound"
    # Make each five-year proxy at least min(25, its original value).
    A = np.array([np.r_[np.zeros(i), np.ones(5), np.zeros(len(flood)-i-5)]
                  for i in range(len(flood)-4)])
    budget = np.maximum(0, A @ flood - FLOOD_FLOOR)
    sol = linprog(-np.ones(len(limit)), A_ub=A, b_ub=budget,
                  bounds=list(zip(np.zeros_like(limit),limit)), method="highs")
    assert sol.success
    return sol.x

def write(name, data):
    with (ROOT / name).open("w", newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(data[0]))
        writer.writeheader()
        writer.writerows(data)

def run():
    years, volumes, benchmark = load()
    summary, details = [], []
    for stress, (wet_scale, dry_scale) in STRESSES.items():
        q = volumes * np.r_[np.full(18,wet_scale), np.full(18,dry_scale)]
        flood = np.maximum(q[:,:18]-benchmark[:,:18],0).sum(axis=1)
        deficit = np.maximum(benchmark[:,18:]-q[:,18:],0).sum(axis=1)
        baseline_fails = rolling(flood) < FLOOD_FLOOR - 1e-9
        for cap in CAPACITY:
            for rule in RULES:
                t = transfers(rule,flood,deficit,cap)
                after_flood, after_deficit = flood-t, deficit-t
                fa = rolling(after_flood)
                failed = fa < FLOOD_FLOOR - 1e-9
                assert np.all(t >= -1e-9) and np.all(after_flood >= -1e-9) and np.all(after_deficit >= -1e-9)
                assert np.allclose((q[:,:18].sum(axis=1)-t) + (q[:,18:].sum(axis=1)+t),q.sum(axis=1))
                if rule == "Perfect-foresight bound":
                    assert np.all(fa >= np.minimum(rolling(flood),FLOOD_FLOOR)-1e-8)
                summary.append(dict(stress=stress,kharif_factor=wet_scale,rabi_factor=dry_scale,cap_maf=cap,rule=rule,
                                    years=len(years)-4,mean_rabi_deficit_maf=round(after_deficit[4:].mean(),5),
                                    mean_rabi_gain_maf=round(t[4:].mean(),5),
                                    rabi_deficit_reduction_pct=round(100*t[4:].sum()/deficit[4:].sum(),3),
                                    windows_below_25=int(failed.sum()),
                                    added_missed_windows=int((failed & ~baseline_fails).sum()),
                                    mean_window_flood_maf=round(fa.mean(),5)))
                for j,end in enumerate(years[4:]):
                    i=j+4
                    details.append(dict(stress=stress,cap_maf=cap,rule=rule,water_year_start=end,
                                        stressed_annual_maf=round(q[i].sum(),5),
                                        kharif_to_rabi_maf=round(t[i],5),
                                        rabi_deficit_maf=round(after_deficit[i],5),
                                        five_year_flood_maf=round(fa[j],5)))
    write("release_rule_summary.csv",summary)
    write("release_rule_years.csv",details)
    for r in summary:
        if r["cap_maf"]==1.:
            print(r)

if __name__=="__main__":
    run()
