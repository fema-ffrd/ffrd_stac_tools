# FFRD Levees STAC JSON Schemas

This directory contains JSON Schema files for validating STAC objects in the
FFRD Levees catalog hierarchy.

## Overview

The FFRD Levees STAC catalog uses a **flat, system-per-item** architecture. Each STAC `Feature` item represents
a complete levee dataset assembly for one USACE National Levee Database (NLD) levee system. All data layers —
NLD metadata endpoints, segment geometry, leveed area polygons, risk assessments, inspection records,
structural characteristics, and modeling guidance — appear as assets of that single item.

## Schema Files

| File | Type | Validates |
|---|---|---|
| [definitions.json](definitions.json) | Shared `$defs` | Referenced by `catalog-schema.json` and `item-schema.json` |
| [catalog-schema.json](catalog-schema.json) | Catalog | `catalog.json` |
| [item-schema.json](item-schema.json) | Feature | `levee-nld-{system_id}/item.json` |

## Catalog Structure

```
levees/
├── catalog.json                             → catalog-schema.json
└── levee-nld-{system_id}/
    └── item.json                            → item-schema.json
```

Each levee item directory follows the naming pattern `levee-nld-{system_id}` (e.g., `levee-nld-1605561001`).

## STAC Version

All schemas target **STAC 1.1.0** and use **JSON Schema draft/2020-12**.

## STAC Extensions

Each levee item declares the following STAC extensions:

| Extension | Version | Usage |
|-----------|---------|-------|
| [version](https://stac-extensions.github.io/version/v1.2.0/schema.json) | v1.2.0 | Dataset version tracking |
| [projection](https://stac-extensions.github.io/projection/v2.0.0/schema.json) | v2.0.0 | Coordinate reference system |

## Item Asset Inventory

Every levee item must contain the following required assets:

| Asset Key | Media Type | Description |
|-----------|-----------|-------------|
| `nld_system_info` | `application/json` | Complete NLD levee system metadata record |

Optional assets (validated when present):

| Asset Key | Media Type | Description |
|-----------|-----------|-------------|
| `nld_segments` | `application/json` | Individual levee segment metadata records |
| `nld_route` | `application/geo+json` | Levee alignment spatial route (LineString/MultiLineString) |
| `nld_leveed_areas` | `application/json` | Leveed area metadata from NLD API |
| `nld_leveed_areas_geojson` | `application/geo+json` | Leveed area polygons for spatial analysis |
| `nld_external_risk` | `application/json` | External risk inventory data |
| `nld_high_level_risk` | `application/json` | High-level risk assessment summary |
| `nld_screenings` | `application/json` | Screening inspection records and findings |
| `structural_information` | `application/x-parquet` | Physical structural characteristics (Parquet) |
| `risk_data` | `application/x-parquet` | Detailed risk assessment data (Parquet) |
| `segments_geojson` | `application/geo+json` | Processed segment geometries |
| `protected_area_boundary` | `application/geo+json` | Levee-protected area boundary polygon |
| `inspection_summary` | `application/json` | Aggregated inspection history and ratings |
| `modeling_guidance` | `application/json` | FFRD Job Aid for levee modeling standards |

## Required Item Properties

| Property | Type | Description |
|----------|------|-------------|
| `datetime` | string or null | Primary datetime; null when `start_datetime`/`end_datetime` are used |
| `version` | string | Semantic version of the dataset assembly |
| `title` | string | Human-readable levee system name |
| `created` | string (ISO 8601) | Record creation timestamp |
| `updated` | string (ISO 8601) | Record last-updated timestamp |
| `proj:epsg` | integer | Coordinate reference system EPSG code |
| `nld:system_id` | string | NLD system identifier (e.g., `1605561001`) |
| `nld:system_name` | string | Official levee system name from NLD |
| `nld:waterway` | string | Protected waterway name |
| `nld:primary_purpose` | string | Primary purpose (typically Flood Risk Reduction) |
| `nld:operational_status` | string | Current operational status |
| `nld:state` | string | Two-letter state abbreviation |
| `FFRD:project_title` | string | FFRD project name |
| `FFRD:project_start` | string | Year the FFRD project started |
| `FFRD:project_end` | string | Expected year the FFRD project ends |
| `FFRD:project_status` | string | One of: `not-started`, `started`, `complete` |

## Item ID Convention

Levee item IDs follow the pattern `levee-nld-{system_id}` (e.g., `levee-nld-1605561001`).
This matches the folder name that contains the item.

## Usage

### Python with jsonschema

```python
import json
from jsonschema import validate, RefResolver
from pathlib import Path

schema_dir = Path("ffrd_stac_tools/schemas/levees")
with open(schema_dir / "item-schema.json") as f:
    schema = json.load(f)

resolver = RefResolver(
    base_uri=f"file:///{schema_dir.resolve().as_posix()}/",
    referrer=schema
)

with open("examples/levees/levee-nld-1605561001/item.json") as f:
    item = json.load(f)

validate(instance=item, schema=schema, resolver=resolver)
print("Validation passed!")
```

### Command Line with ajv-cli

```bash
npm install -g ajv-cli

ajv validate -s ffrd_stac_tools/schemas/levees/item-schema.json \
             -r ffrd_stac_tools/schemas/levees/definitions.json \
             -d examples/levees/levee-nld-1605561001/item.json
```

## Contributing

When updating schemas:

1. Add shared definitions to `definitions.json`.
2. Reference them using `$ref: "definitions.json#/$defs/definition_name"`.
3. Update this README to reflect any new required properties or assets.
