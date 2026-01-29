# FFRD Land Cover STAC Schema

This directory contains JSON Schema files for validating FFRD Land Cover STAC Catalog, Collection, and Item objects.

## Overview

The FFRD Land Cover STAC catalog organizes processed land cover data derived from the National Land Cover Database (NLCD) for hydrologic modeling applications. The schema structure supports:

- **Provenance tracking** for source data lineage
- **Production data** in Cloud Optimized GeoTIFF (COG) format
- **Classification tables** defining land cover classes and Manning's roughness coefficients
- **Mapping tiles** for web visualization

## Schema Files

| File | Description |
|------|-------------|
| [definitions.json](definitions.json) | Shared definitions referenced by all schemas |
| [catalog-schema.json](catalog-schema.json) | Root catalog validation |
| [provenance-collection-schema.json](provenance-collection-schema.json) | Provenance collection validation |
| [provenance-item-schema.json](provenance-item-schema.json) | Provenance item validation |
| [production-collection-schema.json](production-collection-schema.json) | Production collection validation |
| [production-item-schema.json](production-item-schema.json) | Production item validation |
| [classification-collection-schema.json](classification-collection-schema.json) | Classification collection validation |
| [classification-item-schema.json](classification-item-schema.json) | Classification item validation |
| [mapping-collection-schema.json](mapping-collection-schema.json) | Mapping collection validation |
| [mapping-item-schema.json](mapping-item-schema.json) | Mapping item validation |

## STAC Version

All schemas target **STAC 1.1.0** and use **JSON Schema draft/2020-12**.

## STAC Extensions

The land cover schemas incorporate the following STAC extensions:

| Extension | Version | Usage |
|-----------|---------|-------|
| [projection](https://stac-extensions.github.io/projection/v2.0.0/schema.json) | v2.0.0 | Coordinate reference systems (EPSG:5070, EPSG:3857) |
| [raster](https://stac-extensions.github.io/raster/v2.0.0/schema.json) | v2.0.0 | Band information for COG assets |
| [table](https://stac-extensions.github.io/table/v1.2.0/schema.json) | v1.2.0 | Classification lookup tables |
| [file](https://stac-extensions.github.io/file/v2.1.0/schema.json) | v2.1.0 | File size and checksums |
| [web-map-links](https://stac-extensions.github.io/web-map-links/v1.2.0/schema.json) | v1.2.0 | Tile layer configuration |

## Coordinate Reference Systems

| Collection | EPSG Code | Description |
|------------|-----------|-------------|
| Provenance, Production | 5070 | NAD83 / CONUS Albers Equal Area |
| Mapping | 3857 | WGS 84 / Web Mercator |

## Land Cover Classification

The schemas support the **Anderson Land Cover Classification System** as used by NLCD, with 16 primary land cover classes organized into 9 high-level categories:

| Category | NLCD Codes | Description |
|----------|------------|-------------|
| Water | 11 | Open Water |
| Developed | 21, 22, 23, 24 | Developed (Low to High Intensity) |
| Barren | 31 | Barren Land |
| Forest | 41, 42, 43 | Deciduous, Evergreen, Mixed Forest |
| Shrubland | 52 | Shrub/Scrub |
| Herbaceous | 71, 72 | Grassland, Herbaceous |
| Planted/Cultivated | 81, 82 | Pasture, Cultivated Crops |
| Wetlands | 90, 95 | Woody Wetlands, Emergent Herbaceous Wetlands |

## Manning's Roughness Coefficients

Classification items include Manning's n-values for hydrologic modeling:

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

## Usage

### Python Example with jsonschema

```python
import json
from jsonschema import validate, ValidationError

# Load schema
with open('production-item-schema.json') as f:
    schema = json.load(f)

# Load item to validate
with open('../example-collection/landcover/production/full-resolution/item-1201/item.json') as f:
    item = json.load(f)

# Validate
try:
    validate(instance=item, schema=schema)
    print("✓ Item is valid")
except ValidationError as e:
    print(f"✗ Validation error: {e.message}")
```

### Referencing Definitions

All schemas reference shared definitions from `definitions.json`:

```json
{
  "properties": {
    "hu4_code": {
      "$ref": "definitions.json#/$defs/hu4_code"
    }
  }
}
```

## Key Definitions

### hu4_code
4-digit USGS Hydrologic Unit Code identifying the watershed:
```json
{
  "type": "string",
  "pattern": "^[0-9]{4}$"
}
```

### landcover_class
High-level land cover categories:
- Water, Ice/Snow, Developed, Barren, Forest, Shrubland, Herbaceous, Planted/Cultivated, Wetlands

### roughness_coefficient
Manning's n-value with uncertainty bounds:
```json
{
  "n_nominal": 0.035,
  "n_lower": 0.030,
  "n_upper": 0.040
}
```

### classification_system
Supported classification systems:
- `Anderson Level I`
- `Anderson Level II`
- `NLCD`
- `Custom`

## Catalog Structure

```
landcover/
├── catalog.json                    → catalog-schema.json
├── provenance/
│   ├── collection.json             → provenance-collection-schema.json
│   └── item-{hu4}/
│       └── item.json               → provenance-item-schema.json
├── production/
│   ├── collection.json             → production-collection-schema.json
│   ├── full-resolution/
│   │   ├── collection.json         → production-collection-schema.json
│   │   └── item-{hu4}/
│   │       └── item.json           → production-item-schema.json
│   └── low-resolution/
│       ├── collection.json         → production-collection-schema.json
│       └── item-{hu4}/
│           └── item.json           → production-item-schema.json
├── classification/
│   ├── collection.json             → classification-collection-schema.json
│   └── item-{name}/
│       └── item.json               → classification-item-schema.json
└── mapping/
    ├── collection.json             → mapping-collection-schema.json
    ├── full-resolution/
    │   ├── collection.json         → mapping-collection-schema.json
    │   └── items/
    │       └── *.json              → mapping-item-schema.json
    └── low-resolution/
        ├── collection.json         → mapping-collection-schema.json
        └── items/
            └── *.json              → mapping-item-schema.json
```

## Differences from Terrain Schema

The Land Cover schema differs from the Terrain schema in several key ways:

| Aspect | Terrain | Land Cover |
|--------|---------|------------|
| Data Type | Continuous elevation (Float32) | Categorical classification (Uint8) |
| Unique Collection | Validation | Classification |
| Key Properties | `gsd`, `vertical_accuracy` | `class_count`, `classification_system` |
| Roughness | N/A | Manning's n-values per class |
| Band Data | `elevation`, `slope`, `aspect` | `landcover` |

## Related Resources

- [STAC Specification](https://stacspec.org/)
- [JSON Schema](https://json-schema.org/)
- [NLCD Land Cover](https://www.mrlc.gov/data/nlcd-land-cover-conus)
- [Manning's Roughness Coefficients](https://www.fhwa.dot.gov/engineering/hydraulics/pubs/06086/hec14ch04.cfm)

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2025-01 | Initial schema release |
