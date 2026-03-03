"""
STAC Validation Script for FFRD Dams Catalog

Validates all STAC catalogs and items in the examples/dams directory for
structural correctness, required STAC fields, and dam-specific property namespaces.

Items with ``item_type == "usgs-gage"`` (gage sub-items nested inside dam folders)
are validated for basic STAC compliance only; dam-specific property checks are
skipped for those since they follow the gage schema.
"""

import json
from pathlib import Path
from typing import Dict, List, Any


def load_json(filepath: Path) -> Dict[str, Any]:
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def validate_stac_object(data: Dict[str, Any], filepath: Path) -> List[str]:
    errors = []
    if "stac_version" not in data:
        errors.append("Missing required field: 'stac_version'")
    if "type" not in data:
        errors.append("Missing required field: 'type'")
    stac_type = data.get("type", "")
    if stac_type == "Collection":
        errors.extend(validate_collection(data, filepath))
    elif stac_type == "Feature":
        errors.extend(validate_item(data, filepath))
    elif stac_type == "Catalog":
        errors.extend(validate_catalog(data, filepath))
    else:
        errors.append(f"Unknown STAC type: '{stac_type}'")
    return errors


def validate_catalog(data: Dict[str, Any], filepath: Path) -> List[str]:
    errors = []
    for field in ("id", "description", "links"):
        if field not in data:
            errors.append(f"Missing required catalog field: '{field}'")
    errors.extend(validate_links(data.get("links", []), filepath, require_self=False))
    return errors


def validate_collection(data: Dict[str, Any], filepath: Path) -> List[str]:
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
    errors.extend(validate_links(data.get("links", []), filepath, require_self=True))
    errors.extend(validate_assets(data.get("assets", {})))
    return errors


def validate_item(data: Dict[str, Any], filepath: Path) -> List[str]:
    """Validate a STAC Item.

    Items with item_type == 'usgs-gage' are gage sub-items nested inside dam
    folders.  They receive basic STAC compliance checks only; dam-specific
    property requirements are not applied to them.
    """
    errors = []
    for field in ("id", "geometry", "bbox", "properties", "links", "assets"):
        if field not in data:
            errors.append(f"Missing required item field: '{field}'")

    properties = data.get("properties", {})
    if "datetime" not in properties:
        if "start_datetime" not in properties or "end_datetime" not in properties:
            errors.append(
                "Missing 'datetime' or 'start_datetime'/'end_datetime' in properties"
            )

    # Skip dam-specific checks for gage sub-items nested inside dam folders
    if properties.get("item_type") == "usgs-gage":
        errors.extend(validate_links(data.get("links", []), filepath, require_self=True))
        errors.extend(validate_assets(data.get("assets", {})))
        return errors

    # Dam-specific required properties
    for prop in (
        "nid:federal_id",
        "nid:dam_name",
        "nid:owner",
        "nid:primary_purpose",
        "nid:year_completed",
        "nid:dam_height_ft",
        "nid:dam_length_ft",
        "nid:operational_status",
        "FFRD:project_title",
        "FFRD:project_start",
        "FFRD:project_end",
        "FFRD:project_status",
    ):
        if prop not in properties:
            errors.append(f"Missing required dam property: '{prop}'")

    assets = data.get("assets", {})
    if "nid_inventory" not in assets:
        errors.append("Missing required asset: 'nid_inventory'")

    errors.extend(validate_links(data.get("links", []), filepath, require_self=True))
    errors.extend(validate_assets(assets))
    return errors


def validate_links(links: List[Dict], filepath: Path, require_self: bool = True) -> List[str]:
    """Validate STAC links; skip _placeholder links and 'related' refs from file checks."""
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

        # Skip placeholder links and informational cross-references
        if link.get("_placeholder") or rel == "related":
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
    dams_dir = Path(__file__).parent.parent / "examples" / "dams"

    print("=" * 60)
    print("FFRD Dams STAC Catalog Validation")
    print(f"Directory: {dams_dir}")
    print("=" * 60)
    print()

    if not dams_dir.exists():
        print(f"ERROR: Directory not found: {dams_dir}")
        return False

    stac_files = find_all_stac_files(dams_dir)
    print(f"Found {len(stac_files)} STAC files to validate\n")

    total_errors = 0
    valid_count = 0

    for filepath in sorted(stac_files):
        relative_path = filepath.relative_to(dams_dir)
        try:
            data = load_json(filepath)
            errors = validate_stac_object(data, filepath)
            stac_type = data.get("type", "Unknown")
            stac_id = data.get("id", "Unknown")

            if errors:
                print(f"INVALID: {relative_path}")
                print(f"   Type: {stac_type}, ID: {stac_id}")
                for error in errors:
                    print(f"   - {error}")
                print()
                total_errors += len(errors)
            else:
                print(f"VALID:   {relative_path}  [{stac_type}: {stac_id}]")
                valid_count += 1

        except json.JSONDecodeError as e:
            print(f"INVALID JSON: {relative_path} -- {e}")
            total_errors += 1
        except Exception as e:
            print(f"ERROR: {relative_path} -- {e}")
            total_errors += 1

    print()
    print("=" * 60)
    print("VALIDATION SUMMARY")
    print("=" * 60)
    print(f"Total files : {len(stac_files)}")
    print(f"Valid       : {valid_count}")
    print(f"Invalid     : {len(stac_files) - valid_count}")
    print(f"Total errors: {total_errors}")
    return total_errors == 0


if __name__ == "__main__":
    import sys
    sys.exit(0 if main() else 1)
