"""Small single-node MESSAGEix model: covering the Kotri Rabi deficit.

Water (MAF/yr) comes from retiming surface flows, upstream groundwater pumping
(needs electricity) or is left unmet. Electricity comes from gas CCGT or solar PV.
It is NOT a global IAM and does not simulate hydrology or aquifers.
"""
import os, subprocess, sys, tempfile
from pathlib import Path
import pandas as pd, ixmp, message_ix, gamspy_base
import gams.transfer as gt

YEARS = [2030, 2040, 2050]
MAF_M3 = 1.23348e9
GWA_PER_MAF = 1000 * 9.80665 * MAF_M3 * 50 / 0.65 / 3.6e12 / 8760   # 50 m head, 65% eff.
USD2010_TO_2024 = 1.44                       # approx. US CPI ratio
GAS_EFF, GAS_FUEL_USD_MMBTU = 0.55, 11.0     # AR5 median efficiency; RLNG price assumption
GAS = dict(inv=1100*USD2010_TO_2024, fix=7*USD2010_TO_2024, life=30, cf=7400/8760,
           lca=490)
SOLAR = dict(inv=691.0, fix=10.0, life=25, cf=0.20, lca=48)   # inv: IRENA 2024; fix assumed
WEATHER = {  # deficit and retiming gain (MAF), from release_rule_summary.csv
    "historical":   (1.34015, 0.86557),
    "drier_rabi":   (1.40073, 0.88594),
    "both_drier":   (1.38947, 0.82415),
}
SHORTAGE_COST = 1000.0   # MUSD per MAF, arbitrary high backstop (assumption)

def build(mp, name, weather="historical", retiming=True, solar=True, gw_cap=None,
          solar_capex=None, gas_price=GAS_FUEL_USD_MMBTU):
    s = message_ix.Scenario(mp, "kotri", name, version="new", annotation=name)
    s.add_horizon(year=[2020] + YEARS, firstmodelyear=2030)
    s.add_spatial_sets({"country": "PAK"})
    techs = ["gas_ccgt", "solar_pv", "retiming", "gw_pumping", "shortage"]
    for k, v in {"commodity": ["electricity", "water"], "level": ["final"],
                 "mode": ["M1"], "technology": techs, "emission": ["CO2e"]}.items():
        s.add_set(k, v)
    s.add_cat("emission", "GHG", "CO2e")
    for u in ["GWa", "MAF", "GW", "MUSD/GW", "MUSD/GWa", "MUSD/MAF", "kt", "y", "-", "GWa/MAF"]:
        if u not in mp.units():
            mp.add_unit(u)
    s.add_par("interestrate", pd.DataFrame({"year": [2020]+YEARS, "value": 0.10, "unit": "-"}))
    deficit, gain = WEATHER[weather]

    def add(par, value, unit, years=YEARS, **idx):
        rows = []
        for y in years:
            r = dict(idx, value=value, unit=unit)
            dims = s.idx_names(par)
            for d in dims:
                if d in ("year", "year_act", "year_vtg", "year_rel"):
                    r[d] = y
                if d == "time": r[d] = "year"
                if d in ("node", "node_loc"): r[d] = "PAK"
            rows.append(r)
        s.add_par(par, pd.DataFrame(rows))

    add("demand", deficit, "MAF", commodity="water", level="final")

    def vintages():
        return [(v, a) for v in YEARS for a in YEARS if a >= v]

    def tec(par, t, value, unit, **extra):
        rows = []
        for v, a in vintages():
            r = dict(node_loc="PAK", technology=t, year_vtg=v, year_act=a, value=value, unit=unit)
            for d in s.idx_names(par):
                if d == "mode": r[d] = "M1"
                if d in ("time", "time_origin", "time_dest"): r[d] = "year"
                if d in ("node_origin", "node_dest"): r[d] = "PAK"
            r.update(extra)
            rows.append(r)
        s.add_par(par, pd.DataFrame(rows))

    for t in ["retiming", "gw_pumping", "shortage"]:
        tec("output", t, 1.0, "-", commodity="water", level="final")
    tec("input", "gw_pumping", GWA_PER_MAF, "GWa/MAF", commodity="electricity", level="final")
    tec("var_cost", "shortage", SHORTAGE_COST, "MUSD/MAF")
    add("bound_activity_up", gain if retiming else 0.0, "MAF",
        technology="retiming", mode="M1")
    if gw_cap is not None:
        add("bound_activity_up", gw_cap, "MAF", technology="gw_pumping", mode="M1")

    for t, p in [("gas_ccgt", GAS), ("solar_pv", SOLAR)]:
        inv = solar_capex if (t == "solar_pv" and solar_capex) else p["inv"]
        tec("output", t, 1.0, "-", commodity="electricity", level="final")
        tec("capacity_factor", t, p["cf"], "-")
        tec("emission_factor", t, p["lca"]*8.76, "kt", emission="CO2e")
        tec("fix_cost", t, p["fix"], "MUSD/GW")
        add("inv_cost", inv, "MUSD/GW", technology=t)
        add("technical_lifetime", p["life"], "y", technology=t)
        s.add_set("inv_tec", t) if False else None
    fuel = gas_price * 3.412 / GAS_EFF                      # USD per MWh electric
    tec("var_cost", "gas_ccgt", (fuel + 3.2*USD2010_TO_2024)*8.76, "MUSD/GWa")
    if not solar:
        add("bound_activity_up", 0.0, "GWa", technology="solar_pv", mode="M1")
    s.commit("build")
    return s

def mapping_sets(s, c):
    """Helper sets that ixmp's Java exporter normally derives from the parameters."""
    out = s.par("output")
    def put(name, dim, rows):
        if name in c:
            c.removeSymbols(name)
        recs = pd.DataFrame(sorted(set(rows))).astype(str) if rows else None
        gt.Set(c, name, domain=["*"]*dim, records=recs)
    tec = [(r.node_loc, r.technology, r.year_act) for r in out.itertuples()]
    put("map_node", 2, [("PAK", "PAK"), ("World", "PAK"), ("World", "World")])
    put("map_time", 2, [("year", "year")])
    put("map_tec", 3, tec)
    put("map_tec_time", 4, [(*x, "year") for x in tec])
    put("map_tec_mode", 4, [(*x, "M1") for x in tec])
    put("map_commodity", 5, [(r.node_dest, r.commodity, r.level, r.year_act, "year")
                             for r in out.itertuples()])
    cf = s.par("capacity_factor")
    put("is_capacity_factor", 5, [(r.node_loc, r.technology, r.year_vtg, r.year_act, r.time)
                                  for r in cf.itertuples()])
    put("inv_tec", 1, [(t,) for t in s.par("inv_cost").technology])
    for name, dim in [("map_resource", 4), ("map_stocks", 4), ("map_land", 3),
                      ("map_relation", 3), ("type_tec_land", 1), ("renewable_tec", 1)]:
        put(name, dim, [])
    # flags telling GAMS which bounds / fixed values were actually provided
    import re
    src = (Path(message_ix.__file__).parent/"model/MESSAGE/sets_maps_def.gms").read_text()
    have = set(s.par_list())
    for par, args in set(re.findall(r"^\s*is_(\w+)\(([^)]*)\)", src, re.M)):
        if par == "capacity_factor":
            continue
        rows = []
        if par in have and len(s.par(par)):
            rows = [tuple(x) for x in s.par(par)[s.idx_names(par)].astype(str).values]
        put("is_" + par, len(args.split(",")), rows)

def solve(s):
    """Write GDX with gams.transfer (no Java GDX library needed) and run MESSAGEix."""
    d = Path(tempfile.mkdtemp())
    c = gt.Container(system_directory=os.path.dirname(gamspy_base.__file__))
    for name in s.set_list():
        data, dims = s.set(name), s.idx_sets(name)
        if not dims:
            gt.Set(c, name, records=[str(x) for x in data] if len(data) else None)
        else:
            recs = data[s.idx_names(name)].astype(str) if len(data) else None
            gt.Set(c, name, domain=["*"]*len(dims), records=recs)
    for name in s.par_list():
        dims = s.idx_sets(name)
        data = s.par(name)
        if not dims:
            gt.Parameter(c, name, records=data["value"])
            continue
        recs = None
        if len(data):
            recs = data[s.idx_names(name) + ["value"]].copy()
            recs[s.idx_names(name)] = recs[s.idx_names(name)].astype(str)
        gt.Parameter(c, name, domain=["*"]*len(dims), records=recs)
    mapping_sets(s, c)
    major, minor = 2, 0   # formulation version from model/version.gms
    gt.Parameter(c, "MESSAGE_ix_version", domain=["*"],
                 records=[("major", int(major)), ("minor", int(minor))])
    c.write(str(d/"in.gdx"))
    model = Path(message_ix.__file__).parent/"model"
    r = subprocess.run([os.path.join(os.path.dirname(gamspy_base.__file__), "gams"),
                        str(model/"MESSAGE_run.gms"), f"--in={d/'in.gdx'}", f"--out={d/'out.gdx'}",
                        f"--iter={d/'iter'}", f"curdir={model}", f"o={d/'run.lst'}", "lo=2"],
                       capture_output=True, text=True)
    if r.returncode or not (d/"out.gdx").exists():
        sys.exit(r.stdout[-3000:] + str(d))
    return gt.Container(str(d/"out.gdx"),
                        system_directory=os.path.dirname(gamspy_base.__file__))

def results(o, name):
    act, cap = o["ACT"].records, o["CAP"].records
    def a(t, y):
        m = act[(act.iloc[:, 1] == t) & (act.iloc[:, 3] == str(y))]
        return float(m["level"].sum())
    def k(t, y):
        m = cap[(cap.iloc[:, 1] == t) & (cap.iloc[:, 3] == str(y))]
        return float(m["level"].sum())
    out = []
    for y in YEARS:
        gas, sol = a("gas_ccgt", y), a("solar_pv", y)
        out.append(dict(scenario=name, year=y, retimed_MAF=a("retiming", y),
            pumped_MAF=a("gw_pumping", y), unmet_MAF=a("shortage", y),
            gas_GWh=gas*8760, solar_GWh=sol*8760,
            solar_MW=k("solar_pv", y)*1000, gas_MW=k("gas_ccgt", y)*1000,
            emissions_ktCO2e=(gas*GAS["lca"] + sol*SOLAR["lca"])*8.76))
    return out

SCENARIOS = {
    "A_pump_only_gas":       dict(retiming=False, solar=False),
    "B_pump_only_leastcost": dict(retiming=False),
    "C_retime_leastcost":    dict(),
    "D_retime_gas":          dict(solar=False),
    "E_drier_rabi":          dict(weather="drier_rabi"),
    "F_both_drier":          dict(weather="both_drier"),
    "G_both_drier_gwcap":    dict(weather="both_drier", gw_cap=0.25),
}

if __name__ == "__main__":
    mp = ixmp.Platform(backend="jdbc", driver="hsqldb", url="jdbc:hsqldb:mem:kotri")
    rows, obj = [], {}
    for n, kw in SCENARIOS.items():
        o = solve(build(mp, n, **kw))
        rows += results(o, n)
        obj[n] = float(o["OBJ"].records["level"].iloc[0])
    pd.DataFrame(rows).to_csv("results.csv", index=False)
    print(pd.DataFrame(rows).query("year==2030").round(3).to_string(index=False))
    print({k: round(v, 1) for k, v in obj.items()})
    sens = []
    for capex in (691, 1133, 1800, 2500):
        for price in (6, 11, 18):
            o = solve(build(mp, f"s_{capex}_{price}", retiming=False, solar_capex=capex, gas_price=price))
            r = results(o, "s")[0]
            sens.append(dict(solar_capex=capex, gas_price=price,
                             solar_share=r["solar_GWh"]/(r["solar_GWh"]+r["gas_GWh"])))
    pd.DataFrame(sens).to_csv("sensitivity.csv", index=False)
    print(pd.DataFrame(sens).pivot(index="solar_capex", columns="gas_price", values="solar_share").round(2))
