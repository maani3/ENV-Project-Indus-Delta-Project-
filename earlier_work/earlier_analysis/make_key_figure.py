from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root=Path(__file__).resolve().parent
colors=['#147d78','#c68b24','#b94736']
scenarios=['ssp126','ssp245','ssp585']
labels=['SSP1-2.6','SSP2-4.5','SSP5-8.5']
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'font.family':'DejaVu Sans'})
fig,axes=plt.subplots(1,3,figsize=(11.8,3.15))
df=pd.read_csv(root/'gcm_model_changes.csv')
for i,s in enumerate(scenarios):
    a=df[(df.scenario==s)&(df.period=='2080-2099')&(df.season=='Annual')&(df.variable=='tas')].change.values
    axes[0].bar(i,np.median(a),color=colors[i],width=.6)
    axes[0].scatter(i+np.linspace(-.15,.15,len(a)),a,s=13,color='#273643',zorder=5)
    axes[0].text(i,np.median(a)+.14,f'{np.median(a):.2f}°C',ha='center',fontsize=8,fontweight='bold')
axes[0].set_xticks(range(3),labels,fontsize=8)
axes[0].set_ylabel('Annual warming (°C)')
axes[0].set_title('A  Lower forcing limits warming',fontsize=10,fontweight='bold',loc='left')
axes[0].set_ylim(0,9)
idx=pd.read_csv(root/'cooling_energy_index.csv')
for i,s in enumerate(scenarios):
    a=idx[(idx.scenario==s)&(idx.period=='2080-2099')].set_index('COP_multiplier')
    axes[1].bar(i-.16,a.loc[1,'constant_service_electricity_index'],width=.3,color=colors[i],alpha=.35)
    axes[1].bar(i+.16,a.loc[1.25,'constant_service_electricity_index'],width=.3,color=colors[i])
    axes[1].text(i+.16,a.loc[1.25,'constant_service_electricity_index']+2,f"{a.loc[1.25,'constant_service_electricity_index']:.0f}",ha='center',fontsize=8)
axes[1].axhline(100,color='#273643',lw=1,ls='--')
axes[1].set_xticks(range(3),labels,fontsize=8)
axes[1].set_ylabel('Cooling electricity index')
axes[1].set_ylim(0,180)
axes[1].set_title('B  Efficiency moderates cooling needs',fontsize=10,fontweight='bold',loc='left')
axes[1].text(.02,.95,'Pale: unchanged COP\nSolid: 25% higher COP',transform=axes[1].transAxes,va='top',fontsize=7.5)
energy=pd.read_csv(root/'water_energy_central_cases.csv')
a=energy[energy.volume_basis=='Unit volume'].sort_values('solar_energy_share')
axes[2].bar(range(3),a.lifecycle_emissions_ktCO2e,color=['#c68b24','#72998b','#147d78'],width=.6)
for i,v in enumerate(a.lifecycle_emissions_ktCO2e):axes[2].text(i,v+3,f'{v:.1f}',ha='center',fontsize=8)
axes[2].set_xticks(range(3),['Gas','50% solar','Solar PV'],fontsize=8)
axes[2].set_ylim(0,160)
axes[2].set_ylabel('Life-cycle emissions (kt CO₂e)')
axes[2].set_title('C  Pumping creates energy trade-offs',fontsize=10,fontweight='bold',loc='left')
axes[2].text(.98,.95,'1 MAF · 50 m head\n65% efficiency · 258.5 GWh',transform=axes[2].transAxes,ha='right',va='top',fontsize=7.5)
for ax in axes:ax.grid(axis='y',alpha=.12);ax.set_axisbelow(True)
fig.tight_layout(w_pad=2.1)
fig.savefig(root/'figures'/'00_key_figure.pdf',bbox_inches='tight')
fig.savefig(root/'figures'/'00_key_figure.png',bbox_inches='tight',dpi=240)
