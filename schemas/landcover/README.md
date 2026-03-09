# FFRD Land Cover STAC Schema

This directory contains JSON Schema files for validating the FFRD Land Cover STAC Catalog and Item objects.

## Overview

The FFRD Land Cover STAC catalog uses a **flat, project-per-item** architecture. Each STAC `Feature` item represents
a complete land cover dataset assembly for one FFRD project (identified by HU4 watershed code). All data layers —
provenance documentation, production rasters, classification tables, study boundary, and web-mapping tiles — appear
as assets of that single item.

## Schema Files

| File | Type | Validates |
|---|---|---|
| [definitions.json](definitions.json) | Shared `$defs` | Referenced by `catalog-schema.json` |
| [catalog-schema.json](catalog-schema.json) | Catalog | `catalog.json` |
| [item-schema.json](item-schema.json) | Feature | `landcover-{project}-{hu4}/item.json` |

## STAC Version

All schemas target **STAC 1.1.0** and use **JSON Schema draft/2020-12**.

## STAC Extensions

Each land cover item declares the following STAC extensions:

| Extension | Version | Usage |
|-----------|---------|-------|
| [projection](https://stac-extensions.github.io/projection/v2.0.0/schema.json) | v2.0.0 | Raster CRS (EPSG:5070 production, EPSG:3857 mapping) |
| [raster](https://stac-extensions.github.io/raster/v2.0.0/schema.json) | v2.0.0 | Band metadata on COG assets |
| [file](https://stac-extensions.github.io/file/v2.1.0/schema.json) | v2.1.0 | File sizes and checksums |
| [storage](https://stac-extensions.github.io/storage/v2.0.0/schema.json) | v2.0.0 | Cloud storage platform metadata |
| [table](https://stac-extensions.github.io/table/v1.2.0/schema.json) | v1.2.0 | Column definitions for classification and provenance tables |
| [version](https://stac-extensions.github.io/version/v1.2.0/schema.json) | v1.2.0 | Dataset version tracking |
| [scientific](https://stac-extensions.github.io/scientific/v1.0.0/schema.json) | v1.0.0 | Citation and DOI |
| [web-map-links](https://stac-extensions.github.io/web-map-links/v1.2.0/schema.json) | v1.2.0 | XYZ tile service URLs |

## Catalog Structure

```
landcover/
├── catalog.json                         → catalog-schema.json
└── landcover-{project}-{hu4}/
    └── item.json                        → item-schema.json
```

Each item directory follows the naming pattern `landcover-{project}-{hu4}` (e.g., `landcover-trinity-1201`).

## Item Asset Inventory

Every item must contain the following required assets:

| Asset Key | Media Type | Description |
|-----------|-----------|-------------|
| `landcover_full_res` | `image/tiff; application=geotiff; profile=cloud-optimized` | 10 m production COG in EPSG:5070 |
| `landcover_low_res` | `image/tiff; application=geotiff; profile=cloud-optimized` | 30 m production COG in EPSG:5070 |
| `classification_table` | `application/json` | NLCD-to-Manning's roughness lookup table |
| `provenance_table` | `application/json` | Source dataset lineage table |
| `study_boundary` | `application/geo+json` | Study area clip boundary in EPSG:5070 |

Optional assets (validated when present):

| Asset Key | Media Type | Description |
|-----------|-----------|-------------|
| `landcover_full_res_thumbnail` | `image/png` or `image/jpeg` | Rendered thumbnail for full-res raster |
| `landcover_full_res_metadata` | `application/json` | Processing metadata / band statistics |
| `landcover_low_res_thumbnail` | `image/png` or `image/jpeg` | Rendered thumbnail for low-res raster |
| `landcover_low_res_metadata` | `application/json` | Processing metadata / band statistics |
| `mapping_full_res_cog` | `image/tiff; application=geotiff; profile=cloud-optimized` | Web Mercator 10 m COG for tile generation |
| `mapping_full_res_tile_index` | `application/geo+json` | Spatial index of full-res tiles |
| `mapping_full_res_xyz_tiles` | `image/png` | XYZ tile URL template for full-res layer |
| `mapping_low_res_cog` | `image/tiff; application=geotiff; profile=cloud-optimized` | Web Mercator 30 m COG for tile generation |
| `mapping_low_res_tile_index` | `application/geo+json` | Spatial index of low-res tiles |
| `mapping_low_res_xyz_tiles` | `image/png` | XYZ tile URL template for low-res layer |
| `modeling_guidance` | `application/json` | FFRD Job Aid for land cover processing |

## Required Item Properties

The `properties` object of each item must include the following fields:

| Property | Type | Description |
|----------|------|-------------|
| `datetime` | string or null | Primary datetime (ISO 8601); null when `start_datetime`/`end_datetime` used |
| `version` | string | Semantic version of the dataset assembly |
| `hu4` | string (4-digit) | HUC-4 watershed code (e.g., `"1201"`) |
| `hu_name` | string | Watershed name (e.g., `"San Jacinto"`) |
| `classification_system` | string | Land cover classification system |
| `source_dataset` | string | Primary source dataset name |
| `class_count` | integer | Number of classified land cover classes |
| `processing_status` | string | One of: `not-started`, `in-progress`, `completed`, `failed` |
| `proj:epsg` | integer | Primary CRS for production rasters (typically `5070`) |
| `sci:citation` | string | Citation for the dataset assembly |
| `FFRD:project_title` | string | FFRD project name |
| `FFRD:project_start` | string | Year the FFRD project started |
| `FFRD:project_end` | string | Expected year the FFRD project ends |
| `FFRD:project_status` | string | One of: `not-started`, `started`, `complete` |

## Land Cover Classification

Schemas support the **Anderson Land Cover Classification System** as used by NLCD, 16 classes across 9 categories:

| Category | NLCD Codes | Description |
|----------|------------|-------------|
| Water | 11 | Open Water |
| Developed | 21, 22, 23, 24 | Developed (Low to High Intensity) |
| Barren | 31 | Barren Land |
| Forest | 41, 42, 43 | Deciduous, Evergreen, Mixed Forest |
| Shrubland | 52 | Shrub/Scrub |
| Herbaceous | 71 | Grassland/Herbaceous |
| Planted/Cultivated | 81, 82 | Pasture/Hay, Cultivated Crops |
| Wetlands | 90, 95 | Woody Wetlands, Emergent Herbaceous Wetlands |

## Manning's Roughness Coefficients

The `classification_table` asset documents nominal, lower-bound, and upper-bound Manning's n-values per class:

```json
{
  "code": 41,
  "class_name": "Deciduous Forest",
  "category": "Forest",
  "n_nominal": 0.12,
  "n_lower": 0.10,
  "n_upper": 0.16
}
```

## Coordinate Reference Systems

| Asset Group | EPSG Code | Description |
|-------------|-----------|-------------|
| Production COGs, study boundary | 5070 | NAD83 / CONUS Albers Equal Area |
| Mapping COGs, tile services | 3857 | WGS 84 / Web Mercator |

## Usage

### Python Validation with jsonschema

```python
import json
from pathlib import Path
import jsonschema

base = Path('ffrd_stac_tools/schemas/landcover').resolve()
schema = json.loads((base / 'item-schema.json').read_text())
defs   = json.loads((base / 'definitions.json').read_text())
item   = json.loads(Path('examples/landcover/landcover-trinity-1201/item.json').read_text())

store = {(base / 'definitions.json').as_uri(): defs}
resolver = jsonschema.RefResolver(
    base_uri=(base / 'item-schema.json').as_uri(), referrer=schema, store=store
)
validator = jsonschema.Draft202012Validator(schema, resolver=resolver)

errors = list(validator.iter_errors(item))
if errors:
    for e in errors:
        print('ERROR:', list(e.path), e.message)
else:
    print('PASS')
```

## Related Resources

- [STAC Specification](https://stacspec.org/)
- [JSON Schema](https://json-schema.org/)
- [NLCD Land Cover](https://www.mrlc.gov/data/nlcd-land-cover-conus)
- [FFRD Land Cover Example](../../../../examples/landcover/)

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2025-01 | Initial schema release with multi-collection hierarchy |
| 2.0.0 | 2025-07 | Architecture migration to flat catalog-per-item pattern; collapsed all sub-collections into item assets |
