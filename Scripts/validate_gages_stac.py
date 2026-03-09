"""
STAC Validation Script for FFRD Gages Catalog

Validates all STAC catalogs, collections, and items in the examples/gages directory
for structural correctness, required STAC fields, and gage-specific property namespaces
(usgs_gage:, gage:, calibration:, FFRD:).
"""

import json
from pathlib import Path
from typing import Dict, List, Any


def load_json(filepath: Path) -> Dict[str, Any]:
    """Load and parse a JSON file."""
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def validate_stac_object(
    data: Dict[str, Any], filepath: Path
) -> tuple:
    """Validate a STAC object and dispatch to type-specific validators.

    Returns:
        tuple: (errors: List[str], warnings: List[str])
    """
    errors = []
    warnings = []

    if "stac_version" not in data:
        errors.append("Missing required field: 'stac_version'")
    if "type" not in data:
        errors.append("Missing required field: 'type'")

    stac_type = data.get("type", "")
    if stac_type == "Collection":
        errors.extend(validate_collection(data, filepath))
    elif stac_type == "Feature":
        item_errors, item_warnings = validate_item(data, filepath)
        errors.extend(item_errors)
        warnings.extend(item_warnings)
    elif stac_type == "Catalog":
        errors.extend(validate_catalog(data, filepath))
    else:
        errors.append(f"Unknown STAC type: '{stac_type}'")

    return errors, warnings


def validate_catalog(data: Dict[str, Any], filepath: Path) -> List[str]:
    """Validate a STAC Catalog object."""
    errors = []
    for field in ("id", "description", "links"):
        if field not in data:
            errors.append(f"Missing required catalog field: '{field}'")
    errors.extend(validate_links(data.get("links", []), filepath, require_self=False))
    return errors


def validate_collection(data: Dict[str, Any], filepath: Path) -> List[str]:
    """Validate a STAC Collection object."""
    errors = []
    for field in ("id", "description", "license", "extent", "links"):
        if field not in data:
            errors.append(f"Missing required collection field: '{field}'")

    extent = data.get("extent", {})
    if "spatial" not in extent:
        errors.append("Missing 'spatial' in extent")
    elif "bbox" not in extent.get("spatial", {}):
        errors.append("Missing 'bbox' in extent.spatial")
    if "temporal" not in extent:
        errors.append("Missing 'temporal' in extent")
    elif "interval" not in extent.get("temporal", {}):
        errors.append("Missing 'interval' in extent.temporal")

    errors.extend(validate_links(data.get("links", []), filepath, require_self=False))
    errors.extend(validate_assets(data.get("assets", {})))
    return errors


def validate_item(data: Dict[str, Any], filepath: Path) -> tuple:
    """Validate a STAC Item (Feature) and gage-specific required properties.

    Returns:
        tuple: (errors: List[str], warnings: List[str])
    """
    errors = []
    warnings = []
    for field in ("id", "geometry", "bbox", "properties", "links", "assets"):
        if field not in data:
            errors.append(f"Missing required item field: '{field}'")

    properties = data.get("properties", {})

    # datetime is required; start/end range is acceptable when datetime is present
    if "datetime" not in properties:
        if "start_datetime" not in properties or "end_datetime" not in properties:
            errors.append(
                "Missing 'datetime' or 'start_datetime'/'end_datetime' in properties"
            )

    # Gage-specific required properties
    # Note: usgs_gage:vertical_datum is required as a key but may be null (valid for some USGS sites)
    gage_required = [
        "usgs_gage:monitoring_id",
        "usgs_gage:station_name",
        "usgs_gage:drain_area_sqmi",
        "usgs_gage:huc12",
        "usgs_gage:state_code",
        "usgs_gage:horizontal_datum",
        "usgs_gage:time_zone",
        "gage:source",
        "gage:huc4",
        "gage:is_daily_streamflow",
        "FFRD:project_title",
        "FFRD:project_start",
        "FFRD:project_end",
        "FFRD:project_status",
        "site_retrieved",
    ]
    for prop in gage_required:
        if prop not in properties:
            errors.append(f"Missing required gage property: '{prop}'")

    # vertical_datum key must be present (value may be null for some USGS sites)
    if "usgs_gage:vertical_datum" not in properties:
        warnings.append(
            "Missing expected property: 'usgs_gage:vertical_datum' "
            "(not published for all USGS sites)"
        )

    # daily_values sub-object
    if "daily_values" in properties:
        dv = properties["daily_values"]
        if not isinstance(dv, dict):
            errors.append("'daily_values' must be an object")
        else:
            for key in ("begin_date", "end_date"):
                if key not in dv:
                    errors.append(f"'daily_values' missing field: '{key}'")

    # Geometry must be Point for station locations
    geometry = data.get("geometry", {})
    if geometry.get("type") != "Point":
        errors.append(
            f"Gage items must use Point geometry; found: '{geometry.get('type')}'"
        )

    # flow_stats and annual_maxima_series are only applicable to streamflow gages.
    # flow_stats is required; annual_maxima_series is expected but may be absent
    # for some sites (insufficient record, regulation, etc.) — treated as a warning.
    assets = data.get("assets", {})
    is_streamflow = properties.get("gage:is_daily_streamflow") is True
    if is_streamflow:
        if "flow_stats" not in assets:
            errors.append(
                "Missing required asset: 'flow_stats' "
                "(required when gage:is_daily_streamflow is true)"
            )
        if "annual_maxima_series" not in assets:
            warnings.append(
                "Missing expected asset: 'annual_maxima_series' "
                "(expected for streamflow gages; may be absent for short/regulated records)"
            )

    errors.extend(validate_links(data.get("links", []), filepath, require_self=False))
    errors.extend(validate_assets(assets))
    return errors, warnings


def validate_links(
    links: List[Dict], filepath: Path, require_self: bool = True
) -> List[str]:
    """Validate STAC links and check that relative JSON hrefs resolve to existing files.

    Links marked with _placeholder: true are treated as informational only and
    their target existence is not checked.
    """
    errors = []
    if not isinstance(links, list):
        return ["'links' must be an array"]

    has_self = False
    has_root = False

    for i, link in enumerate(links):
        if not isinstance(link, dict):
            errors.append(f"Link {i} is not an object")
            continue
        if "rel" not in link:
            errors.append(f"Link {i} missing 'rel' field")
        if "href" not in link:
            errors.append(f"Link {i} missing 'href' field")

        rel = link.get("rel", "")
        href = link.get("href", "")
        if rel == "self":
            has_self = True
        if rel == "root":
            has_root = True

        if link.get("_placeholder"):
            continue

        if href and not href.startswith("http") and "${" not in href:
            resolved = (filepath.parent / href).resolve()
            if href.endswith(".json") and not resolved.exists():
                errors.append(f"Link '{rel}' references non-existent file: {href}")

    if require_self and not has_self:
        errors.append("Missing required 'self' link")
    if not has_root:
        errors.append("Missing required 'root' link")

    return errors


def validate_assets(assets: Dict) -> List[str]:
    """Validate that each asset has an href."""
    errors = []
    if not isinstance(assets, dict):
        return ["'assets' must be an object"]
    for key, asset in assets.items():
        if not isinstance(asset, dict):
            errors.append(f"Asset '{key}' is not an object")
            continue
        if "href" not in asset:
            errors.append(f"Asset '{key}' missing 'href' field")
    return errors


def find_all_stac_files(root_dir: Path) -> List[Path]:
    """Recursively find all JSON files that contain a 'stac_version' field."""
    stac_files = []
    for json_file in root_dir.rglob("*.json"):
        try:
            data = load_json(json_file)
            if "stac_version" in data:
                stac_files.append(json_file)
        except (json.JSONDecodeError, UnicodeDecodeError):
            pass
    return stac_files


def main() -> bool:
    """Scan the examples/gages directory and validate all STAC objects."""
    gages_dir = Path(__file__).parent.parent / "examples" / "gages"

    print("=" * 60)
    print("FFRD Gages STAC Catalog Validation")
    print(f"Directory: {gages_dir}")
    print("=" * 60)
    print()

    if not gages_dir.exists():
        print(f"ERROR: Directory not found: {gages_dir}")
        return False

    stac_files = find_all_stac_files(gages_dir)
    print(f"Found {len(stac_files)} STAC files to validate\n")

    total_errors = 0
    total_warnings = 0
    valid_count = 0
    warn_count = 0

    for filepath in sorted(stac_files):
        relative_path = filepath.relative_to(gages_dir)
        try:
            data = load_json(filepath)
            errors, warnings = validate_stac_object(data, filepath)
            stac_type = data.get("type", "Unknown")
            stac_id = data.get("id", "Unknown")

            if errors:
                print(f"INVALID: {relative_path}")
                print(f"   Type: {stac_type}, ID: {stac_id}")
                for error in errors:
                    print(f"   - ERROR: {error}")
                for warning in warnings:
                    print(f"   - WARN:  {warning}")
                print()
                total_errors += len(errors)
            elif warnings:
                print(f"WARN:    {relative_path}  [{stac_type}: {stac_id}]")
                for warning in warnings:
                    print(f"   - WARN: {warning}")
                print()
                valid_count += 1
                warn_count += 1
            else:
                print(f"VALID:   {relative_path}  [{stac_type}: {stac_id}]")
                valid_count += 1

            total_warnings += len(warnings)

        except json.JSONDecodeError as e:
            print(f"INVALID JSON: {relative_path} — {e}")
            total_errors += 1
        except Exception as e:
            print(f"ERROR: {relative_path} — {e}")
            total_errors += 1

    print()
    print("=" * 60)
    print("VALIDATION SUMMARY")
    print("=" * 60)
    print(f"Total files   : {len(stac_files)}")
    print(f"Valid         : {valid_count}  (of which {warn_count} have warnings)")
    print(f"Invalid       : {len(stac_files) - valid_count}")
    print(f"Total errors  : {total_errors}")
    print(f"Total warnings: {total_warnings}")
    return total_errors == 0


if __name__ == "__main__":
    import sys
    sys.exit(0 if main() else 1)
