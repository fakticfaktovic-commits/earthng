# DEM source inventory — initial evidence

Status: initial source/provenance inventory from repository code and provider documentation. This is not a claim that any candidate dataset has already been downloaded, aligned, or validated against an EarthNG country pack.

## Existing EarthNG elevation inputs

| Input | Current use in EarthNG | What is established | What remains to verify |
|---|---|---|---|
| AWS Open Data Terrarium z12 tiles | General/global base elevation | `fast_dem.py` downloads `elevation-tiles-prod/terrarium/12/{x}/{y}.png`; RGB decodes to metres at 1/256 m storage increments. The repository describes this source as SRTM-derived. | Exact upstream source mosaic/version, per-area source provenance, vertical datum, acquisition dates, void filling, and accuracy. Encoding precision is not measurement accuracy. |
| Estonia Maa- ja Ruumiamet DTM | Local higher-resolution replacement/blend | `est_dem.py` requests `dtm-10` through WCS, checks EPSG:3301, sets 0 as nodata, reprojects into Terrarium tile grids, and feathers coverage edges. The code identifies it as a 10 m bare-earth DTM. | Product version/date, documented vertical accuracy and vertical reference, full licence conditions, and edge agreement against independent checkpoints. |
| Procedural terrain / erosion | Runtime surface detail and bounded local drainage cuts | Python/Lua implementations and parity tests exist; erosion documentation describes local detail rather than major catchment reconstruction. | Geographic correctness against independent terrain/hydrography; procedural output must not be mistaken for measured terrain. |

## Candidate independent reference sources

### Copernicus DEM GLO-30 / GLO-90

- Official collection page: <https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM>
- Official data documentation: <https://documentation.dataspace.copernicus.eu/Data/Others/CCM.html>
- GLO-30 is a global 1 arc-second product; GLO-90 is 3 arc-second.
- The provider describes the product as a **digital surface model (DSM)**, so vegetation and buildings can affect heights. It is useful for broad landform cross-checks, but is not a bare-earth truth surface in forests or cities.
- The collection page reports absolute vertical accuracy below 4 m at 90% linear error, relative vertical accuracy below 2 m on slopes up to 20% and below 4 m on steeper slopes, and absolute horizontal accuracy below 6 m at 90% circular error. These are product-level specifications, not guarantees for every local tile.
- GLO-30/GLO-90 are listed as globally available with a free licence, but redistribution and attribution obligations must be followed. The provider specifies an attribution notice for public communication/distribution and a modified-data notice when adapted.
- The source mosaic includes multiple contributing elevation datasets. It is an independent product for comparison, but not necessarily independent at every location from the inputs underlying other global DEM products.

**EarthNG use:** candidate for regional-scale cross-checks and broad landform/slope diagnostics, with DSM-vs-DTM differences flagged. Do not silently substitute it for a bare-earth DTM.

### USGS 3DEP (United States only)

- Official product overview: <https://www.usgs.gov/3d-elevation-program/about-3dep-products-services>
- Official download/access information: <https://www.usgs.gov/the-national-map-data-delivery/gis-data-download>
- Products include 1 m DEMs, 5 m DEMs for Alaska, and seamless coarser products; source-resolution DEMs and lidar point clouds are also available.
- USGS states that 3DEP products are free of charge and without use restrictions.
- 3DEP bare-earth DEMs are a strong regional validation source where coverage and product metadata support the selected resolution. Product/work-unit metadata and quality level must be retained for each downloaded reference.

**EarthNG use:** preferred high-resolution reference candidate for U.S. fixtures, selected by actual coverage and product metadata rather than assuming uniform national 1 m coverage.

### Estonia Maa- ja Ruumiamet DTM

- Provider portal and licence reference used by the implementation: <https://geoportaal.maaamet.ee/opendata-licence>
- EarthNG already consumes a 10 m DTM via WCS. This can validate the integration and export path, but comparison against the same source used to build the candidate is not an independent accuracy test.
- For an independent check, use separately documented checkpoints or a different national survey product where available.

## Rules for choosing validation references

1. Prefer bare-earth DTM / lidar-derived terrain for checking ground shape. Mark DSM comparisons separately, especially under forests and in built-up areas.
2. Record provider, product ID/version, acquisition/processing date, horizontal CRS, vertical datum/geoid, nominal posting, documented accuracy, nodata/void policy, coverage, licence, and attribution with every fixture.
3. Reproject horizontally only with explicit CRS metadata. Resolve vertical datum differences before interpreting vertical bias; do not “correct” an unknown offset by fitting the candidate to the reference.
4. Compare at compatible spatial scales. A 30 m reference cannot certify 10 m gullies, field banks, or narrow ridges. Report reference resolution alongside each metric.
5. Keep the fixture source and the EarthNG source provenance separate. If products share upstream inputs, describe the comparison as cross-product consistency rather than independent ground truth.
6. Do not use global RMSE alone. Report elevation bias/error, slope error, profiles, and separate results for mountains, plains, coasts, river corridors, forests, and built-up areas.

## Next steps

- Extend the machine-readable inventory as the exact Terrarium upstream provenance and Estonia DTM metadata are confirmed.
- Select a small set of licensed reference windows with known product metadata before changing any generator parameters.
- Start with one region where a genuine native EarthNG country ZIP can be generated by the repository's own workflow; the lossless GeoTIFF exporter is the bridge from the pack's stored samples to the raster comparison tool.
