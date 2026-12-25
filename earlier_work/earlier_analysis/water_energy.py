"""Illustrative upstream groundwater-substitution energy and carbon accounting.

No groundwater availability, routing, irrigation response, or dispatch is modeled.
Input heads, efficiencies, solar shares, and capacity factors are sensitivity
assumptions; electricity LCA factors are published IPCC AR5 technology medians.
"""
from pathlib import Path
from itertools import product
import pandas as pd

ROOT=Path(__file__).resolve().parent
M3_PER_MAF=1e6*43560*0.3048**3
RHO=1000.
G=9.80665
FACTORS={'Gas CCGT':490.,'Utility solar PV':48.,'Coal':820.}

def pumping_gwh(volume_maf,head_m,efficiency):
    return RHO*G*(volume_maf*M3_PER_MAF)*head_m/efficiency/3.6e12

def main():
    old=pd.read_csv(ROOT/'inputs'/'release_rule_summary.csv')
    rows=[]
    # Only existing historical deficit volumes are used to anchor scale.
    for rule in ['Observed timing','Rolling safeguard + 10 MAF buffer']:
        s=old[(old.stress=='Historical replay')&(old.cap_maf==1)&(old.rule==rule)].iloc[0]
        rows.append((rule,float(s.mean_rabi_deficit_maf)))
    volumes=[('Unit volume',1.)]+rows
    records=[]
    for (label,volume),head,eta,substitution,solar in product(volumes,[20,50,100],[.5,.65,.75],[.25,.5,1.],[0.,.5,1.]):
        pumped=volume*substitution
        energy=pumping_gwh(pumped,head,eta)
        ef=(1-solar)*FACTORS['Gas CCGT']+solar*FACTORS['Utility solar PV']
        records.append(dict(volume_basis=label,reference_volume_maf=volume,
            upstream_substitution_fraction=substitution,pumped_maf=pumped,
            total_dynamic_head_m=head,wire_to_water_efficiency=eta,solar_energy_share=solar,
            electricity_GWh=energy,technology_LCA_gCO2e_per_kWh=ef,
            lifecycle_emissions_ktCO2e=energy*ef/1000,
            solar_MW_annual_energy_equivalent_at_CF_020=energy*1000*solar/(8760*.2)))
    df=pd.DataFrame(records);df.to_csv(ROOT/'water_energy_scenarios.csv',index=False)
    # Fixed water service: source of electricity changes emissions but not abstraction.
    selected=df[(df.total_dynamic_head_m==50)&(df.wire_to_water_efficiency==.65)&(df.upstream_substitution_fraction==1)]
    selected.to_csv(ROOT/'water_energy_central_cases.csv',index=False)
    # Show sensitivity to the published LCA ranges without treating them as probabilities.
    records=[]
    for tech,(low,mid,high) in {'Gas CCGT':(410,490,650),'Utility solar PV':(18,48,180),'Coal':(740,820,910)}.items():
        energy=pumping_gwh(1,50,.65)
        records.append(dict(technology=tech,volume_maf=1,energy_GWh=energy,LCA_min_g=low,LCA_median_g=mid,LCA_max_g=high,emissions_min_kt=energy*low/1000,emissions_median_kt=energy*mid/1000,emissions_max_kt=energy*high/1000))
    pd.DataFrame(records).to_csv(ROOT/'technology_emissions.csv',index=False)
    # A transparent carbon constraint, independent of SSP climate projections.
    # B is an illustrative annual lifecycle-emissions allocation in ktCO2e.
    # E * [490*(1-s) + 48*s] / 1000 <= B, with 0 <= s <= 1.
    energy=pumping_gwh(1,50,.65)
    budget_rows=[]
    for budget in [10,25,50,100,150]:
        required=(FACTORS['Gas CCGT']-budget*1000/energy)/(FACTORS['Gas CCGT']-FACTORS['Utility solar PV'])
        feasible=required<=1
        budget_rows.append(dict(volume_maf=1,electricity_GWh=energy,
            illustrative_carbon_budget_ktCO2e=budget,feasible_with_gas_and_solar=feasible,
            minimum_solar_energy_share=max(0,required) if feasible else float('nan')))
    pd.DataFrame(budget_rows).to_csv(ROOT/'carbon_budget_frontier.csv',index=False)
    # Annual energy-equivalent capacity only; not a standalone solar system design.
    pd.DataFrame([dict(capacity_factor=cf,volume_maf=1,head_m=50,efficiency=.65,
                      annual_energy_GWh=pumping_gwh(1,50,.65),
                      annual_energy_equivalent_solar_MW=pumping_gwh(1,50,.65)*1000/(8760*cf))
                  for cf in [.18,.2,.24]]).to_csv(ROOT/'solar_capacity_equivalents.csv',index=False)
    print(selected.to_string(index=False))

if __name__=='__main__':main()
