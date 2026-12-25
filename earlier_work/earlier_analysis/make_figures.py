"""Publication figures for the climate and energy additions."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'figures'
OUT.mkdir(exist_ok=True)
COLORS={'ssp126':'#147d78','ssp245':'#c68b24','ssp585':'#b94736'}
LABELS={'ssp126':'SSP1-2.6','ssp245':'SSP2-4.5','ssp585':'SSP5-8.5'}
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,
                     'axes.titleweight':'bold','axes.labelcolor':'#253747',
                     'text.color':'#253747','axes.edgecolor':'#82909a','savefig.facecolor':'white'})

def save(fig,name):
    fig.savefig(OUT/(name+'.png'),dpi=220,bbox_inches='tight')
    fig.savefig(OUT/(name+'.pdf'),bbox_inches='tight')
    plt.close(fig)

def climate():
    df=pd.read_csv(ROOT/'gcm_model_changes.csv')
    fig,axes=plt.subplots(1,2,figsize=(11.8,4.7))
    for ax,var,season,title in zip(axes,['tas','pr'],['Annual','Rabi'],
            ['A  Annual warming separates across pathways','B  Rabi rainfall changes differ across models']):
        for j,scenario in enumerate(COLORS):
            for i,period in enumerate(['2040-2059','2080-2099']):
                vals=df[(df.scenario==scenario)&(df.period==period)&(df.season==season)&(df.variable==var)].change.values
                x=i+(j-1)*.21
                ax.plot([x,x],[min(vals),max(vals)],color=COLORS[scenario],lw=1.5,alpha=.6)
                ax.scatter(x+np.linspace(-.028,.028,len(vals)),vals,color=COLORS[scenario],s=24,alpha=.5,zorder=3)
                ax.scatter(x,np.median(vals),marker='D',color=COLORS[scenario],s=65,zorder=4,label=LABELS[scenario] if i==0 else None)
        ax.set_xticks([0,1],['2040–2059','2080–2099'])
        ax.set_xlim(-.42,1.42)
        ax.set_title(title,loc='left',fontsize=11)
        ax.grid(axis='y',alpha=.15)
        ax.axhline(0,color='#83929b',lw=.8)
    axes[0].set_ylabel('Temperature change (°C)')
    axes[1].set_ylabel('Precipitation change (%)')
    axes[0].legend(frameon=False,loc='upper left',fontsize=9)
    fig.suptitle('Pakistan climate pathways: mitigation reduces warming, seasonal supply remains uncertain',fontsize=13,fontweight='bold',y=1.04)
    fig.text(.5,-.04,'Baseline 1995–2014 • six matched model runs • dots = models, diamonds = medians, lines = sample ranges\nNational aggregates; these are not projections of flow below Kotri.',ha='center',fontsize=9)
    fig.tight_layout()
    save(fig,'01_climate_pathways')

def cooling():
    df=pd.read_csv(ROOT/'cooling_degree_days.csv')
    index=pd.read_csv(ROOT/'cooling_energy_index.csv')
    fig,axes=plt.subplots(1,2,figsize=(11.8,4.8),gridspec_kw={'width_ratios':[1.15,1]})
    hist=df[(df.scenario=='historical')&(df.statistic=='median')].cdd_F_days.iloc[0]
    ax=axes[0]
    for j,s in enumerate(COLORS):
        for i,p in enumerate(['2040-2059','2080-2099']):
            v=df[(df.scenario==s)&(df.period==p)].set_index('statistic').cdd_F_days
            x=i+(j-1)*.21
            ax.errorbar(x,v['median'],yerr=[[v['median']-v['p10']],[v['p90']-v['median']]],fmt='o',color=COLORS[s],capsize=4,ms=7,label=LABELS[s] if i==0 else None)
    ax.axhline(hist,color='#253747',ls='--',lw=1,label='Historical median')
    ax.set_xticks([0,1],['2040–2059','2080–2099'])
    ax.set_xlim(-.4,1.4)
    ax.set_ylabel('Annual cooling degree days (°F-days; base 65°F)')
    ax.set_title('A  Climate-driven cooling exposure rises',loc='left',fontsize=11)
    ax.legend(frameon=False,fontsize=8,loc='upper left')
    ax.grid(axis='y',alpha=.15)
    ax=axes[1]
    matrix=np.array([[index[(index.scenario==s)&(index.period=='2080-2099')&(index.COP_multiplier==c)].constant_service_electricity_index.iloc[0] for c in [1,1.25,1.5]] for s in COLORS])
    im=ax.imshow(matrix,cmap='RdYlGn_r',vmin=70,vmax=160,aspect='auto')
    for i in range(3):
        for j in range(3):ax.text(j,i,f'{matrix[i,j]:.1f}',ha='center',va='center',fontsize=15,color='#172b38',fontweight='bold')
    ax.set_xticks([0,1,2],['Unchanged','+25% COP','+50% COP'])
    ax.set_yticks([0,1,2],[LABELS[s] for s in COLORS])
    ax.set_xlabel('Illustrative cooling efficiency improvement')
    ax.set_title('B  Late-century cooling electricity index',loc='left',fontsize=11)
    ax.tick_params(length=0)
    cb=fig.colorbar(im,ax=ax,shrink=.8,pad=.03);cb.set_label('Historical service = 100')
    fig.text(.5,-.04,'Panel A uses the portal’s full ensemble: median and p10–p90 of future levels. Panel B holds cooling service fixed.\nCOP = coefficient of performance. Neither panel estimates Pakistan’s total electricity demand.',ha='center',fontsize=9)
    fig.tight_layout(w_pad=3)
    save(fig,'02_cooling_energy')

def water_energy():
    df=pd.read_csv(ROOT/'water_energy_scenarios.csv')
    tech=pd.read_csv(ROOT/'technology_emissions.csv')
    fig,axes=plt.subplots(1,3,figsize=(13.5,4.6))
    ax=axes[0]
    for eta,c in zip([.5,.65,.75],['#b94736','#c68b24','#147d78']):
        d=df[(df.volume_basis=='Unit volume')&(df.wire_to_water_efficiency==eta)&(df.upstream_substitution_fraction==1)&(df.solar_energy_share==0)].sort_values('total_dynamic_head_m')
        ax.plot(d.total_dynamic_head_m,d.electricity_GWh,'o-',color=c,label=f'{eta:.0%} efficiency')
    ax.set_xlabel('Total dynamic pumping head (m)')
    ax.set_ylabel('Electricity per 1 MAF pumped (GWh)')
    ax.set_title('A  Deeper pumping uses more energy',loc='left',fontsize=10)
    ax.legend(frameon=False,fontsize=8)
    ax.grid(alpha=.15)
    ax=axes[1]
    tech=tech.set_index('technology').loc[['Coal','Gas CCGT','Utility solar PV']]
    med=tech.emissions_median_kt.values
    ax.bar([0,1,2],med,color=['#727e84','#c68b24','#147d78'],width=.65)
    ax.errorbar([0,1,2],med,yerr=[med-tech.emissions_min_kt.values,tech.emissions_max_kt.values-med],fmt='none',color='#253747',capsize=4)
    for i,x in enumerate(med):ax.text(i,x+18,f'{x:.1f}',ha='center',fontsize=10)
    ax.set_xticks([0,1,2],['Coal','Gas CCGT','Solar PV'])
    ax.set_ylabel('Life-cycle emissions (kt CO₂e)')
    ax.set_title('B  Electricity source changes emissions',loc='left',fontsize=10)
    ax.set_ylim(0,260)
    ax.grid(axis='y',alpha=.15)
    ax=axes[2]
    energy=258.468476
    shares=np.linspace(0,1,101)
    emissions=energy*(490*(1-shares)+48*shares)/1000
    ax.plot(shares*100,emissions,color='#147d78',lw=2.5)
    solar=(490-50*1000/energy)/(490-48)
    ax.axhline(50,color='#b94736',ls='--',lw=1)
    ax.scatter([solar*100],[50],color='#b94736',s=50,zorder=4)
    ax.annotate(f'{solar:.1%} solar share\nat a 50 kt budget',xy=(solar*100,50),xytext=(28,92),arrowprops={'arrowstyle':'->','color':'#253747'},fontsize=9)
    ax.set_xlabel('Solar share of pumping electricity (%)')
    ax.set_ylabel('Life-cycle emissions (kt CO₂e)')
    ax.set_title('C  A carbon limit constrains the mix',loc='left',fontsize=10)
    ax.set_xlim(0,100);ax.set_ylim(0,145);ax.grid(alpha=.15)
    fig.text(.5,-.04,'Engineering sensitivity, not observed pumping. B–C: 1 MAF, 50 m head, 65% wire-to-water efficiency.\nIPCC AR5 life-cycle factors; bars show medians and published ranges. The 50 kt budget is illustrative.',ha='center',fontsize=9)
    fig.tight_layout(w_pad=2.2)
    save(fig,'03_water_energy_carbon')

def pathway():
    fig,ax=plt.subplots(figsize=(11.8,6))
    ax.set_xlim(0,12);ax.set_ylim(0,6);ax.axis('off')
    def box(x,y,w,h,text,color='#e6f2ef'):
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.10',fc=color,ec='#7d9597',lw=1))
        ax.text(x+w/2,y+h/2,text,ha='center',va='center',fontsize=10)
    def arrow(start,end,dashed=False):
        ax.add_patch(FancyArrowPatch(start,end,arrowstyle='-|>',mutation_scale=13,color='#536977',lw=1.5,linestyle='--' if dashed else '-'))
    box(.2,4.55,3.2,1,'Global IAM literature\nSociety, energy, land use, emissions\nSSP-based forcing pathways','#edf0f4')
    box(4.4,4.55,3.2,1,'Published CMIP6 outputs\nPakistan temperature and rainfall\nThree pathways, two horizons')
    box(8.6,4.55,3.1,1,'Cooling degree days\nConstant-service energy index\nEfficiency scenarios')
    arrow((3.5,5.05),(4.3,5.05));arrow((7.7,5.05),(8.5,5.05))
    box(4.4,2.65,3.2,1,'Hydrology and basin operations\nSnow, melt, routing, withdrawals\nNeeded for future Kotri flow','#f9eee1')
    arrow((6,4.45),(6,3.75),True)
    ax.text(6.2,4.08,'Not simulated here',fontsize=9)
    box(.2,.6,3.2,1.2,'Historical Kotri record\nSeasonal deficit and flood account\nExisting retiming experiment')
    box(4.4,.6,3.2,1.2,'Illustrative water–energy ledger\nUpstream substitution volume\nPumping energy and carbon mix')
    box(8.6,.6,3.1,1.2,'Governance decisions\nFlow rules + groundwater limits\nEnergy efficiency + clean supply')
    arrow((3.5,1.2),(4.3,1.2));arrow((7.7,1.2),(8.5,1.2))
    arrow((10.15,4.45),(10.15,1.9))
    arrow((6,2.55),(6,1.9),True)
    ax.text(.2,3.45,'Awais et al.: CWatM + NEST/MESSAGEix\nlinks hydrology with upstream investment\nand downstream environmental constraints.',fontsize=10,va='center')
    ax.text(6,.12,'Green boxes contain analyses used here. Grey = external scenario literature. Amber = missing physical coupling.',ha='center',fontsize=9)
    ax.set_title('How the new analyses connect to integrated assessment and the original project',fontsize=14,pad=15)
    save(fig,'04_integrated_assessment_map')

if __name__=='__main__':
    climate();cooling();water_energy();pathway()
