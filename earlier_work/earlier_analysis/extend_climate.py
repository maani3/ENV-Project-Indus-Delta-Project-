"""Extend published CCKP CMIP6 results to three pathways and two horizons.

This processes model outputs. It does not run a climate or hydrology model.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import json
import shutil
import time
import requests
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / 'source_json'
OLD = ROOT.parent / 'climate_governance' / 'source_json'
MODELS = ['access-cm2','canesm5','gfdl-esm4','miroc6','mpi-esm1-2-hr','mri-esm2-0']
SCENARIOS = ['ssp126','ssp245','ssp585']
PERIODS = ['2040-2059','2080-2099']
SEASONS = {'Annual':list(range(1,13)), 'JAS':[7,8,9], 'Rabi':[10,11,12,1,2,3]}
DAYS = np.array([31,28,31,30,31,30,31,31,30,31,30,31])

def pull(job):
    model,scenario,period,var = job
    name = f'PAK_{model}_{scenario}_{period}_{var}_monthly_mean.json'
    path = CACHE / name
    key = f'cmip6-x0.25_climatology_{var}_climatology_monthly_{period}_mean_{scenario}_{model}_r1i1p1f1_mean'
    url = f'https://datacatalogapi.worldbank.org/ddhxext/v3/cckp/{key}/PAK'
    old = OLD / f'PAK_{model}_{scenario}_{var}_monthly_mean.json'
    reused = False
    if not path.exists() and old.exists() and (scenario=='historical' or period=='2040-2059'):
        shutil.copyfile(old,path)
        reused = True
    for attempt in range(3):
        try:
            if path.exists():
                packet = json.loads(path.read_text())
            else:
                response = requests.get(url,timeout=25)
                response.raise_for_status()
                packet = response.json()
            vals = packet.get('data',{}).get('PAK',{})
            if len(vals)!=12:
                raise ValueError(f'Expected 12 monthly values, received {len(vals)}')
            values = {int(k[-2:]):float(v) for k,v in vals.items()}
            if not path.exists():
                path.write_text(json.dumps(packet,indent=2))
            return job, values, dict(model=model,scenario=scenario,period=period,variable=var,
                url=url,archive=f'source_json/{name}',reused_prior_archive=reused,
                processed_utc=datetime.now(timezone.utc).isoformat())
        except Exception:
            if attempt==2: raise
            time.sleep(attempt+1)

def run():
    CACHE.mkdir(parents=True,exist_ok=True)
    jobs = [(m,'historical','1995-2014',v) for m in MODELS for v in ['tas','pr']]
    jobs += [(m,s,p,v) for m in MODELS for s in SCENARIOS for p in PERIODS for v in ['tas','pr']]
    values,provenance,failures={},{},[]
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures={pool.submit(pull,j):j for j in jobs}
        for i,f in enumerate(as_completed(futures)):
            try:
                job,vals,source=f.result(); values[job]=vals; provenance[job]=source
            except Exception as e:
                failures.append(dict(job=str(futures[f]),error=str(e)))
            if (i+1)%12==0: print(f'Retrieved {i+1}/{len(jobs)}; missing {len(failures)}',flush=True)
    pd.DataFrame(provenance.values()).to_csv(ROOT/'climate_sources.csv',index=False)
    pd.DataFrame(failures,columns=['job','error']).to_csv(ROOT/'unavailable_requests.csv',index=False)
    rows=[]
    for m in MODELS:
        for s in SCENARIOS:
            for p in PERIODS:
                for season,months in SEASONS.items():
                    for v in ['tas','pr']:
                        h=values.get((m,'historical','1995-2014',v)); f=values.get((m,s,p,v))
                        if h is None or f is None: continue
                        weights=DAYS[np.array(months)-1]
                        hist=sum(h[n] for n in months) if v=='pr' else np.average([h[n] for n in months],weights=weights)
                        future=sum(f[n] for n in months) if v=='pr' else np.average([f[n] for n in months],weights=weights)
                        change=(future/hist-1)*100 if v=='pr' else future-hist
                        rows.append(dict(model=m,scenario=s,period=p,season=season,variable=v,historical=hist,future=future,change=change,units='percent' if v=='pr' else 'degC'))
    df=pd.DataFrame(rows)
    df.to_csv(ROOT/'gcm_model_changes.csv',index=False)
    summary=df.groupby(['scenario','period','season','variable']).change.agg(['count','median','min','max']).reset_index()
    summary.to_csv(ROOT/'gcm_summary.csv',index=False)
    # Paired pathway contrast: high forcing minus low forcing within each model.
    wide=df.pivot(index=['model','period','season','variable'],columns='scenario',values='change').reset_index()
    wide['high_minus_low']=wide.ssp585-wide.ssp126
    wide.to_csv(ROOT/'paired_pathway_contrasts.csv',index=False)
    wide.groupby(['period','season','variable']).high_minus_low.agg(['count','median','min','max']).reset_index().to_csv(ROOT/'pathway_contrast_summary.csv',index=False)
    joint=df.pivot(index=['model','scenario','period','season'],columns='variable',values='change').reset_index()
    joint['warmer_and_drier']=(joint.tas>0)&(joint.pr<0)
    joint.to_csv(ROOT/'joint_seasonal_changes.csv',index=False)
    print(summary.to_string(index=False),flush=True)

if __name__=='__main__':run()
