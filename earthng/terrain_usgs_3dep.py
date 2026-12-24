"""Discover USGS 3DEP DEM tiles for a validation-site AOI via TNM Access.

This tool only discovers and records provider metadata. It does not download,
reproject, or certify a raster; vertical datum and product lineage must be
checked from each returned metadata URL before adding a reference manifest row.
"""
import argparse
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API = "https://tnmaccess.nationalmap.gov/api/v1"
USER_AGENT = "EarthNG-terrain-validation/1.0"


def _get_json(url, timeout=30):
    request = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def discover_datasets(timeout=30):
    payload = _get_json(API + "/datasets?outputFormat=JSON", timeout=timeout)
    items = payload if isinstance(payload, list) else payload.get("items", payload.get("datasets", []))
    names = []
    for item in items:
        if isinstance(item, str):
            name = item
        elif isinstance(item, dict):
            name = item.get("name") or item.get("datasetName") or item.get("title")
        else:
            name = None
        if name and "dem" in name.lower() and ("1/3" in name.lower() or "one third" in name.lower()):
            names.append(name)
    return sorted(set(names))


def discover_products(bbox, datasets, page_size=100, max_pages=20, timeout=30):
    if len(bbox) != 4:
        raise ValueError("bbox must contain west,south,east,north")
    west, south, east, north = [float(v) for v in bbox]
    if not (-180 <= west < east <= 180 and -90 <= south < north <= 90):
        raise ValueError("bbox must be a valid WGS84 bounding box")
    if not datasets:
        raise ValueError("at least one dataset name is required")
    if not 1 <= page_size <= 1000 or not 1 <= max_pages <= 100:
        raise ValueError("page_size must be 1..1000 and max_pages 1..100")

    results = []
    seen = set()
    for dataset in datasets:
        offset = 0
        for _ in range(max_pages):
            params = {
                "bbox": f"{west},{south},{east},{north}",
                "datasets": dataset,
                "prodFormats": "GeoTIFF",
                "max": page_size,
                "offset": offset,
                "outputFormat": "JSON",
            }
            payload = _get_json(API + "/products?" + urlencode(params), timeout=timeout)
            items = payload.get("items", [])
            for item in items:
                if not isinstance(item, dict):
                    continue
                url = item.get("downloadURL") or item.get("downloadUrl")
                key = item.get("sourceId") or url or item.get("title")
                if key and key not in seen:
                    seen.add(key)
                    results.append({
                        "title": item.get("title"),
                        "dataset": item.get("dataset") or dataset,
                        "source_id": item.get("sourceId"),
                        "publication_date": item.get("publicationDate"),
                        "last_updated": item.get("lastUpdated"),
                        "download_url": url,
                        "metadata_url": item.get("metaUrl"),
                        "vendor_metadata_url": item.get("vendorMetaUrl"),
                        "format": item.get("format"),
                        "size_bytes": item.get("sizeInBytes") or item.get("size"),
                        "bbox": item.get("boundingBox") or item.get("extent"),
                    })
            total = int(payload.get("total", len(items)))
            offset += len(items)
            if not items or offset >= total or len(items) < page_size:
                break
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalogue", default="../research/terrain/validation-sites.json")
    parser.add_argument("--site", default="rockies_forest_mountains")
    parser.add_argument("--out", default="../research/terrain/usgs-3dep-discovery.json")
    parser.add_argument("--page-size", type=int, default=100)
    parser.add_argument("--max-pages", type=int, default=20)
    parser.add_argument("--timeout", type=int, default=30)
    args = parser.parse_args(argv)

    catalogue = json.loads(Path(args.catalogue).read_text(encoding="utf-8"))
    sites = {site["id"]: site for site in catalogue["sites"]}
    if args.site not in sites:
        parser.error(f"unknown validation site: {args.site}")
    site = sites[args.site]
    datasets = discover_datasets(timeout=args.timeout)
    if not datasets:
        raise RuntimeError("TNM Access returned no 1/3 arc-second DEM dataset names")
    products = discover_products(site["bbox"], datasets, args.page_size,
                                 args.max_pages, args.timeout)
    report = {
        "schema_version": 1,
        "provider": "USGS The National Map TNM Access",
        "api": API,
        "site_id": site["id"],
        "site_name": site["name"],
        "bbox_wgs84": site["bbox"],
        "discovered_datasets": datasets,
        "products": products,
        "notes": [
            "Discovery metadata only; no raster files were downloaded.",
            "Inspect each metadata_url and vendor_metadata_url for acquisition lineage, horizontal CRS, vertical datum, units, and accuracy.",
            "Do not assume a single vertical datum across all USGS 3DEP products or areas.",
            "Use a documented reprojection workflow before passing data to terrain_reference.py, which expects projected metre-based rasters."
        ]
    }
    output = json.dumps(report, indent=2, sort_keys=True, allow_nan=False)
    destination = Path(args.out)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(output + "\n", encoding="utf-8")
    print(output)
    return report


if __name__ == "__main__":
    main()
