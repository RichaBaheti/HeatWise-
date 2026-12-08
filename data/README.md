# NYC data provenance

Both files were downloaded on 2026-12-08. They are bundled so the same historical data is available across sessions and during upstream outages.

| File | Publisher and direct source | SHA-256 |
| --- | --- | --- |
| nyc-hvi.csv | [NYC Department of Health and Mental Hygiene HVI Explorer download](https://a816-dohbesp.nyc.gov/IndicatorPublic/data-features/hvi/hvi-nta-2020.csv) | c808100bf9afd87d631bda4935ae25917249342daab3e3a337161b0999c8df16 |
| nyc-nta.geojson | [NYC Department of City Planning ArcGIS boundary query](https://services5.arcgis.com/GfwWNkhOj9bNBqoJ/ArcGIS/rest/services/NYC_Neighborhood_Tabulation_Areas_2020/FeatureServer/0/query?where=1%3D1&outFields=NTA2020&outSR=4326&maxAllowableOffset=0.00005&f=geojson) | d0aecd55cb35898968c8c98eb296d8604c3b7c43392a0001f41969552b2b0747 |

The charted/indexed field is the published HVI_RANK. Borough labels are derived from the NTA code prefix. The join uses the published NTACode and NTA2020 fields. The HVI file has 198 rows and 197 unique scored NTAs. Two GEOCODEs for Kingsbridge-Marble Hill (BX0802) have identical HVI, neighborhood name, vegetation and surface temperature values. HeatWise collapses them to one NTA, rejects conflicting duplicate scores or displayed characteristics, and matches all 197 scored NTAs to one boundary each. There are 262 statistical boundaries in the geography file. The boundary service generalizes coordinates by up to 0.00005 degrees for visualization. See [the City Planning NTA catalog](https://data.cityofnewyork.us/d/9nt8-h7nd) for the geography definition.

The NYC data explorer labels this HVI measure 2023, using the 2020 NTA geography. Documented inputs include 2016–2020 ACS income, 2017 LiDAR vegetation, 2020 Census population, August 27, 2020 ECOSTRESS surface temperature, and 2017 Housing and Vacancy Survey air conditioning. See the [NYC HVI methodology](https://a816-dohbesp.nyc.gov/IndicatorPublic/data-explorer/climate/?id=2411) and [official Open Data catalog entry](https://catalog.data.gov/dataset/heat-vulnerability-index-rankings). HVI is ordinal and describes relative vulnerability. For refreshes, re-download the source files, verify schema and joins, update checksums and dates, and re-run all tests.
