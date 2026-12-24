"""Lossless extraction of EarthNG country terrain grids to GeoTIFF.

The output preserves the stored decimetre elevations. It does not resample or smooth.
Each region is exported separately because regions may use different projected UTM frames.
"""
import argparse
import json
import math
from pathlib import Path
import zipfile

import numpy as np

import country_format as binary


def _json_member(archive, path):
    try:
        return json.loads(archive.read(path).decode("utf-8"))
    except (KeyError, UnicodeDecodeError, ValueError) as exc:
        raise ValueError(f"invalid or missing JSON member {path}: {exc}") from exc


def _region_root(country_root, descriptor):
    manifest = descriptor.get("manifest")
    if not isinstance(manifest, str) or not manifest.startswith("/"):
        raise ValueError(f"region {descriptor.get('id')}: invalid manifest path")
    path = manifest.lstrip("/")
    suffix = "/manifest.json"
    if not path.endswith(suffix):
        raise ValueError(f"region {descriptor.get('id')}: unexpected manifest path")
    return path[:-len(suffix)], path


def read_region(archive, country_root, descriptor):
    """Return region manifest and cell grids keyed by (i,j), without interpolation."""
    root, manifest_path = _region_root(country_root, descriptor)
    meta = _json_member(archive, manifest_path)
    frame = meta.get("frame") or {}
    crs, origin = frame.get("crs"), frame.get("origin")
    if not isinstance(crs, str) or not crs or not isinstance(origin, list) or len(origin) != 2:
        raise ValueError(f"{meta.get('id')}: missing projected frame metadata")
    if not crs.upper().startswith("EPSG:"):
        raise ValueError(f"{meta.get('id')}: unsupported CRS {crs!r}")
    if not all(isinstance(v, (int, float)) and math.isfinite(v) for v in origin):
        raise ValueError(f"{meta.get('id')}: invalid frame origin")
    cell_size = meta.get("cellSize")
    block_cells = meta.get("blockCells")
    if not isinstance(cell_size, (int, float)) or cell_size <= 0 or not isinstance(block_cells, int):
        raise ValueError(f"{meta.get('id')}: invalid cell/block dimensions")
    grids = {}
    for block_key, block_meta in meta.get("blocks", {}).items():
        try:
            bi, bj = (int(v) for v in block_key.split("_"))
            data = archive.read(block_meta["path"].lstrip("/"))
            ranges = binary.decode_block(data)
            expected_mask = block_meta.get("mask")
            if expected_mask is not None and binary.mask(sorted(ranges)) != expected_mask:
                raise ValueError(f"{meta['id']}/{block_key}: block mask mismatch")
            for slot, (start, end) in ranges.items():
                i = bi * block_cells + slot % block_cells
                j = bj * block_cells + slot // block_cells
                rect = [i * cell_size, j * cell_size, (i + 1) * cell_size, (j + 1) * cell_size]
                cell = binary.decode_cell(data, rect[:2], rect, start, end)
                terrain = cell["terrain"]
                nx, ny = terrain["nx"], terrain["ny"]
                heights = np.asarray(terrain["heights"], dtype=np.float64).reshape(ny, nx)
                if nx < 2 or ny < 2 or not np.isfinite(heights).all():
                    raise ValueError(f"{meta['id']}/{i}_{j}: invalid terrain grid")
                step_x, step_y = cell_size / (nx - 1), cell_size / (ny - 1)
                if not math.isclose(step_x, step_y, rel_tol=0, abs_tol=1e-8):
                    raise ValueError(f"{meta['id']}/{i}_{j}: non-square grid spacing")
                grids[(i, j)] = (heights, step_x)
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"cannot decode region {meta.get('id')} block {block_key}: {exc}") from exc
    return meta, grids


def export_country_zip(pack, out_dir):
    try:
        import rasterio
        from rasterio.transform import from_origin
    except ImportError as exc:
        raise RuntimeError("GeoTIFF export requires rasterio: pip install rasterio") from exc
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    outputs = []
    with zipfile.ZipFile(pack) as archive:
        candidates = [n for n in archive.namelist()
                      if n.startswith("earthng/countries/") and n.endswith("/manifest.json")
                      and "/regions/" not in n and "/sections/" not in n]
        if len(candidates) != 1:
            raise ValueError("ZIP must contain exactly one country manifest")
        country = _json_member(archive, candidates[0])
        if country.get("kind") != "earthng-country":
            raise ValueError("not an EarthNG country ZIP")
        country_root = candidates[0].rsplit("/", 1)[0]
        for descriptor in country.get("regions", []):
            meta, grids = read_region(archive, country_root, descriptor)
            if not grids:
                continue
            steps = {round(step, 8) for _, step in grids.values()}
            if len(steps) != 1:
                raise ValueError(f"{meta['id']}: mixed grid resolutions; export regions separately")
            step = next(iter(steps))
            min_i, max_i = min(i for i, _ in grids), max(i for i, _ in grids)
            min_j, max_j = min(j for _, j in grids), max(j for _, j in grids)
            n = round(meta["cellSize"] / step)
            width, height = (max_i - min_i + 1) * n + 1, (max_j - min_j + 1) * n + 1
            mosaic = np.full((height, width), np.nan, dtype=np.float32)
            occupied = np.zeros((height, width), dtype=bool)
            for (i, j), (grid, grid_step) in grids.items():
                x, y = (i - min_i) * n, (j - min_j) * n
                target = np.s_[y:y+n+1, x:x+n+1]
                incoming = grid[::-1, :].astype(np.float32)
                overlap = occupied[target]
                if overlap.any() and not np.allclose(mosaic[target][overlap], incoming[overlap], atol=0.11, rtol=0):
                    raise ValueError(f"{meta['id']}: adjacent cells disagree on shared edge at {i}_{j}")
                view = mosaic[target]
                view[~overlap] = incoming[~overlap]
                occupied[target] = True
            crs = meta["frame"]["crs"]
            ox, oy = meta["frame"]["origin"]
            x_left = ox + min_i * meta["cellSize"] - step / 2
            y_top = oy + (max_j + 1) * meta["cellSize"] + step / 2
            path = out_dir / f"{meta['id']}_terrain.tif"
            with rasterio.open(path, "w", driver="GTiff", width=width, height=height, count=1,
                               dtype="float32", crs=crs, transform=from_origin(x_left, y_top, step, step),
                               nodata=np.nan, compress="deflate", predictor=3) as dst:
                dst.write(mosaic, 1)
                dst.update_tags(AREA_OR_POINT="Point", elevation_encoding="decimetres in source; exported metres",
                                source_format=meta.get("sourceFormat", "unknown"),
                                region_id=meta["id"], source_id=meta.get("sourceId", "unknown"))
            outputs.append(path)
    return outputs


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pack", type=Path, help="EarthNG country ZIP")
    parser.add_argument("--out", type=Path, required=True, help="output directory")
    args = parser.parse_args(argv)
    for path in export_country_zip(args.pack, args.out):
        print(path)


if __name__ == "__main__":
    main()
