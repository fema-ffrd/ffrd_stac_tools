# FFRD Terrain STAC JSON Schemas

This directory contains JSON Schema files for validating STAC objects in the
FFRD Terrain catalog hierarchy.

## Overview

The FFRD Terrain STAC catalog uses a **flat, project-per-item** architecture. Each STAC `Feature` item represents
a complete terrain dataset assembly for one FFRD project (identified by HU4 watershed code). All data layers —
production DEMs at full and low resolution, web-mapping tiles, provenance documentation, validation outputs, and
processing reports — appear as assets of that single item.

## Schema Files

| File | Type | Validates |
|---|---|---|
| [definitions.json](definitions.json) | Shared `$defs` | Referenced by `catalog-schema.json` |
| [catalog-schema.json](catalog-schema.json) | Catalog | `catalog.json` |
| [item-schema.json](item-schema.json) | Feature | `terrain-{project}-{hu4}/item.json` |

## Catalog Structure

```
terrain/
├── catalog.json                         → catalog-schema.json
└── terrain-{project}-{hu4}/
    └── item.json                        → item-schema.json
```

Each item directory follows the naming pattern `terrain-{project}-{hu4}` (e.g., `terrain-trinity-1201`).

## STAC Version

All schemas target **STAC 1.1.0** and use **JSON Schema draft/2020-12**.

## STAC Extensions

Each terrain item declares the following STAC extensions:

| Extension | Version | Usage |
|-----------|---------|-------|
| [projection](https://stac-extensions.github.io/projection/v2.0.0/schema.json) | v2.0.0 | Raster CRS (EPSG:5070 production, EPSG:3857 mapping) |
| [raster](https://stac-extensions.github.io/raster/v2.0.0/schema.json) | v2.0.0 | Band metadata on COG assets |
| [file](https://stac-extensions.github.io/file/v2.1.0/schema.json) | v2.1.0 | File sizes and checksums |
| [storage](https://stac-extensions.github.io/storage/v2.0.0/schema.json) | v2.0.0 | Cloud storage platform metadata |
| [table](https://stac-extensions.github.io/table/v1.2.0/schema.json) | v1.2.0 | Column definitions for provenance and validation tables |
| [version](https://stac-extensions.github.io/version/v1.2.0/schema.json) | v1.2.0 | Dataset version tracking |
| [scientific](https://stac-extensions.github.io/scientific/v1.0.0/schema.json) | v1.0.0 | Citation and DOI |

## Item Asset Inventory

Every terrain item must contain the following required assets:

| Asset Key | Media Type | Description |
|-----------|-----------|-------------|
| `dem_full_res` | `image/tiff; application=geotiff; profile=cloud-optimized` | Full-resolution production DEM (variable 0.5–3.0 m GSD) in EPSG:5070 |
| `dem_low_res` | `image/tiff; application=geotiff; profile=cloud-optimized` | 10 m production DEM in EPSG:5070 |
| `provenance_table` | `application/json` | Source DEM dataset lineage table (≥10 columns) |
| `provenance_layer` | `application/geo+json` | Polygon extents per source DEM (≥3 columns) |
| `study_boundary` | `application/geo+json` | HU4 clip boundary |
| `validation_points` | `application/geo+json` | Hydraulic structure vertical variance points (≥8 columns) |
| `full_resolution_variance_table` | `text/csv` or `application/json` | RMSE stats by classifier for full-res DEM |

Optional assets (validated when present):

| Asset Key | Media Type | Description |
|-----------|-----------|-------------|
| `dem_full_res_vrt` | `application/xml` | GDAL VRT mosaic for full-res tiles |
| `dem_full_res_thumbnail` | `image/png` | Hillshade thumbnail |
| `dem_low_res_vrt` | `application/xml` | GDAL VRT mosaic for low-res tiles |
| `dem_low_res_thumbnail` | `image/png` | Hillshade thumbnail |
| `dem_extraction_boundary` | `application/geo+json` | Data extraction boundary polygon |
| `low_resolution_variance_table` | `text/csv` or `application/json` | RMSE stats by classifier for low-res DEM |
| `mapping_full_res_raster` | `image/tiff; application=geotiff; profile=cloud-optimized` | Web Mercator full-res DEM (EPSG:3857) for tile generation |
| `mapping_full_res_vrt` | `application/xml` | VRT for full-res mapping tiles |
| `mapping_full_res_tile_index` | `application/geo+json` | Spatial tile index for full-res mapping raster |
| `mapping_full_res_thumbnail` | `image/png` | Thumbnail for full-res mapping raster |
| `mapping_low_res_raster` | `image/tiff; application=geotiff; profile=cloud-optimized` | Web Mercator 10 m DEM (EPSG:3857) for tile generation |
| `mapping_low_res_vrt` | `application/xml` | VRT for low-res mapping tiles |
| `mapping_low_res_tile_index` | `application/geo+json` | Spatial tile index for low-res mapping raster |
| `mapping_low_res_thumbnail` | `image/png` | Thumbnail for low-res mapping raster |
| `processing_document` | `application/pdf` | Technical processing report |
| `modeling_guidance` | `application/json` | FFRD Job Aid for terrain processing standards |

## Required Item Properties

| Property | Type | Description |
|----------|------|-------------|
| `datetime` | string or null | Primary datetime (ISO 8601); null when `start_datetime`/`end_datetime` used |
| `version` | string | Semantic version of the dataset assembly |
| `hu4` | string (`^[0-9]{4}$`) | HUC-4 watershed code (e.g., `"1201"`) |
| `hu_name` | string | Watershed name (e.g., `"San Jacinto"`) |
| `proj:epsg` | integer (const 5070) | Primary CRS — must be EPSG:5070 (NAD83 / Conus Albers) |
| `proj:vertical_datum` | string | Vertical datum (e.g., `"NAVD88"`) |
| `proj:vertical_units` | string | Vertical unit (e.g., `"US Survey Feet"`) |
| `source_count` | integer | Number of source DEM datasets in the mosaic |
| `authority_localities` | array of strings | Governing authority levels (e.g., county, state, national) |
| `processing_status` | string (enum) | One of: `not-started`, `in-progress`, `complete`, `failed` |
| `validation_point_count` | integer | Number of hydraulic structure validation points |
| `accuracy_tolerance` | number | Accepted vertical tolerance in production units |
| `full_resolution_rmse` | number | RMSE of full-res DEM at validation points (US Survey Feet) |
| `full_resolution_valid_pct` | number | % validation points within tolerance (full-res) |
| `low_resolution_rmse` | number | RMSE of low-res DEM at validation points (US Survey Feet) |
| `low_resolution_valid_pct` | number | % validation points within tolerance (low-res) |
| `validation_status` | string (enum) | One of: `not-started`, `in-progress`, `complete`, `failed` |
| `sci:citation` | string | Preferred citation for the dataset assembly |
| `FFRD:project_title` | string | FFRD project name |
| `FFRD:project_start` | string | Year the FFRD project started |
| `FFRD:project_end` | string | Expected year the FFRD project ends |
| `FFRD:project_status` | string | One of: `not-started`, `started`, `complete` |

## Projection Requirements

| Asset Group | Required EPSG |
|-------------|--------------|
| Production DEMs (`dem_full_res`, `dem_low_res`) | EPSG:5070 (NAD83 / Conus Albers) |
| Mapping DEMs (`mapping_*_raster`) | EPSG:3857 (Web Mercator) |
| Vector layers (provenance, boundary, validation) | Any (per-asset `proj:epsg`) |

## Usage

### Python with jsonschema

```python
import json
from jsonschema import validate, RefResolver
from pathlib import Path

schema_dir = Path("ffrd_stac_tools/schemas/terrain")
with open(schema_dir / "item-schema.json") as f:
    schema = json.load(f)

resolver = RefResolver(
    base_uri=f"file:///{schema_dir.resolve().as_posix()}/",
    referrer=schema
)

with open("examples/terrain/terrain-trinity-1201/item.json") as f:
    item = json.load(f)

validate(instance=item, schema=schema, resolver=resolver)
print("Validation passed!")
```

### Command Line with ajv-cli

```bash
npm install -g ajv-cli

ajv validate -s ffrd_stac_tools/schemas/terrain/item-schema.json \
             -r ffrd_stac_tools/schemas/terrain/definitions.json \
             -d examples/terrain/terrain-trinity-1201/item.json
```

## Contributing

When updating schemas:

1. Add shared definitions to `definitions.json`.
2. Reference them using `$ref: "definitions.json#/$defs/definition_name"`.
3. Update this README to reflect any new required properties or assets.
