"""Validate provenance and geospatial metadata for independent DEM fixtures.

Raster files stay outside Git. A JSON manifest records source provenance and a
SHA-256 checksum; this tool verifies both the manifest and each local GeoTIFF.
"""
import argparse
import hashlib
import json
import math
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlparse


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _is_iso_date(value, label, allow_datetime=False):
    if not isinstance(value, str) or not value:
        raise ValueError(f"{label} must be an ISO date")
    try:
        if allow_datetime and "T" in value:
            datetime.fromisoformat(value.replace("Z", "+00:00"))
        else:
            date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"{label} must be an ISO date") from exc


def validate_manifest(manifest, catalogue):
    if not isinstance(manifest, dict) or manifest.get("schema_version") != 1:
        raise ValueError("manifest schema_version must be 1")
    if not isinstance(manifest.get("datasets"), list):
        raise ValueError("manifest datasets must be an array")
    site_ids = {site.get("id") for site in catalogue.get("sites", [])}
    seen = set()
    for index, item in enumerate(manifest["datasets"]):
        label = f"datasets[{index}]"
        if not isinstance(item, dict):
            raise ValueError(f"{label} must be an object")
        dataset_id = item.get("id")
        if not isinstance(dataset_id, str) or not dataset_id.strip() or dataset_id in seen:
            raise ValueError(f"{label}.id must be a unique non-empty string")
        seen.add(dataset_id)
        if item.get("site_id") not in site_ids:
            raise ValueError(f"{label}.site_id is not in the validation-site catalogue")
        path = item.get("path")
        if not isinstance(path, str) or not path.strip() or Path(path).is_absolute():
            raise ValueError(f"{label}.path must be a relative path")
        if ".." in Path(path).parts:
            raise ValueError(f"{label}.path must not escape the reference-data directory")
        parsed = urlparse(item.get("source_url", ""))
        if parsed.scheme != "https" or not parsed.netloc:
            raise ValueError(f"{label}.source_url must be an HTTPS URL")
        for field in ("product", "horizontal_crs", "vertical_datum", "license",
                      "surface_model", "sha256"):
            if not isinstance(item.get(field), str) or not item[field].strip():
                raise ValueError(f"{label}.{field} is required")
        if item["surface_model"] not in ("DTM", "DSM", "DEM_UNSPECIFIED"):
            raise ValueError(f"{label}.surface_model must be DTM, DSM, or DEM_UNSPECIFIED")
        digest = item["sha256"].lower()
        if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            raise ValueError(f"{label}.sha256 must be a 64-character hexadecimal digest")
        item["sha256"] = digest
        resolution = item.get("nominal_resolution_m")
        if not isinstance(resolution, (int, float)) or isinstance(resolution, bool) or not math.isfinite(resolution) or resolution <= 0:
            raise ValueError(f"{label}.nominal_resolution_m must be positive")
        accuracy = item.get("documented_vertical_accuracy_m")
        if accuracy is not None and (not isinstance(accuracy, (int, float)) or isinstance(accuracy, bool) or not math.isfinite(accuracy) or accuracy <= 0):
            raise ValueError(f"{label}.documented_vertical_accuracy_m must be null or positive")
        _is_iso_date(item.get("downloaded_at"), f"{label}.downloaded_at", allow_datetime=True)
        if item.get("acquisition_date") is not None:
            _is_iso_date(item["acquisition_date"], f"{label}.acquisition_date")
    return manifest


def _sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def inspect_dataset(item, root, site):
    try:
        import rasterio
        from rasterio.crs import CRS
        from rasterio.warp import transform_bounds
    except ImportError as exc:
        raise RuntimeError("reference checks require rasterio (pip install rasterio)") from exc

    root = Path(root).resolve()
    path = (root / item["path"]).resolve()
    if not path.is_relative_to(root):
        raise ValueError(f"{item['id']}: path resolves outside reference-data directory")
    if not path.is_file():
        raise ValueError(f"{item['id']}: raster file not found: {path}")
    actual_hash = _sha256(path)
    if actual_hash != item["sha256"]:
        raise ValueError(f"{item['id']}: SHA-256 mismatch (expected {item['sha256']}, got {actual_hash})")

    with rasterio.open(path) as ds:
        if ds.count != 1:
            raise ValueError(f"{item['id']}: expected a single-band elevation raster")
        if ds.crs is None or not ds.crs.is_projected:
            raise ValueError(f"{item['id']}: raster must use a projected CRS")
        expected_crs = CRS.from_user_input(item["horizontal_crs"])
        if ds.crs != expected_crs:
            raise ValueError(f"{item['id']}: CRS mismatch (manifest {expected_crs}, raster {ds.crs})")
        axes = ds.crs.axis_info[:2]
        if len(axes) < 2 or any(axis.unit_conversion_factor is None or
                               not math.isclose(axis.unit_conversion_factor, 1.0, rel_tol=1e-6)
                               for axis in axes):
            raise ValueError(f"{item['id']}: raster CRS axes must use metres")
        if not (math.isclose(ds.transform.b, 0.0, abs_tol=1e-10) and
                math.isclose(ds.transform.d, 0.0, abs_tol=1e-10)):
            raise ValueError(f"{item['id']}: rotated rasters are not supported")
        px, py = abs(ds.transform.a), abs(ds.transform.e)
        if px <= 0 or py <= 0 or not math.isclose(px, py, rel_tol=0.01):
            raise ValueError(f"{item['id']}: raster pixels must be square with positive spacing")
        if not math.isclose((px + py) / 2, item["nominal_resolution_m"], rel_tol=0.25):
            raise ValueError(f"{item['id']}: pixel spacing differs from nominal_resolution_m by more than 25%")
        west, south, east, north = site["bbox"]
        expected_bounds = transform_bounds("EPSG:4326", ds.crs, west, south, east, north)
        left, bottom, right, top = ds.bounds
        overlaps = left < expected_bounds[2] and right > expected_bounds[0] and bottom < expected_bounds[3] and top > expected_bounds[1]
        if not overlaps:
            raise ValueError(f"{item['id']}: raster does not overlap validation site {site['id']}")
        return {
            "id": item["id"], "site_id": item["site_id"], "path": str(path),
            "sha256": actual_hash, "crs": ds.crs.to_string(),
            "width": ds.width, "height": ds.height,
            "pixel_size_m": [px, py], "nodata": ds.nodata,
            "surface_model": item["surface_model"],
            "vertical_datum": item["vertical_datum"],
            "bounds": [left, bottom, right, top],
        }


def validate_reference_data(manifest_path, root, catalogue_path):
    manifest = load_json(manifest_path)
    catalogue = load_json(catalogue_path)
    validate_manifest(manifest, catalogue)
    sites = {site["id"]: site for site in catalogue["sites"]}
    results = [inspect_dataset(item, root, sites[item["site_id"]])
               for item in manifest["datasets"]]
    return {"schema_version": 1, "datasets_checked": len(results), "results": results}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, help="reference-data manifest JSON")
    parser.add_argument("--root", required=True, help="directory containing downloaded reference rasters")
    parser.add_argument("--catalogue", default="../research/terrain/validation-sites.json",
                        help="validation-site catalogue JSON")
    parser.add_argument("--out", help="optional JSON report path")
    args = parser.parse_args(argv)
    report = validate_reference_data(args.manifest, args.root, args.catalogue)
    output = json.dumps(report, indent=2, sort_keys=True, allow_nan=False)
    if args.out:
        Path(args.out).write_text(output + "\n", encoding="utf-8")
    print(output)
    return report


if __name__ == "__main__":
    main()
