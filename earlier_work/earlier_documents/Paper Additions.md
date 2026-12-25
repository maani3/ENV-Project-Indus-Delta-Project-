# Climate pathways, cooling demand, and the energy cost of protecting Indus Delta flows

Paper-ready additions to the Indus Delta project | 24 December 2026

These additions extend the completed historical-flow and release-timing analyses. New work comprises a three-pathway, two-horizon CMIP6 comparison; a cooling-energy exposure calculation; and an upstream water-substitution energy and carbon model. The integrated-assessment discussion explains how these pieces connect to the course and to the original research question.

## 1. Lower forcing limits late-century warming, while seasonal rainfall remains uncertain

The environmental-flow problem occurs within a changing climate whose trajectory depends on global development and mitigation. We extended the existing Pakistan climate comparison to SSP1-2.6, SSP2-4.5, and SSP5-8.5, examining 2040–2059 and 2080–2099 against 1995–2014. These are conditional pathways, without assigned probabilities. SSP5-8.5 is used as a high-forcing stress case, rather than a forecast of current policies. The numbers after the hyphen refer approximately to radiative forcing in watts per square metre by 2100, not degrees of warming (IPCC, 2021).

The analysis uses published, downscaled and bias-corrected CMIP6 climatologies from the World Bank Climate Change Knowledge Portal. We paired historical and future values within six models using the r1i1p1f1 member: ACCESS-CM2, CanESM5, GFDL-ESM4, MIROC6, MPI-ESM1-2-HR, and MRI-ESM2-0. Temperature means use standard-year day weights; precipitation totals sum the relevant months. The geographic unit is Pakistan. It does not cover the full transboundary Indus Basin or resolve the delta separately (World Bank, n.d.-a).

| Pathway | Annual warming, 2040–2059 | Annual warming, 2080–2099 | Rabi rainfall change, 2080–2099 |
| --- | --- | --- | --- |
| SSP1-2.6 | +1.46°C | +1.59°C | +3.3% (−9.5% to +12.5%) |
| SSP2-4.5 | +1.73°C | +2.73°C | −3.0% (−21.9% to +29.1%) |
| SSP5-8.5 | +2.35°C | +5.10°C | +14.9% (−8.0% to +57.2%) |

Table 1. Temperature columns show medians of six within-model changes. Rainfall shows the median and full six-model range. All changes use 1995–2014 as the baseline. Rabi covers October–March.

The median within-model annual temperature contrast between SSP5-8.5 and SSP1-2.6 is 0.88°C at mid-century and 3.53°C at late century. The latter spans 3.25–5.90°C across the six models. This contrast is calculated before taking the median, so it need not equal the difference between the two medians in Table 1. All six models have greater late-century annual warming under the higher-forcing pathway.

Rainfall does not follow an equally simple ranking. Under SSP5-8.5, median Rabi rainfall changes from −5.0% at mid-century to +14.9% at late century; individual models include both signs in each period. In the SSP2-4.5 late-century sample, four of six models become warmer and drier in Rabi. These counts describe sampled climatological changes, not drought-event frequencies or probabilities.

![Figure 1](figures/01_climate_pathways.png)

Figure 1. The sampled models show strong late-century separation in annual warming between the low- and high-forcing pathways. Seasonal rainfall changes retain considerable disagreement, making one assumed future supply trajectory a weak basis for environmental-flow planning.

For governance, mitigation and adaptation operate on different scales. Global emissions choices influence the climate conditions within which Pakistan must plan. Domestic decisions still determine how available water is allocated across seasons and users. Neither warmer conditions nor a positive national rainfall change specifies a future Kotri release. That requires a basin hydrological and operations model accounting for snow and ice, runoff, withdrawals, storage, and routing. The historical timing problem therefore remains relevant under every pathway, without being attributed to climate change by this analysis.

## 2. Warming increases cooling exposure and raises the value of energy efficiency

We added an energy-relevant climate indicator using the portal's annual cooling degree days, CDD65. For each day, the index accumulates temperature above a 65°F, or approximately 18.3°C, threshold. A daily mean of 75°F contributes 10°F-days. The annual climatology describes average accumulated cooling exposure, not a count of hot days. CCKP reports this indicator in Fahrenheit-based units; Celsius-based degree days are obtained by dividing by 1.8 (World Bank, n.d.-b).

The CDD analysis uses the portal's full-ensemble median and p10–p90 values, separately from the six named temperature and precipitation runs. Its historical national median is 4,195.85°F-days. The following changes are ratios of future to historical ensemble medians; they are not medians of paired model changes.

| Pathway | CDD change, 2040–2059 | CDD change, 2080–2099 | Late-century cooling electricity index with 25% higher COP |
| --- | --- | --- | --- |
| SSP1-2.6 | +12.7% | +14.7% | 91.8 |
| SSP2-4.5 | +16.0% | +27.2% | 101.7 |
| SSP5-8.5 | +22.2% | +55.8% | 124.6 |

Table 2. The energy index sets historical cooling electricity to 100 and holds cooled floor area, equipment access, building characteristics, and operating behavior constant. COP means coefficient of performance, or cooling supplied per unit of electricity consumed.

To connect the indicator to an energy decision, we use a deliberately simple constant-service calculation:

Electricity index = 100 × (future CDD / historical CDD) ÷ (future COP / historical COP).

A 25% increase in COP means dividing electricity requirements by 1.25 for the same cooling service. It is a 20% electricity saving at fixed cooling load. Under late-century SSP1-2.6, this efficiency assumption more than offsets the climate-driven increase in the index. Under SSP5-8.5, it leaves the index at 124.6, or 24.6% above baseline. A 50% COP improvement brings the high-forcing index to 103.9. In this linear calculation, maintaining the baseline under that pathway requires a 55.8% COP increase.

![Figure 2](figures/02_cooling_energy.png)

Figure 2. Climate-driven cooling exposure rises across all three pathways. The efficiency scenarios show how the same technology improvement has different outcomes under different climate conditions; these indices are not forecasts of Pakistan's electricity consumption.

The governance connection is that water-management investments will operate alongside rising cooling needs. Electricity planning must accommodate pumps, households, and other users together. Building performance and cooling efficiency can moderate additional energy requirements, while clean electricity can reduce their emissions. Our calculation does not quantify electricity competition, shortages, or tariffs. National spatial averages are not population-weighted exposure, and actual demand also depends on income, electrification, air-conditioner ownership, humidity, behavior, and heat extremes. The index isolates one climate pressure on the energy system.

## 3. Replacing surface water with pumping creates an energy and carbon burden

The existing release experiment explored moving water from Kharif to Rabi. We now examine a different response: upstream users partly replace reduced surface-water withdrawals with groundwater. This is a hypothetical compensation mechanism, not a proposal to pump groundwater directly into the delta. We calculate its gross pumping electricity and associated life-cycle emissions. Whether a reduction in surface withdrawals actually reaches Kotri depends on enforceable allocation, routing, return flows, and river–aquifer interactions, none of which is simulated here.

The physical calculation is:

Pumping energy in joules = ρ × g × V × H ÷ η.

Here ρ is water density, 1,000 kg/m³; g is gravitational acceleration, 9.80665 m/s²; V is pumped volume; H is total dynamic head, including lift and hydraulic losses; and η is wire-to-water efficiency. One MAF equals approximately 1.23348 billion m³. One GWh equals 3.6 trillion joules. The dependence on head and efficiency follows standard water-lifting principles (FAO, n.d.).

We evaluate 20, 50, and 100 metres of head; 50%, 65%, and 75% efficiency; and substitution fractions of 25%, 50%, and 100%. These are analyst-selected sensitivity assumptions, without claims that they describe a representative Pakistani well. At the central assumption of 50 metres and 65% efficiency, pumping 1 MAF requires 258.5 GWh. Across the head and efficiency combinations, the requirement ranges from 89.6 to 672.0 GWh per MAF.

| Electricity source | Energy for 1 MAF | Life-cycle emissions for 1 MAF |
| --- | --- | --- |
| Gas combined-cycle reference | 258.5 GWh | 126.6 kt CO₂e |
| Half gas, half solar by delivered electricity | 258.5 GWh | 69.5 kt CO₂e |
| Utility solar PV reference | 258.5 GWh | 12.4 kt CO₂e |

Table 3. Central pumping assumptions are held constant. Life-cycle technology factors are the IPCC AR5 medians of 490 g CO₂e/kWh for gas combined cycle and 48 g CO₂e/kWh for utility solar PV. These literature benchmarks are not Pakistan's measured grid mix or current marginal emissions factors (IPCC, 2014).

Switching the reference electricity source from gas to solar reduces the calculated life-cycle emissions by 90.2%, but leaves the pumped water volume at 1 MAF. Consequently, a low-carbon pumping policy does not by itself establish sustainable groundwater use. A scenario in which solar pumping doubles abstraction would still have substantially lower calculated emissions than the gas reference while extracting twice as much water. This is an illustrative rebound case, not an estimated behavioral response. FAO identifies the need to manage over-abstraction risks when deploying solar irrigation (FAO, 2018).

We also connect the calculation to the original project at a transparent scale. In the historical replay, the mean Rabi deficit was 1.34015 MAF before retiming and 0.47458 MAF after the buffered rule. If upstream substitution equaled either entire residual volume, the corresponding central pumping requirements would be 346.4 and 122.7 GWh. The 223.7 GWh difference is a conditional gross pumping requirement, not a measured electricity saving. The original retiming calculation excludes storage and energy costs, and no province or aquifer is assigned these withdrawals.

![Figure 3](figures/03_water_energy_carbon.png)

Figure 3. The engineering scenarios show how pumping depth, electricity source, and a carbon constraint affect the energy consequences of water substitution. Cleaner electricity reduces emissions, while groundwater availability and downstream delivery remain separate constraints.

A small integrated decision calculation makes the carbon trade-off explicit. Let s be the solar share of delivered pumping electricity and B an illustrative annual life-cycle emissions allowance in kilotonnes. For the 1 MAF central case:

258.5 × [490 × (1 − s) + 48 × s] ÷ 1,000 ≤ B.

At B = 50 kt CO₂e, the minimum solar share is 67.1%. At 25 kt it is 89.0%; at 100 kt it is 23.3%. A 10 kt allowance is infeasible within this two-technology menu at the assumed energy requirement, because even the solar reference emits 12.4 kt. These allowances are analytical choices, not national commitments. The constraint demonstrates how an environmental-water decision can interact with an energy-system emissions limit; it does not identify a least-cost investment portfolio.

For scale, 258.5 GWh is the annual energy equivalent of approximately 147.5 MW of solar at an assumed 20% capacity factor, or 122.9–163.9 MW at 24–18%. This is not a standalone pumping-system design. It excludes time matching, storage, reserve supply, and distribution losses. At unchanged volume and head, shifting water through an existing hydropower turbine could change the timing of generation without necessarily reducing annual generation; our pumping calculation makes no claim about a hydropower penalty.

The policy implication is to evaluate environmental-flow measures together with groundwater limits, energy supply, and financing. Metering pumping and protecting downstream allocations matter alongside electrification. The electricity mix can change carbon outcomes; it cannot certify aquifer sustainability, ecological recovery, or equitable access to water.

## 4. Integrated assessment connects the climate scenarios to sectoral choices

Integrated assessment models represent interactions among human systems such as energy, land use, technology, economic activity, and emissions. The SSP literature uses these models to construct emissions and land-use pathways, which then inform physical climate simulations. A GCM calculates climate responses to those inputs. A basin model subsequently translates climatic conditions into water availability and operating constraints. This sequence explains how IAMs and GCMs enter an environmental-flow study without treating their outputs as interchangeable (IPCC, 2021; IPCC, 2022).

Awais et al. (2022) provide the direct Indus comparison. Their NEST framework combines CWatM hydrology with MESSAGEix-based water–energy–land planning to examine upstream transformations under downstream flow constraints. Their scenario table uses SSP2 socioeconomic assumptions and RCP6.0 climate forcing, alongside policy and technology assumptions. It should not be described as the same CMIP6 scenario experiment used here. Their work identifies upstream pumping, treatment, and efficiency investments as part of the response to stronger environmental-flow requirements. Our new accounting isolates one energy mechanism within that broader question.

![Figure 4](figures/04_integrated_assessment_map.png)

Figure 4. The additions connect published global climate pathways, cooling exposure, historical flow deficits, and illustrative pumping choices. Dashed connections identify physical modeling still required to translate future climate into future Kotri releases.

The course contribution is a linked argument: emissions pathways alter future climate pressures; adaptation changes the allocation and timing of scarce water; and some adaptation responses create additional energy demand or groundwater pressure. The preferred response therefore depends on more than water volume. It also depends on carbon objectives, aquifer constraints, responsibility for energy costs, and who retains access during shortages.

We processed published GCM outputs and ran the stated accounting models. We did not run a new global IAM, CWatM, NEST, or MESSAGEix model, estimate basin-wide welfare, or optimize Pakistan's electricity system. These boundaries allow the report to claim an original, reproducible screening contribution without presenting illustrative scenarios as forecasts.

## Placement within the four-output final report

Keep the final report within the required four-output structure. These additions can be combined with existing results as follows.

| Final report output | Material to include |
| --- | --- |
| Annual benchmarks conceal persistent seasonal low flows | Existing historical benchmark analysis and timing figure |
| Emissions pathways change warming and cooling pressures | New Sections 1–2, retaining the distinction between the six-model and full-ensemble analyses |
| Environmental-flow responses create water–energy trade-offs | Existing retiming result plus selected calculations from Section 3 |
| Coordinated adaptation requires flow, groundwater, and energy rules | The decision framework, distributional questions, and Section 4 synthesis |

Use Figure 4 to explain the modeling connection, not as a replacement for a results-led opening figure. Select the most important results from this supplement instead of appending every paragraph. The pumping analysis is an extension of the original question about alternative ways to protect delta flows, and the cooling analysis places those choices within a changing energy-demand context.

## Data and calculations supplied with these additions

The folder contains 84 monthly climate-response archives, 21 annual cooling-index archives, model-level and summarized changes, a constant-service cooling index, 243 pumping scenarios, technology-factor sensitivities, a carbon-budget calculation, and four figures in PNG and vector PDF formats. All new downloads were accessed on 24 December 2026. Some historical and mid-century climate responses were reused from the project's existing archive; the source manifest distinguishes those files. The methods use Python, pandas, NumPy, requests, and Matplotlib. Document exports additionally use python-docx and ReportLab.

Source files are extend_climate.py, cooling_energy.py, water_energy.py, and make_figures.py. The inputs directory includes the earlier release-rule summary used to anchor the pumping scenarios. Figure captions distinguish climate projections, constant-service calculations, and analyst-selected engineering assumptions. The source data and equations support the stated results; the exercise does not establish a causal link between historical low flows and climate change.

## References

Awais, M., Vinca, A., Parkinson, S., McPherson, M., Byers, E., Willaarts, B., Muhammad, A., & Riahi, K. (2022). Replenishing the Indus Delta through multi-sector transformation. Frontiers in Environmental Science, 10, 958101. https://doi.org/10.3389/fenvs.2022.958101

Food and Agriculture Organization of the United Nations. (n.d.). Water lifting devices: Water lifting for irrigation. https://www.fao.org/4/ah810e/ah810e04.htm

Food and Agriculture Organization of the United Nations. (2018). Positive prospects for solar-powered irrigation systems. https://www.fao.org/energy/news-and-events/news/news-details/Positive-prospects-for-solar-powered-irrigation-systems/en

Intergovernmental Panel on Climate Change. (2014). Annex III: Technology-specific cost and performance parameters. In Climate Change 2014: Mitigation of Climate Change. Table A.III.2. https://www.ipcc.ch/site/assets/uploads/2018/02/ipcc_wg3_ar5_annex-iii.pdf

Intergovernmental Panel on Climate Change. (2021). Chapter 1: Framing, context and methods. In Climate Change 2021: The Physical Science Basis. https://www.ipcc.ch/report/ar6/wg1/chapter/chapter-1/

Intergovernmental Panel on Climate Change. (2022). Annex III: Scenarios and modelling methods. In Climate Change 2022: Mitigation of Climate Change. https://www.ipcc.ch/report/ar6/wg3/downloads/report/IPCC_AR6_WGIII_Annex-III.pdf

World Bank. (n.d.-a). CMIP6: Climate Change Knowledge Portal data collections. Retrieved December 24, 2026, from https://worldbank.github.io/climateknowledgeportal/docs/collections/cmip6-x0.25.html

World Bank. (n.d.-b). Climate Change Knowledge Portal metadata. Retrieved December 24, 2026, from https://climateknowledgeportal.worldbank.org/metadata
