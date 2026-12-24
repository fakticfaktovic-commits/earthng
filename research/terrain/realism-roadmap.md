# EarthNG terrain realism roadmap

## Goal
Improve geographic and visual fidelity across all terrain types while preserving measured geography, coordinate consistency, streaming seams, and road alignment. This is a fidelity project, not a generation-speed project.

## Working principles
1. Preserve source DEM macro landforms; do not invent mountains, valleys, rivers, or coastlines.
2. Prefer higher-quality measured elevation data where available; record source, resolution, vertical datum, coverage, and licence.
3. Treat procedural detail as a bounded residual for scales missing from source data, not a replacement for measured terrain.
4. Keep Python, Lua, and Rust implementations consistent where they share terrain logic.
5. Make small, reversible changes with tests and before/after reference locations.
6. Protect tile continuity and road, bridge, water, and building relationships.

## Phases

### 0. Baseline and audit
- Trace the full elevation pipeline from source acquisition through patching, resampling, terrain grids, mesh generation, and runtime streaming.
- Inventory elevation sources by coverage, native resolution, vertical datum, void handling, and licence.
- Identify smoothing, despiking, interpolation, quantization, synthetic relief, erosion, and edge blending stages.
- Select reference areas for mountains, hills, plains, forests, farmland, rivers, lakes, coasts, deserts, and urban terrain.
- Capture baseline terrain statistics and screenshots/height profiles where available.
Exit: documented pipeline, data limitations, reproducible fixtures, and prioritized defect list.

### 1. Elevation data quality
- Validate DEMs for voids, spikes, seams, datum mismatches, and suspicious zero/flat regions.
- Add source-aware quality metadata and explicit precedence for overlapping datasets.
- Improve reprojection/resampling without silently smoothing real features.
- Feather dataset boundaries with terrain-aware checks; detect vertical offsets before blending.
Exit: no unexplained elevation discontinuities in fixtures; all transformations traceable.

### 2. Macro landform fidelity
- Preserve mountain ridges, peaks, cirques, saddles, escarpments, foothills, and valley profiles.
- Preserve rolling relief, plains, plateaus, basins, and subtle regional gradients.
- Check vertical exaggeration, projection distortion, grid spacing, and terrain sampling.
- Do not add large-scale procedural noise to measured topography.
Exit: profiles and shaded-relief comparisons stay close to reference elevation data across landform classes.

### 3. Hydrology and drainage
- Validate river valleys, tributaries, watersheds, lakes, wetlands, deltas, and floodplains.
- Ensure drainage detail follows plausible flow paths and does not create false channels or reverse slopes.
- Keep water surfaces, shorelines, river banks, and terrain elevations mutually consistent.
Exit: no obvious false drainage, water-terrain gaps, or implausible channel cuts in reference areas.

### 4. Coastlines and inland water
- Improve sea-level transitions, beaches, dunes, cliffs, tidal flats, estuaries, islands, and lake shores.
- Preserve real coastal geometry; avoid arbitrary flattening or terracing.
- Validate sea-level datum and bathymetry/elevation transitions where data exists.
Exit: representative coast and lake profiles have continuous, plausible transitions without losing mapped landforms.

### 5. Land-cover-specific surface detail
- Calibrate microrelief for forests, grasslands, scrub, wetlands, bare rock, sand, dunes, fields, and managed land.
- Separate measured features from procedural texture; use land-cover, climate, and slope context only where evidence supports it.
- Avoid uniform noise, repeated patterns, and detail that looks artificial at driving distance.
Exit: each land-cover class has bounded, testable detail with no visible tiling or implausible displacement.

### 6. Human-modified terrain and infrastructure
- Validate cut/fill slopes, embankments, quarries, mines, terraces, field boundaries, and urban ground.
- Preserve road profiles and alignment; ensure detail does not lift roads, bury structures, or break bridge approaches.
- Prefer mapped features and high-resolution data over guesses.
Exit: roads, bridges, buildings, and engineered landforms remain coherent with the ground.

### 7. Tile boundaries and multi-resolution consistency
- Test seams across source tiles, country packs, streaming cells, DEM resolutions, and zoom levels.
- Ensure world-anchored detail is deterministic and continuous across boundaries.
- Check coarse/fine transitions for popping, steps, and drainage changes.
Exit: automated edge/profile tests pass for adjacent tiles and resolution transitions.

### 8. Validation, tuning, and release
- Run Python/Lua/Rust parity tests and all existing suites.
- Compare terrain against independent elevation references and real-world imagery.
- Test representative areas in BeamNG.drive; record defects with coordinates and reproducible settings.
- Ship isolated pull requests with documented data provenance and rollback paths.
Exit: automated checks pass, reference areas are reviewed, and each change has a measurable before/after result.

## Initial repository findings
The repository already contains Terrarium DEM acquisition and seam repair in earthng/fast_dem.py; Estonia 10 m DTM/LiDAR burn-in in earthng/est_dem.py; DEM patch support in earthng/dem_patch.py and runtime mod/lua/ge/extensions/e2r/demfix.lua; terrain detail and drainage in terrainlab/lab/terrain.py, terrainlab/lab/synth.py, and terrainlab/lab/erode.py; runtime detail in mod/lua/ge/extensions/e2r/terrain.lua; and parity tests in earthng/tests/test_terrain.py.

These are observations from source inspection, not proof of output quality. The next task is to trace the complete DEM-to-runtime path and audit existing algorithms and fixtures before changing terrain behavior.

## First implementation task
Complete Phase 0 as a code-level audit:
1. Trace DEM pixels through every transformation to the final terrain mesh.
2. Document effective spatial resolution and vertical accuracy by source and region.
3. Inspect DEM and terrain tests, identify missing coverage, and add reference fixtures.
4. Produce a ranked defect list with evidence and propose the smallest safe first correction.

No broad terrain parameter changes should be made until this audit is complete.