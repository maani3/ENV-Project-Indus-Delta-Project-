# Environmental flows below Kotri Barrage: code and data

Files for the ENGG562/ENV462 term paper "Climate, Energy, and Governance Dimensions of Environmental Flow Protection Below Kotri Barrage" (LUMS, Fall 2026).

## Folders

| Folder | What it holds |
|---|---|
| `paper/` | Final report (`.tex`, `.pdf`) and the six figures it uses |
| `figures/` | `make_figures.py` and the six figures as PDF and PNG |
| `flow/` | Kotri flow data, the flow audit and the retiming test |
| `climate_energy/` | Climate, cooling and pumping scripts and their results |
| `ngfs/` | Pakistan values read from six NGFS scenarios |
| `messageix/` | The MESSAGEix model and its results |

## How to run

    pip install -r requirements.txt

| Command (run inside the folder) | Result | Report section |
|---|---|---|
| `flow/`: `python flow_checks.py` | Prints the 32 years, 29 years, 84% and 36% values | 1 |
| `flow/`: `python release_stress.py` | Retiming test (Rabi deficit 1.34 to 0.47 MAF) | 4 |
| `climate_energy/`: `python extend_climate.py` | Downloads and compares six CMIP6 models | 2 |
| `climate_energy/`: `python cooling_energy.py` | Downloads CDD65 and calculates the cooling index | 3 |
| `climate_energy/`: `python water_energy.py` | Pumping energy and emissions, 243 cases | 4 |
| `messageix/`: `python kotri_messageix.py` | Seven model cases and 12 cost tests; prints the discounted costs | 4.1 |
| `figures/`: `python make_figures.py` | Draws Figures 1 to 6 | All |

The model also needs Java and is tested with Python 3.13. It runs under the GAMS demo licence: `pip install -r messageix/requirements.txt`.

To build the report, run `pdflatex indus_delta_final_report.tex` twice in `paper/`.

## Data sources

- **Annual flow totals** (`flow/ffc_annual.csv`): Federal Flood Commission annual reports.
- **Ten-day flows** (`flow/kotri_ten_day.csv`): transcribed from a public compilation on Scribd with an unknown author (https://fr.scribd.com/document/522852879/Copy-of-Graphs-Sindh-Barrage-new). This is not an official release. The annual sums agree with the official totals (mean absolute difference 0.018 MAF, 44 years).
- **Natural flow** (`flow/cwatm_seasonal_comparison.csv`): approximate values read from a chart in Awais et al. (2022), Fig. 2A. The September value comes from a different line of that chart (the 70% series divided by 0.70).
- **Climate**: World Bank Climate Change Knowledge Portal. The URLs and access times are in `climate_sources.csv` and `cooling_degree_days.csv`.
- **NGFS scenarios** (`ngfs/`): selected Pakistan values (GCAM 5.3) from the AR6 Scenario Explorer hosted by IIASA (Byers et al., 2022), read on 25 December 2026. Only the values used in the report are here. Get the full data from https://data.ece.iiasa.ac.at/ar6/ and follow its licence.
- **Emission factors**: IPCC AR5 WGIII Annex III, Table A.III.2.

## Limits

- `analyze.py` needs `wapda_kotri_daily.csv` for its daily summary. That file is not in this package, so the script stops there. Use `flow_checks.py` for the numbers in the report.
- `extend_climate.py` and `cooling_energy.py` need an internet connection. Their saved results are included.
- The climate data are national averages. They are not projections of Kotri flow.
- The model has one node. It does not simulate rivers or aquifers.

The font in `figures/fonts/` is TeX Gyre Heros (GUST Font License), converted to TrueType and renamed.
