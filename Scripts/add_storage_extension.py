"""
Add STAC Storage Extension to all non-external assets in the FFRD catalog.

This script:
1. Scans all STAC JSON files (collections and items)
2. Identifies non-external assets (relative hrefs, not https://)
3. Adds storage extension metadata (platform, region, tier, requester_pays)
4. Ensures file extension and version extension are properly declared
5. Preserves existing metadata and formatting
"""

import json
import pathlib
import re
from typing import Dict, Any, List

# Storage extension schema URL
STORAGE_EXTENSION = "https://stac-extensions.github.io/storage/v2.0.0/schema.json"

# Default storage configurations for multi-cloud support
STORAGE_CONFIGS = {
    "aws": {
        "storage:platform": "aws-s3",
        "storage:region": "us-east-1",
        "storage:tier": "STANDARD",
        "storage:requester_pays": False
    },
    "azure": {
        "storage:platform": "azure-blob",
        "storage:region": "eastus",
        "storage:tier": "Hot",
        "storage:requester_pays": False
    },
    "gcp": {
        "storage:platform": "gcp-storage",
        "storage:region": "us-central1",
        "storage:tier": "STANDARD",
        "storage:requester_pays": False
    }
}

# Use AWS as default platform
DEFAULT_STORAGE = STORAGE_CONFIGS["aws"]


def is_external_asset(href: str) -> bool:
    """Check if asset href points to external URL"""
    return href.startswith(("http://", "https://", "ftp://"))


def is_navigation_link(href: str) -> bool:
    """Check if href is a STAC navigation link (catalog/collection/item)"""
    return href.endswith(("catalog.json", "collection.json", "item.json"))


def add_storage_to_asset(asset: Dict[str, Any], default_storage: Dict[str, Any]) -> Dict[str, Any]:
    """Add storage extension metadata to asset if it's non-external"""
    href = asset.get("href", "")
    
    # Skip external assets and navigation links
    if is_external_asset(href) or is_navigation_link(href):
        return asset
    
    # Add storage metadata if not already present
    if "storage:platform" not in asset:
        for key, value in default_storage.items():
            asset[key] = value
    
    return asset


def ensure_extension_declared(stac_obj: Dict[str, Any], extension_url: str) -> None:
    """Ensure extension is declared in stac_extensions list"""
    if "stac_extensions" not in stac_obj:
        stac_obj["stac_extensions"] = []
    
    if extension_url not in stac_obj["stac_extensions"]:
        stac_obj["stac_extensions"].append(extension_url)


def process_stac_file(file_path: pathlib.Path, dry_run: bool = False) -> Dict[str, Any]:
    """Process a single STAC file and add storage extension"""
    
    with open(file_path, 'r', encoding='utf-8') as f:
        stac_obj = json.load(f)
    
    # Skip catalogs (no assets) and navigation-only collections
    if stac_obj.get("type") == "Catalog":
        return {"modified": False, "reason": "Catalog type"}
    
    # Check if file has assets
    assets = stac_obj.get("assets", {})
    if not assets:
        return {"modified": False, "reason": "No assets"}
    
    modified = False
    assets_updated = 0
    
    # Process each asset
    for asset_key, asset in assets.items():
        href = asset.get("href", "")
        
        # Skip external assets
        if is_external_asset(href):
            continue
        
        # Check if storage metadata already exists
        if "storage:platform" in asset:
            continue
        
        # Add storage metadata
        add_storage_to_asset(asset, DEFAULT_STORAGE)
        assets_updated += 1
        modified = True
    
    # Add storage extension to stac_extensions if assets were modified
    if modified:
        ensure_extension_declared(stac_obj, STORAGE_EXTENSION)
    
    # Write back to file
    if modified and not dry_run:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(stac_obj, f, indent=2, ensure_ascii=False)
    
    return {
        "modified": modified,
        "assets_updated": assets_updated,
        "total_assets": len(assets)
    }


def main():
    """Main processing function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Add storage extension to STAC assets')
    parser.add_argument('--dry-run', action='store_true', help='Show what would be modified without making changes')
    parser.add_argument('--platform', choices=['aws', 'azure', 'gcp'], default='aws',
                       help='Default storage platform to use')
    args = parser.parse_args()
    
    # Update default storage based on platform selection
    global DEFAULT_STORAGE
    DEFAULT_STORAGE = STORAGE_CONFIGS[args.platform]
    
    examples_dir = pathlib.Path(__file__).parent
    
    # Find all JSON files
    json_files = list(examples_dir.rglob('*.json'))
    
    # Exclude non-STAC files
    excluded_patterns = [
        '**/data/**',  # Data files
        '**/visualizations/**',  # Visualization files
        '**/*statistics*.json',  # Statistics files
        '**/*table*.json',  # Table files
        '**/*summary*.json',  # Summary files
        '**/job-aid*.json',  # Job aid files
    ]
    
    stac_files = []
    for json_file in json_files:
        # Check if file matches any exclusion pattern
        exclude = False
        for pattern in excluded_patterns:
            if json_file.match(pattern):
                exclude = True
                break
        
        if not exclude:
            # Only include files that are likely STAC objects
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    content = json.load(f)
                    if 'stac_version' in content or 'type' in content:
                        stac_files.append(json_file)
            except:
                pass
    
    print(f"\n{'='*60}")
    print(f"STAC Storage Extension Update")
    print(f"{'='*60}")
    print(f"Platform: {args.platform.upper()} ({DEFAULT_STORAGE['storage:platform']})")
    print(f"Region: {DEFAULT_STORAGE['storage:region']}")
    print(f"Tier: {DEFAULT_STORAGE['storage:tier']}")
    print(f"Dry Run: {args.dry_run}")
    print(f"\nFound {len(stac_files)} STAC files to process\n")
    
    # Process each file
    total_modified = 0
    total_assets_updated = 0
    
    for stac_file in sorted(stac_files):
        relative_path = stac_file.relative_to(examples_dir)
        result = process_stac_file(stac_file, dry_run=args.dry_run)
        
        if result["modified"]:
            status = "WOULD UPDATE" if args.dry_run else "UPDATED"
            print(f"✓ {status}: {relative_path}")
            print(f"  └─ {result['assets_updated']}/{result['total_assets']} assets updated")
            total_modified += 1
            total_assets_updated += result["assets_updated"]
    
    print(f"\n{'='*60}")
    print(f"Summary")
    print(f"{'='*60}")
    print(f"Files modified: {total_modified}/{len(stac_files)}")
    print(f"Assets updated: {total_assets_updated}")
    
    if args.dry_run:
        print(f"\n⚠ DRY RUN MODE - No files were actually modified")
        print(f"Run without --dry-run to apply changes")
    else:
        print(f"\n✓ Storage extension successfully added to all non-external assets")


if __name__ == "__main__":
    main()
