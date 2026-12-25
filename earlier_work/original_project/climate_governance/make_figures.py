"""Render slide-ready climate and release-rule figures from analysis CSVs."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
NAVY = "#142c40"
TEAL = "#146f75"
RUST = "#aa4b32"
GREY = "#546675"
plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":12, "axes.spines.top":False,
                     "axes.spines.right":False, "text.color":NAVY, "axes.labelcolor":NAVY,
                     "axes.titlecolor":NAVY, "xtick.color":GREY, "ytick.color":GREY})

def save(fig, name):
    for ext in ("png","pdf"):
        fig.savefig(ROOT / f"{name}.{ext}", dpi=190, facecolor="white")
    plt.close(fig)

def climate():
    d=pd.read_csv(ROOT/"paired_gcm_changes.csv")
    d=d[d.region=="PAK"]
    fig,axs=plt.subplots(1,2,figsize=(12.2,5.35))
    fig.subplots_adjust(left=.18,right=.97,bottom=.19,top=.74,wspace=.29)
    fig.text(.055,.94,"Pakistan warms across all six models. Rainfall varies.",fontsize=22,weight="bold")
    fig.text(.055,.87,"CMIP6 downscaled projections | 2040–2059 minus 1995–2014",color=GREY)
    rows=[("Rabi","ssp585","Rabi · SSP5-8.5"),("Rabi","ssp245","Rabi · SSP2-4.5"),
          ("JAS","ssp585","Jul–Sep · SSP5-8.5"),("JAS","ssp245","Jul–Sep · SSP2-4.5")]
    for ax,var,title,label in zip(axs,("tas","pr"),("Seasonal warming","Seasonal precipitation"),
                                  ("Change in mean temperature (°C)","Change in seasonal total (%)")):
        ax.set_title(title,loc="left",fontsize=15,weight="bold")
        for i,(season,scenario,_) in enumerate(rows):
            v=d[(d.variable==var)&(d.season==season)&(d.scenario==scenario)].change.to_numpy()
            c=TEAL if scenario=="ssp245" else RUST
            ax.hlines(i,v.min(),v.max(),color=c,alpha=.45,lw=2)
            ax.scatter(v,i+np.linspace(-.085,.085,len(v)),s=24,color=c,zorder=3)
            ax.scatter([np.median(v)],[i],s=90,marker="D",color=NAVY,edgecolor="white",zorder=4)
        ax.axvline(0,color="#8a9aa7",lw=1,ls="--")
        ax.set(yticks=range(len(rows)),yticklabels=[r[2] for r in rows],xlabel=label,ylim=(-.5,3.5))
        ax.grid(axis="x",alpha=.16)
    axs[1].tick_params(axis="y", left=False, labelleft=False)
    fig.text(.055,.05,"Dots = paired changes in six selected GCM runs. Diamond = median. Line = sample min–max. Source: World Bank CCKP.",fontsize=9.6,color=GREY)
    save(fig,"climate_projection_panel")

def rules():
    d=pd.read_csv(ROOT/"release_rule_summary.csv")
    stresses=list(d.stress.unique())
    order=["Observed timing","Retiming only","Rolling flood safeguard","Rolling safeguard + 10 MAF buffer"]
    labels=["Same timing","Retiming only","Rolling safeguard","Safeguard + buffer"]
    colors=["#a3b0ba",RUST,"#deab86",TEAL]
    fig,axs=plt.subplots(1,2,figsize=(12.2,5.6))
    fig.subplots_adjust(left=.08,right=.97,bottom=.25,top=.72,wspace=.29)
    fig.text(.055,.94,"Retiming reduces Rabi deficits. Flood trade-offs remain.",fontsize=21,weight="bold")
    fig.text(.055,.87,"Illustrative Kotri discharge stress tests | up to 1 MAF retimed per year",color=GREY)
    x=np.arange(4)
    for i,(rule,label,c) in enumerate(zip(order,labels,colors)):
        sub=d[(d.cap_maf==1)&(d.rule==rule)].set_index("stress").loc[stresses]
        for ax,col in zip(axs,("mean_rabi_deficit_maf","windows_below_25")):
            ax.bar(x+(i-1.5)*.18,sub[col],width=.17,label=label,color=c)
    for ax,title,ylabel in zip(axs,("Average Rabi deficit","Five-year flood proxy misses"),
                              ("Shortfall below 5,000 cusecs (MAF)","Windows below 25 MAF (out of 40)")):
        ax.set_title(title,loc="left",weight="bold")
        ax.set(xticks=x,xticklabels=["Historical","Drier\nRabi","Wetter Kharif\ndrier Rabi","Both\ndrier"],ylabel=ylabel)
        ax.grid(axis="y",alpha=.18)
    axs[1].set(yticks=[0,1,2],ylim=(0,2.35))
    h,l=axs[0].get_legend_handles_labels()
    fig.legend(h,l,loc="lower center",bbox_to_anchor=(.54,.093),ncol=4,frameon=False,fontsize=10)
    fig.text(.055,.045,"Discharge stresses are analyst-selected. The buffer is 10 MAF on the rolling planning target. Storage and province-level costs are excluded.",fontsize=9.1,color=GREY)
    save(fig,"release_rule_panel")

if __name__=="__main__":
    climate()
    rules()
