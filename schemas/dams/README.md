# FFRD Dams STAC JSON Schemas

This directory contains JSON Schema files for validating STAC objects in the
FFRD Dams catalog hierarchy.

## Overview

The FFRD Dams STAC catalog uses a **flat, dam-per-item** architecture. Each STAC `Feature` item represents
a complete dam dataset assembly for one USACE National Inventory of Dams (NID) dam record. All data layers —
NID metadata endpoints, structural/hydraulic data, rating curves, bathymetric surveys, operational records,
and risk assessments — appear as assets of that single item. Associated USGS gages are represented as
separate Feature items nested under the dam's folder and linked via `related` links.

## Schema Files

| File | Type | Validates |
|---|---|---|
| [definitions.json](definitions.json) | Shared `$defs` | Referenced by `catalog-schema.json` and `item-schema.json` |
| [catalog-schema.json](catalog-schema.json) | Catalog | `catalog.json` |
| [item-schema.json](item-schema.json) | Feature | `dam-nid-{id}/item.json` |

## Catalog Structure

```
dams/
├── catalog.json                             → catalog-schema.json
└── dam-nid-{federal_id}/
    ├── item.json                            → item-schema.json
    └── gage-{site_no}/
        └── item.json                        (USGS gage, related item)
```

Each dam item directory follows the naming pattern `dam-nid-{federal_id}` (e.g., `dam-nid-tx08008`).
Nested USGS gage items are stored alongside the dam item and linked via `rel: related`.

## STAC Version

All schemas target **STAC 1.1.0** and use **JSON Schema draft/2020-12**.

## STAC Extensions

Each dam item declares the following STAC extensions:

| Extension | Version | Usage |
|-----------|---------|-------|
| [version](https://stac-extensions.github.io/version/v1.2.0/schema.json) | v1.2.0 | Dataset version tracking |
| [projection](https://stac-extensions.github.io/projection/v2.0.0/schema.json) | v2.0.0 | Coordinate reference system |

## Item Asset Inventory

Every dam item must contain the following required assets:

| Asset Key | Media Type | Description |
|-----------|-----------|-------------|
| `nid_inventory` | `application/json` | Complete NID dam metadata record from the NID API |

Optional assets (validated when present):

| Asset Key | Media Type | Description |
|-----------|-----------|-------------|
| `nid_outlet_gates` | `application/json` | Outlet gates and control structure details |
| `nid_modifications` | `application/json` | Dam modification and remediation history |
| `nid_associated_structures` | `application/json` | Associated appurtenant structures |
| `nid_data_source` | `application/json` | Data provenance and source attribution |
| `nid_risk_inventory` | `application/json` | NID risk assessment and hazard classification |
| `usace_water_data` | `text/html` | USACE real-time water management portal |
| `structural_data` | `application/x-parquet` | Physical and hydraulic characteristics (Parquet) |
| `rating_curves` | `application/x-parquet` | Elevation-storage-discharge relationships |
| `risk_assessment_summary` | `application/json` | Aggregated risk metrics and failure mode summary |
| `operational_records_dss` | `application/octet-stream` | Historical timeseries in HEC-DSS format |
| `dam_safety_modifications` | `text/html` | Dam safety improvement project documentation |
| `modeling_guidance` | `application/json` | FFRD Job Aid for dam and reservoir modeling standards |
| `rating_curves_plot` | `image/png` | Elevation-storage-discharge visualization |

## Required Item Properties

| Property | Type | Description |
|----------|------|-------------|
| `datetime` | string or null | Primary datetime; null when `start_datetime`/`end_datetime` are used |
| `version` | string | Semantic version of the dataset assembly |
| `title` | string | Human-readable dam name |
| `created` | string (ISO 8601) | Record creation timestamp |
| `updated` | string (ISO 8601) | Record last-updated timestamp |
| `proj:epsg` | integer | Coordinate reference system EPSG code |
| `nid:federal_id` | string | NID Federal ID for the dam (e.g., `TX08008`) |
| `nid:dam_name` | string | Official dam name from NID |
| `nid:owner` | string | Owning organization |
| `nid:primary_purpose` | string | Primary dam purpose (e.g., Flood Control) |
| `nid:operational_status` | string | Current operational status |
| `nid:state` | string | Two-letter state abbreviation |
| `FFRD:project_title` | string | FFRD project name |
| `FFRD:project_start` | string | Year the FFRD project started |
| `FFRD:project_end` | string | Expected year the FFRD project ends |
| `FFRD:project_status` | string | One of: `not-started`, `started`, `complete` |

## Item ID Convention

Dam item IDs follow the pattern `dam-nid-{federal_id_lowercase}` (e.g., `dam-nid-tx08008`).
This matches the folder name that contains the item.

## Usage

### Python with jsonschema

```python
import json
from jsonschema import validate, RefResolver
from pathlib import Path

schema_dir = Path("ffrd_stac_tools/schemas/dams")
with open(schema_dir / "item-schema.json") as f:
    schema = json.load(f)

resolver = RefResolver(
    base_uri=f"file:///{schema_dir.resolve().as_posix()}/",
    referrer=schema
)

with open("examples/dams/dam-nid-tx08008/item.json") as f:
    item = json.load(f)

validate(instance=item, schema=schema, resolver=resolver)
print("Validation passed!")
```

### Command Line with ajv-cli

```bash
npm install -g ajv-cli

ajv validate -s ffrd_stac_tools/schemas/dams/item-schema.json \
             -r ffrd_stac_tools/schemas/dams/definitions.json \
             -d examples/dams/dam-nid-tx08008/item.json
```

## Contributing

When updating schemas:

1. Add shared definitions to `definitions.json`.
2. Reference them using `$ref: "definitions.json#/$defs/definition_name"`.
3. Update this README to reflect any new required properties or assets.
