"""Compare an exported terrain raster with an independent elevation reference.

The comparison is read-only. The candidate is reprojected onto the reference grid
before metrics are calculated, so the two GeoTIFFs need not have identical grids.
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np


def _open_pair(reference_path, candidate_path):
    try:
        import rasterio
        from rasterio.warp import reproject, Resampling
    except ImportError as exc:
        raise RuntimeError("terrain quality checks require rasterio (pip install rasterio)") from exc

    with rasterio.open(reference_path) as reference, rasterio.open(candidate_path) as candidate:
        if reference.crs is None or candidate.crs is None:
            raise ValueError("both rasters must declare a CRS")
        if not reference.crs.is_projected or not candidate.crs.is_projected:
            raise ValueError("rasters must use a projected CRS with linear units")
        for ds, label in ((reference, "reference"), (candidate, "candidate")):
            units = [axis.unit_conversion_factor for axis in ds.crs.axis_info[:2]]
            if len(units) < 2 or any(u is None or not math.isclose(u, 1.0, rel_tol=1e-6) for u in units):
                raise ValueError(f"{label} CRS must use metres")
        transform = reference.transform
        if not (math.isclose(transform.b, 0.0, abs_tol=1e-10)
                and math.isclose(transform.d, 0.0, abs_tol=1e-10)):
            raise ValueError("reference raster must be north-up (no rotation)")
        dx, dy = abs(transform.a), abs(transform.e)
        if dx <= 0 or dy <= 0:
            raise ValueError("reference raster has invalid pixel dimensions")

        ref = reference.read(1, masked=True).astype("float64").filled(np.nan)
        aligned = np.full(ref.shape, np.nan, dtype=np.float64)
        reproject(
            source=rasterio.band(candidate, 1),
            destination=aligned,
            src_transform=candidate.transform,
            src_crs=candidate.crs,
            src_nodata=candidate.nodata,
            dst_transform=reference.transform,
            dst_crs=reference.crs,
            dst_nodata=np.nan,
            resampling=Resampling.bilinear,
            init_dest_nodata=True,
        )
        return ref, aligned, dx, dy, reference.crs.to_string()


def _slope(height, dx, dy):
    """Slope angle in degrees; invalid pixels are excluded by the caller."""
    gy, gx = np.gradient(height, dy, dx)
    return np.degrees(np.arctan(np.hypot(gx, gy)))


def compare_arrays(reference, candidate, dx, dy, crs="unknown"):
    reference = np.asarray(reference, dtype=np.float64)
    candidate = np.asarray(candidate, dtype=np.float64)
    if reference.ndim != 2 or candidate.shape != reference.shape:
        raise ValueError("reference and candidate must be equally shaped 2-D arrays")
    if min(reference.shape) < 3:
        raise ValueError("rasters must be at least 3 by 3 pixels for slope metrics")
    if dx <= 0 or dy <= 0 or not math.isfinite(dx + dy):
        raise ValueError("pixel spacing must be finite and positive")

    valid = np.isfinite(reference) & np.isfinite(candidate)
    count = int(valid.sum())
    if count < 9:
        raise ValueError(f"only {count} overlapping valid pixels; at least 9 are required")

    delta = candidate[valid] - reference[valid]
    abs_delta = np.abs(delta)
    ref_valid = reference[valid]
    rmse = float(np.sqrt(np.mean(delta ** 2)))

    # Slope comparison requires valid centre pixels and their four cardinal
    # neighbours, avoiding gradients across nodata holes or raster edges.
    valid3 = valid.copy()
    valid3[[0, -1], :] = False
    valid3[:, [0, -1]] = False
    for oy, ox in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        shifted = np.zeros_like(valid)
        shifted[max(0, oy):valid.shape[0] + min(0, oy),
                max(0, ox):valid.shape[1] + min(0, ox)] = valid[
                    max(0, -oy):valid.shape[0] - max(0, oy),
                    max(0, -ox):valid.shape[1] - max(0, ox)]
        valid3 &= shifted

    safe_ref = np.where(np.isfinite(reference), reference, 0.0)
    safe_cand = np.where(np.isfinite(candidate), candidate, 0.0)
    slope_ref, slope_cand = _slope(safe_ref, dx, dy), _slope(safe_cand, dx, dy)
    slope_delta = np.abs(slope_cand[valid3] - slope_ref[valid3])
    slope_rmse = float(np.sqrt(np.mean((slope_cand[valid3] - slope_ref[valid3]) ** 2))) if slope_delta.size else None

    # Residuals are grouped into broad elevation bands for identifying systematic
    # vertical offsets that a single global score can hide.
    bands = []
    for label, mask in (
        ("below_0m", ref_valid < 0),
        ("0_to_200m", (ref_valid >= 0) & (ref_valid < 200)),
        ("200_to_1000m", (ref_valid >= 200) & (ref_valid < 1000)),
        ("1000m_and_above", ref_valid >= 1000),
    ):
        if mask.any():
            d = delta[mask]
            bands.append({
                "band": label, "pixels": int(mask.sum()),
                "bias_m": float(np.mean(d)),
                "mae_m": float(np.mean(np.abs(d))),
                "rmse_m": float(np.sqrt(np.mean(d ** 2))),
            })

    return {
        "crs": crs,
        "grid": {"rows": int(reference.shape[0]), "columns": int(reference.shape[1]),
                 "pixel_x_m": float(dx), "pixel_y_m": float(dy)},
        "overlap": {"valid_pixels": count, "valid_fraction": float(count / reference.size)},
        "elevation_error_m": {
            "bias": float(np.mean(delta)),
            "mae": float(np.mean(abs_delta)),
            "rmse": rmse,
            "p95_absolute": float(np.percentile(abs_delta, 95)),
            "p99_absolute": float(np.percentile(abs_delta, 99)),
            "maximum_absolute": float(np.max(abs_delta)),
        },
        "slope_error_degrees": {
            "valid_pixels": int(slope_delta.size),
            "mae": float(np.mean(slope_delta)) if slope_delta.size else None,
            "rmse": slope_rmse,
            "p95_absolute": float(np.percentile(slope_delta, 95)) if slope_delta.size else None,
        },
        "elevation_bands": bands,
    }


def compare_files(reference_path, candidate_path):
    reference, candidate, dx, dy, crs = _open_pair(reference_path, candidate_path)
    return compare_arrays(reference, candidate, dx, dy, crs)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", required=True, help="independent reference GeoTIFF")
    parser.add_argument("--candidate", required=True, help="EarthNG exported elevation GeoTIFF")
    parser.add_argument("--out", help="write JSON report to this path (also prints it)")
    args = parser.parse_args(argv)
    report = compare_files(args.reference, args.candidate)
    report["inputs"] = {"reference": str(Path(args.reference)), "candidate": str(Path(args.candidate))}
    output = json.dumps(report, indent=2, sort_keys=True, allow_nan=False)
    if args.out:
        Path(args.out).write_text(output + "\n", encoding="utf8")
    print(output)
    return report


if __name__ == "__main__":
    main()
