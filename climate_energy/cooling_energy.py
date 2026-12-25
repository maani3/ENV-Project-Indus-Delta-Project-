"""Published CMIP6 ensemble CDD65 and a constant-service cooling energy index."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
import time
import requests
import pandas as pd

ROOT=Path(__file__).resolve().parent
CACHE=ROOT/'source_json'

def pull(job):
    scenario,period,rank=job
    key=f'cmip6-x0.25_climatology_cdd65_climatology_annual_{period}_{rank}_{scenario}_ensemble_all_mean'
    url=f'https://datacatalogapi.worldbank.org/ddhxext/v3/cckp/{key}/PAK'
    name=f'PAK_ensemble_{scenario}_{period}_cdd65_annual_{rank}.json'
    path=CACHE/name
    for attempt in range(3):
        try:
            if path.exists():packet=json.loads(path.read_text())
            else:
                r=requests.get(url,timeout=25);r.raise_for_status();packet=r.json()
            vals=packet.get('data',{}).get('PAK',{})
            if len(vals)!=1:raise ValueError(f'Unavailable CDD65 values: {job}')
            v=float(next(iter(vals.values())))
            if not path.exists():path.write_text(json.dumps(packet,indent=2))
            return dict(scenario=scenario,period=period,statistic=rank,cdd_F_days=v,cdd_C_days=v/1.8,
                        url=url,archive=f'source_json/{name}',accessed_utc=datetime.now(timezone.utc).isoformat())
        except Exception:
            if attempt==2:raise
            time.sleep(attempt+1)

def main():
    CACHE.mkdir(exist_ok=True,parents=True)
    jobs=[('historical','1995-2014',q) for q in ['p10','median','p90']]
    jobs += [(s,p,q) for s in ['ssp126','ssp245','ssp585'] for p in ['2040-2059','2080-2099'] for q in ['p10','median','p90']]
    with ThreadPoolExecutor(max_workers=7) as pool: rows=list(pool.map(pull,jobs))
    df=pd.DataFrame(rows);df.to_csv(ROOT/'cooling_degree_days.csv',index=False)
    hist=df[(df.scenario=='historical')&(df.statistic=='median')].iloc[0].cdd_F_days
    out=[]
    for _,r in df[(df.scenario!='historical')&(df.statistic=='median')].iterrows():
        ratio=r.cdd_F_days/hist
        for cop in [1.,1.25,1.5]:
            out.append(dict(scenario=r.scenario,period=r.period,historical_median_CDD_F_days=hist,
                future_median_CDD_F_days=r.cdd_F_days,CDD_median_ratio=ratio,
                CDD_change_pct=100*(ratio-1),COP_multiplier=cop,
                constant_service_electricity_index=100*ratio/cop,
                required_COP_improvement_pct=100*(ratio-1)))
    result=pd.DataFrame(out);result.to_csv(ROOT/'cooling_energy_index.csv',index=False)
    print(result.to_string(index=False))

if __name__=='__main__':main()
