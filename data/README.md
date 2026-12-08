# NYC data provenance

Both files were downloaded on 2026-12-08. They are bundled so the same historical data is available across sessions and during upstream outages.

| File | Publisher and direct source | SHA-256 |
| --- | --- | --- |
| nyc-hvi.csv | [NYC Department of Health and Mental Hygiene HVI Explorer download](https://a816-dohbesp.nyc.gov/IndicatorPublic/data-features/hvi/hvi-nta-2020.csv) | c808100bf9afd87d631bda4935ae25917249342daab3e3a337161b0999c8df16 |
| nyc-nta.geojson | [NYC Department of City Planning ArcGIS boundary query](https://services5.arcgis.com/GfwWNkhOj9bNBqoJ/ArcGIS/rest/services/NYC_Neighborhood_Tabulation_Areas_2020/FeatureServer/0/query?where=1%3D1&outFields=NTA2020&outSR=4326&maxAllowableOffset=0.00005&f=geojson) | d0aecd55cb35898968c8c98eb296d8604c3b7c43392a0001f41969552b2b0747 |

The charted/indexed field is the published HVI_RANK. Borough labels are derived from the NTA code prefix. The join uses the published NTACode and NTA2020 fields. The HVI file has 198 rows and 197 unique scored NTAs. Two GEOCODEs for Kingsbridge-Marble Hill (BX0802) have identical HVI, neighborhood name, vegetation and surface temperature values. HeatWise collapses them to one NTA, rejects conflicting duplicate scores or displayed characteristics, and matches all 197 scored NTAs to one boundary each. All 197 displayed scores agree with the Health Department’s machine-readable indicator when joined by NTA code through the CSV’s GEOCODE field. The indicator omits the extra CSV alias for BX0802. There are 262 statistical boundaries in the geography file. The boundary service generalizes coordinates by up to 0.00005 degrees for visualization. See [the City Planning NTA catalog](https://data.cityofnewyork.us/d/9nt8-h7nd) for the geography definition.

The NYC data explorer labels this HVI measure 2023, using the 2020 NTA geography. The separately catalogued Open Data distribution (4mhf-duep) shows an issue date of June 17, 2024. The indicator year, boundary vintage, input observation dates, catalog issue date, and HeatWise download date describe different events. See [EquityNYC’s 2023 indicator](https://equity.nyc.gov/domains/core-infrastructure-and-environment/heat-vulnerability-index) and [NYC Health’s published indicator 2411](https://github.com/nychealth/EHDP-data/blob/production/indicators/data/2411.json). Documented inputs include 2016–2020 ACS income, 2017 LiDAR vegetation, 2020 Census population, August 27, 2020 ECOSTRESS surface temperature, and 2017 Housing and Vacancy Survey air conditioning. See the [NYC HVI methodology](https://a816-dohbesp.nyc.gov/IndicatorPublic/data-explorer/climate/?id=2411) and [official Open Data catalog entry](https://catalog.data.gov/dataset/heat-vulnerability-index-rankings). HVI is ordinal and describes relative vulnerability. For refreshes, re-download the source files, verify schema and joins, update checksums and dates, and re-run all tests.

## Tree canopy

Source: NYC Parks, University of Vermont and The Nature Conservancy, [Canopy2021_NTA, layer 1 of the Our Urban Forest canopy service](https://services3.arcgis.com/xJHn8F2NTtwCMFtX/ArcGIS/rest/services/StoryMapCanopy2021/FeatureServer/1). The [NYC Parks canopy StoryMap](https://storymaps.arcgis.com/stories/8df70e11143b4eb8b19b282b06dec1c9) identifies this as 2021 tree cover from a 2017–2021 LiDAR analysis. The cover measure is the share of neighborhood land under tree crowns, independent of ownership. It includes trees over both vegetated and paved areas. This is separate from the 2017 all-vegetation input to HVI.

| Source field | Use |
| --- | --- |
| NTA_ID | 2020 NTA identifier, checked against City Planning's NTA2020 keys. |
| CanCov | Published 2021 canopy coverage on a 0–100 percentage scale. |
| Can_Current_Acres | 2021 tree canopy area in acres, used to check the published percentage. |
| NTA_Acres | Neighborhood land area in acres, the denominator for the area check. |

Verified on 2026-12-08 using an unauthenticated attribute query. All 262 unique Parks codes matched the 262 bundled City Planning boundary codes, and all 197 scored HeatWise areas had a published canopy percentage. The remaining 65 canopy records do not have a published HVI score in the snapshot. HeatWise leaves absent, null, and unmatched values unavailable. It uses the exact code, including BX0802 for cross-borough Kingsbridge-Marble Hill. Borough filters use the existing NTA code assignment. Coverage agrees with canopy acres divided by land acres within source rounding.

The [public ArcGIS item metadata](https://www.arcgis.com/sharing/rest/content/items/33f084d23bb540259f53e6c25d2cd4e7?f=pjson) points to [NYC.gov Terms of Use](https://www.nyc.gov/main/terms-of-use) and lists no separate permissive data license. HeatWise queries the source for four factual attributes when needed. Run `python -m canopy` to save a validated local offline snapshot in `data/nyc-canopy-2021.local.csv`, which Git ignores. The MIT code license covers HeatWise code. Review canopy data terms before external distribution.

### Benchmark and display

The profile and scatterplot use an unweighted median of canopy coverage among all scored NTAs with a verified canopy value. Areas with missing canopy do not contribute to the benchmark. The verified snapshot has a 19.67% median across 197 such areas. The optional highlight uses HVI 4–5 and canopy strictly below this median. Borough and HVI filters change the displayed points and highlighted count but leave the reference population unchanged. In the verified data, 48 areas meet the rule before filtering.

The canopy measurement is distinct from the HVI's 2017 vegetation input. Geographic alignment supports comparison of area-level historical measures across different vintages. It does not support causal estimates, parcel-level planting suitability, or changes in air temperature. HeatWise displays the verified 2017 vegetation and August 27, 2020 satellite land surface temperature values where available, with their observation dates.

## Official neighborhood directory

`nyc-nta-names.csv` contains only NTA2020, NTAName, and BoroName from the [same City Planning boundary service](https://services5.arcgis.com/GfwWNkhOj9bNBqoJ/ArcGIS/rest/services/NYC_Neighborhood_Tabulation_Areas_2020/FeatureServer/0/query?where=1%3D1&outFields=NTA2020%2CNTAName%2CBoroName&returnGeometry=false&f=json), retrieved 2026-12-08. All 262 directory codes match the bundled geometry exactly. Reports use City Planning names including statistical areas such as parks and airports. They can include canopy for areas without a published HVI. The 197-paired-area benchmark has the same definition as the neighborhood profile and scatterplot.

## Comparison narratives and borough summaries

The comparison view describes the first two selected areas in selection order and gives each selected area an individual canopy comparison against the fixed NYC reference, when available. HVI categories are compared as ordered groups. Canopy differences are in percentage points, rounded to two decimals. A missing measurement generates an availability note. Neither measure is imputed.

Borough summaries first apply the selected borough and HVI filters, then group scored areas by borough and HVI category. The median is computed from available canopy in each group. The table counts all scored areas in the group and splits them into with-canopy and without-canopy counts. Canopy-only areas remain available in reports. Groups without canopy have a blank median and no marker. Marker size represents the number of areas with canopy. Small or uneven groups and overlapping methodological inputs limit interpretation. There is no significance test, causal estimate, or forecast.

The report and Community Action views use the official 2020 NTA directory, with recorded borough assignment, and do not invent measurements for unscored or unmatched areas. Reports give the local New York date at generation and cite each data source. The canopy source is queried or read from a locally downloaded snapshot outside Git.

## Map context in v0.4

Map selection outlines the existing City Planning polygon and opens the matching profile by exact NTA code. The two measures shown in the selection are the same dated HVI and tree canopy values available in the profile. The map retains its numeric table and geographic source links.

The [NYC Council Heat and Cooling Equity map](https://council.nyc.gov/data/heat/) and its [public data and methods](https://github.com/NewYorkCityCouncil/heat_map) were reviewed as a separate resource. Council requests attribution for use of its map. It uses Landsat 8 land surface temperatures from June–September 2020–2022 and shows pixel-level deviations from the city mean, with a moving-window average in the published map. Neither the raster units nor its observations correspond directly to the 2020 NTA scores or HeatWise's dated surface-temperature field. HeatWise links to the map and does not bundle or aggregate its raster. An additional analysis would require a documented spatial aggregation and separate review of reuse conditions for the downloaded files.

## Community project proposals

The planner reads the same official NTA directory and preserves missing HVI and canopy as unavailable. Proposal PDFs show those observations with their dates and link to source data and category-specific NYC resources. Editable goals, partners, activities, timelines and measures are proposed work. HeatWise does not estimate intervention effects or check site feasibility. The external Cool Options finder and site operators provide current operating information. Draft edits are held in the active Streamlit session. HeatWise makes no municipal submissions or outreach requests.
