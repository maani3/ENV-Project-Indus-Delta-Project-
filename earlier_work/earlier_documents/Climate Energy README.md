# Climate and energy additions

Open **Climate and Energy Additions.pdf**, the editable **.docx**, or the self-contained **.html**. The manuscript text is also in **Paper Additions.md**. These are additional analyses for the existing paper, not the final integrated submission.

## New results

- Three climate pathways, two horizons, six matched model runs; 216 seasonal/annual change records.
- Full-ensemble cooling degree days and 18 constant-service efficiency cases.
- 243 illustrative upstream pumping and electricity-mix combinations.
- Carbon-budget/solar-share calculations, plus a diagram connecting IAMs, GCMs, hydrology, and the project.
- Four standalone figures in PNG and vector PDF.

## Run

Install Python packages `requests pandas numpy matplotlib`. For document generation add `python-docx reportlab`.

```sh
python3 extend_climate.py
python3 cooling_energy.py
python3 water_energy.py
python3 make_figures.py
python3 export_documents.py
```

The first two scripts reuse supplied caches, so calculations can run offline. `extend_climate.py` also recognizes the previous project's climate archive when it is present. `inputs/release_rule_summary.csv` is a copy of the earlier historical release experiment's summary, not a newly fitted climate-flow relationship.

## Interpretation

The six-model temperature/precipitation sample and the portal's full-ensemble cooling product are separate analyses. National aggregates are not Indus Basin or Kotri projections. The emissions pathways carry no probabilities. Cooling electricity is a constant-service index, not forecast electricity demand.

Pumping heads, efficiencies, substitution fractions, solar shares, capacity factors, and carbon allowances are explicit sensitivity assumptions. IPCC AR5 electricity life-cycle factors are literature references, not measured Pakistani grid emissions. The groundwater calculation does not establish sustainable aquifer yields or delivery of water to Kotri. No IAM, hydrological model, reservoir model, or national dispatch model was run.

New downloaded source URLs and dates appear in `climate_sources.csv` and `cooling_degree_days.csv`. Files copied from the previous archive are identified in the climate manifest. References and additional boundaries are in the manuscript.
