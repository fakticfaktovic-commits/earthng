# Phase 0 — terrain pipeline audit (initial source review)

Status: source review only. No generator behavior changed and no game-side visual validation has been performed in this audit.

## 1. Data path traced

1. `earthng/fast_dem.py` audits/downloads Terrarium zoom-12 PNG tiles. The stored RGB encodes elevation in 1/256 m increments. `mend_seams()` repairs extreme pixel discontinuities (>1000 m from a lower median sampled on a ring six pixels away), with a maximum changed-pixel guard. Its tests cover a documented Black Sea stripe, tile-edge stripe, steep real terrain, noisy sea tiles, and encoding round-trip.
2. `earthng/est_dem.py` obtains Estonia's Maa- ja Ruumiamet 10 m bare-earth DTM through WCS, checks EPSG:3301, reprojects it into Terrarium tile grids, and feathers the local data near coverage boundaries. It preserves original Terrarium tiles and also burns refined zoom-13 children. This is a geographically limited higher-resolution source, not a global replacement.
3. `earthng/fast_sources.py` samples the cached Terrarium grid in geographic/Web-Mercator pixel coordinates with bilinear interpolation. Zoom 13 falls back to bilinear upsampling of zoom 12 where no refined tile exists. The optional road sampling filter is a separate five-tap operation.
4. `earthng/build_country.py` wraps the source in `Despiked`: each requested point is compared with the median of a 5x5 neighbourhood whose offsets are spaced 25 m apart. If the centre differs by more than 40 m, it is replaced by the median. Exported terrain grids use 25 m spacing by default and 10 m when the source is zoom 13. Coastline processing then applies `_flood()` to the sampled grid.
5. The country pack stores elevation grids, not finished terrain meshes. `mod/lua/ge/extensions/e2r/generator.lua` constructs the runtime geometry and has separate tuning for measured fine DEMs (grid <=12.5 m) and the ordinary 25 m grid.
6. `mod/lua/ge/extensions/e2r/terrain.lua` adds deterministic world-anchored surface texture and procedural forms. The Python twin is in `terrainlab/lab/synth.py`; the profile/knowledge and cross-language checks are in `terrainlab/lab/terrain.py` and `earthng/tests/test_terrain.py`.
7. `terrainlab/lab/erode.py` derives local drainage receivers from a smoothed base plus small deterministic perturbations, accumulates contributing area, and incises bounded channels. The module documentation explicitly treats these as small missing details, not as reconstruction of major catchments.

## 2. Current effective resolution and coverage

| Stage/source | Nominal sampling | Important limitation |
|---|---:|---|
| Terrarium z12 | 256 px per Web-Mercator tile; ground spacing varies with latitude | Source is not a uniform ground-metre grid; actual detail/accuracy is source-dependent |
| Estonia DTM | 10 m source DTM | Local coverage only; reprojected into the tile grid and feathered at edges |
| Country export | 25 m grid normally; 10 m grid for zoom-13 source | Fixed grid can oversample coarse source in some regions and discard detail in finer source regions |
| Runtime mesh | Generated from exported grid plus procedural detail | Procedural detail cannot recover unknown geographic features absent from source measurements |

At latitude 0, one z12 pixel is about 38.2 ground metres; at 50 degrees it is about 24.6 m; at 59 degrees it is about 19.7 m (Web-Mercator ground resolution, before reprojection and resampling). Therefore a nominal 25 m export grid is not equivalent to a 25 m measured DEM everywhere. The 10 m export path is currently selected by the presence of zoom-13 data, which the inspected implementation documents for Estonia.

Vertical accuracy cannot be responsibly stated from the inspected code alone. Terrarium's encoding precision (1/256 m) is not its measurement accuracy. The repository code needs a source-by-source provenance/accuracy inventory, including product/version, vertical datum, acquisition method, and documented accuracy.

## 3. Evidence-backed risks to investigate

### A. Global source-data ceiling (highest priority)
The general path is Terrarium z12, while the only explicit bare-earth 10 m DTM path found in this review is Estonia. In regions where the source grid is roughly 20–40 m on the ground, the exported 25 m lattice cannot reveal sub-source-scale ridges, gullies, banks, field microtopography, or small terrain breaks. Interpolation and procedural noise do not restore their true locations or shapes.

### B. Despiking may classify narrow real landforms as outliers
`Despiked` uses a 5x5 median neighbourhood at 25 m spacing (about a 100 m-wide footprint between outer samples) and replaces a centre sample when it differs by >40 m. This is effective against documented isolated DEM artefacts, but the rule is not feature-aware. Narrow cliffs, sharp ridges, quarry faces, embankments, and other legitimate abrupt forms could meet the same condition. This is a risk to test, not a claim that a specific real feature is currently damaged.

### C. Resampling and export lattice need scale-aware validation
Terrarium is a Web-Mercator raster; ground resolution varies with latitude. The exporter uses fixed 25 m or 10 m local grids. We need tests that compare the source raster, reprojected samples, exported grid, and runtime interpolation at representative latitudes and terrain frequencies. Otherwise oversampling may look like added resolution, while downsampling may smooth real features.

### D. Procedural detail is plausible texture, not geographic reconstruction
The terrain lab calibrates octave amplitudes and the Lua runtime adds deterministic noise/forms. Its own documentation says sparse forms such as ditches, field borders, and embankments should come from mapped features, not noise. The erosion code synthesizes small drainage cuts from local flow accumulation. These methods can improve visual surface character, but without independent reference comparison they cannot establish that the generated small-scale forms occur at the correct real-world positions.

### E. Hydrology validation is not yet demonstrated by the inspected tests
The reviewed terrain test file strongly checks Python/Lua parity, deterministic noise, bounded amplitude, continuity, and profile/library consistency. The DEM seam tests check known pathological raster patterns. Those are valuable implementation tests, but the inspected tests do not demonstrate elevation-profile agreement against independent ground truth, catchment/river alignment, coastline accuracy, or false-channel rates across varied biomes.

### F. Coastline conditioning needs reference checks
`build_country.py` applies a coastline-aware flood/conditioning step to the exported terrain grid. This should be tested against real tidal flats, cliffs, estuaries, deltas, inland lakes, and islands so a repair intended to avoid water/terrain inconsistencies does not flatten valid coastal relief.

## 4. What is already well-founded

- Terrarium seam repair has explicit pathological examples and safeguards rather than indiscriminate smoothing.
- Estonia's DTM path preserves source originals and feathers at coverage edges.
- Terrain detail is deterministic in world coordinates, helping adjacent tiles agree.
- Python/Lua terrain implementations have parity tests.
- Procedural erosion is bounded and documented as local detail, not a replacement for major river valleys.

These are sound engineering foundations, but none substitutes for geographic validation against independent reference data.

## 5. Required Phase 0 follow-up

1. Build a machine-readable DEM source inventory: provider, product, acquisition date/version, horizontal CRS, vertical datum, nominal spacing, documented vertical accuracy, coverage, void policy, licence, and precedence. An initial provider/source assessment is now documented in [dem-source-inventory.md](dem-source-inventory.md); unknown Terrarium provenance and product-level metadata remain explicitly unresolved.
2. Trace the exact reprojection/resampling settings in `est_dem.py` and all DEM preparation callers, including how `GRID`/`GRID_FINE` are chosen for each exported region.
3. Add fixtures at low, middle, and high latitudes, plus known mountain, plain, river, coast, quarry/cliff, and forest locations. Retain source raster windows and metadata.
4. Measure source-to-export height residuals, slope/aspect changes, profile error, edge discontinuities, and frequency loss. Do not use visual noise as a substitute metric.
5. Create paired tests for `Despiked`: known synthetic artefact patterns and protected legitimate sharp landforms. Consider a feature-aware, confidence-based repair only if the fixtures show false positives.
6. Compare the generated drainage and coastline against independent hydrography/shoreline references before tuning incision or flood parameters.

## 6. Proposed order for first code changes

1. Add diagnostics and reference fixtures without changing generated terrain.
2. Fix any confirmed source metadata, datum, reprojection, or export-grid mismatch.
3. Make despiking confidence/feature-aware only if tests prove it removes real features.
4. Add higher-resolution measured DEM sources region by region where licensing and coverage permit.
5. Tune procedural texture and microforms only after the measured base surface is trustworthy.

## 7. Audit conclusion

The largest structural limitation identified so far is not a missing noise algorithm: it is the uneven spatial resolution and coverage of measured elevation data, followed by a fixed export lattice and a broad median-based despike rule that has not yet been validated against protected sharp landforms. The next safe step is a provenance/resolution inventory and reference fixtures. No global terrain parameter should be changed on the basis of source inspection alone.

## 8. First read-only quality diagnostic

Added `earthng/terrain_quality.py` and `earthng/tests/test_terrain_quality.py` on the roadmap branch.

The tool compares two single-band GeoTIFF elevation rasters:
- `--reference`: independent, higher-confidence elevation reference;
- `--candidate`: an EarthNG-exported elevation raster.

The candidate is bilinearly reprojected onto the reference grid. It reports overlap, vertical bias, MAE, RMSE, 95th/99th percentile and maximum absolute elevation error, slope-angle error, and errors grouped by reference elevation band. It rejects missing CRS, non-metre/non-projected grids, rotated reference grids, and insufficient overlap. It never writes to either input raster.

Example (from the `earthng` directory):

```powershell
python terrain_quality.py --reference reference.tif --candidate earthng-export.tif --out terrain-report.json
```

The existing `requirements-dev.txt` already installs Rasterio. Tests cover identical surfaces, a constant vertical datum offset, nodata overlap, insufficient overlap, and GeoTIFF alignment.

**Important limitation:** country ZIPs contain custom elevation-grid blocks, not GeoTIFFs. The lossless adapter is now documented in section 9. Until a real pack is produced and compared with an appropriately documented independent reference, the diagnostic and synthetic fixtures do not establish real-world terrain accuracy.


## 9. Lossless country-pack GeoTIFF export

Added `earthng/export_country_dem.py` and `earthng/tests/test_export_country_dem.py`.

The exporter reads the country and region manifests, decodes EGB2 or EGB3 terrain blocks through the canonical `country_format` decoder, and reconstructs each region's projected grid using its stored UTM CRS and frame origin. It:
- preserves the stored decimetre elevations as metres without resampling;
- uses the cell indices, cell size, and grid dimensions to reconstruct sample spacing;
- flips the south-to-north stored rows into north-up GeoTIFF row order;
- writes a point-sampled GeoTIFF with pixel centres aligned to the original grid nodes;
- checks shared cell edges and keeps uncovered cells as nodata;
- writes one raster per region, because regions can have different UTM frames or resolutions.

Usage (from the repository root):

```powershell
python earthng/export_country_dem.py country.zip --out out/terrain-reference
```

Unit tests exercise both EGB2 and EGB3 decoding and assert exact recovered grid values. A GeoTIFF export test also checks CRS, north-up row order, nodata, point-sample pixel-centre coordinates, and exact recovered values. These are format/geometry tests only; a real country ZIP and independent elevation reference are still needed to measure geographic accuracy. Section-only ZIPs are not yet supported. CI has not reported a run for the latest commit, so these tests are not claimed as passed.


## 10. Global validation-site catalogue

Added `research/terrain/validation-sites.json` with 12 candidate WGS84 windows spanning:
- high mountains and plateaus (Alps, Himalaya, Andes, Rockies);
- low-relief plains and agricultural terrain (Great Plains);
- dense forest and lowland floodplain (Amazon);
- dunes (Sahara);
- engineered lowland coast and fjord coast (Netherlands, Norway);
- river delta and wetlands (Mississippi);
- forest/lakes and urban hills (Estonia, Vilnius).

Each fixture records a bounding box, nominal comparison scale, target landforms, candidate reference products, validation checks, and caveats where DSM/DTM differences, water levels, or vertical datums can invalidate a naive pixelwise score. These are candidate windows for reproducible sampling, not yet downloaded reference datasets and not claims of verified EarthNG errors.

A structural test in `earthng/tests/test_terrain_validation_sites.py` checks unique IDs, valid WGS84 bounds, positive comparison scales, and explicit caveats for surface-sensitive sites.

### Reference selection constraints

- Copernicus GLO-30 is globally available at 30 m but is a DSM; use it for broad landform/slope consistency and explicitly flag vegetation/building influence.
- USGS 3DEP provides bare-earth DEM products at multiple resolutions in the United States; choose the actual available product and preserve its work-unit/product metadata.
- National lidar/DTM products are preferred for local ground-truth-like comparisons only after confirming coverage, vertical datum, acquisition date, accuracy metadata, and licence.
- Estonia is an integration/regression fixture, not an independent accuracy fixture, because EarthNG already consumes the Estonian 10 m DTM.

The catalogue is a sampling plan. The next implementation step is a repeatable reference acquisition/import manifest and aligned raster fixtures; no source DEM has yet been downloaded by this change.

## 11. Reference raster intake and provenance checks

Added `earthng/terrain_reference.py` and `earthng/tests/test_terrain_reference.py` to make reference-data intake reproducible without committing large raster files. Start from `research/terrain/reference-data.example.json`, copy it to a local manifest, and add one record per independently acquired raster. Each record requires a validation-site ID, relative file path, HTTPS source URL, product, acquisition date (or explicit null), download timestamp, DTM/DSM classification, horizontal CRS, vertical datum, nominal ground resolution, licence, and SHA-256. Documented vertical accuracy is optional and must remain null when the provider does not publish a defensible value.

The validator rejects paths escaping the supplied data directory, unknown site IDs, malformed provenance/checksum fields, checksum mismatches, multi-band or non-projected rasters, CRS disagreement, non-metre/non-square pixel grids, implausible nominal-resolution mismatch, and rasters that do not overlap their declared site. It emits a JSON audit report. It does not silently reproject, resample, infer a vertical datum, or treat DSM as bare-earth truth. Large source rasters remain local and should not be committed.

Example (from the `earthng` directory):

```powershell
python terrain_reference.py --manifest ../research/terrain/reference-data.local.json --root ../research/terrain/reference-data --catalogue ../research/terrain/validation-sites.json
```

A successful intake check establishes file integrity and metadata consistency only; it does not establish elevation accuracy. Once verified rasters exist, use `terrain_quality.py` for explicitly aligned comparisons and retain the reference provenance with each report. No reference raster has been acquired or scored by this change.

## 12. USGS 3DEP reference discovery

Added `earthng/terrain_usgs_3dep.py` and `earthng/tests/test_terrain_usgs_3dep.py`. The discovery command reads the validation-site catalogue, asks the official TNM Access API for available 1/3 arc-second DEM dataset names, then queries GeoTIFF products intersecting the selected AOI with pagination and duplicate suppression. It writes provider titles, product IDs, dates, download links, and metadata links to a local discovery JSON report.

Example (from the `earthng` directory):

```powershell
python terrain_usgs_3dep.py --site rockies_forest_mountains --out ../research/terrain/usgs-3dep-discovery.json
```

This step intentionally does not download or transform rasters. Before accepting a product, inspect its provider metadata for source lineage, acquisition date, horizontal and vertical reference systems, units, and documented accuracy. 3DEP products may combine source projects; do not assume vertical datum or accuracy solely from the nominal resolution. The output is a discovery record, not yet a validated reference-data manifest entry.
