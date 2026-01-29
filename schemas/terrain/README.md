# FFRD Terrain STAC JSON Schemas

This directory contains JSON Schema files for validating STAC (SpatioTemporal Asset Catalog) objects in the FFRD Terrain collection.

## Schema Files

| Schema File | Description | Validates |
|------------|-------------|-----------|
| [catalog-schema.json](catalog-schema.json) | Root catalog validation | `catalog.json` |
| [definitions.json](definitions.json) | Shared definitions (`$defs`) | Referenced by all schemas |
| [provenance-collection-schema.json](provenance-collection-schema.json) | Provenance collection | `provenance/collection.json` |
| [provenance-item-schema.json](provenance-item-schema.json) | Provenance items | `provenance/item-*/item.json` |
| [production-collection-schema.json](production-collection-schema.json) | Production collections | `production/**/collection.json` |
| [production-item-schema.json](production-item-schema.json) | Production DEM items | `production/**/item-*/item.json` |
| [validation-collection-schema.json](validation-collection-schema.json) | Validation collection | `validation/collection.json` |
| [validation-item-schema.json](validation-item-schema.json) | Validation items | `validation/item-*/item.json` |
| [mapping-collection-schema.json](mapping-collection-schema.json) | Mapping collections | `mapping/**/collection.json` |
| [mapping-item-schema.json](mapping-item-schema.json) | Mapping tile items | `mapping/**/items/*.json` |

## STAC Version

All schemas are designed for **STAC 1.1.0**.

## JSON Schema Version

Schemas use **JSON Schema draft/2020-12**.

## Usage

### Python with jsonschema

```python
import json
from jsonschema import validate, RefResolver
from pathlib import Path

# Load schema files
schema_dir = Path("schemas")
with open(schema_dir / "production-item-schema.json") as f:
    schema = json.load(f)

# Create resolver for $ref resolution
resolver = RefResolver(
    base_uri=f"file://{schema_dir.absolute()}/",
    referrer=schema
)

# Load and validate a STAC item
with open("production/low-resolution/item-1201/item.json") as f:
    item = json.load(f)

validate(instance=item, schema=schema, resolver=resolver)
print("Validation passed!")
```

### Command Line with ajv-cli

```bash
# Install ajv-cli
npm install -g ajv-cli

# Validate a STAC item
ajv validate -s schemas/production-item-schema.json \
             -r schemas/definitions.json \
             -d production/low-resolution/item-1201/item.json
```

### JavaScript/Node.js

```javascript
const Ajv = require('ajv');
const fs = require('fs');

const ajv = new Ajv({ allErrors: true });

// Load definitions first
const definitions = JSON.parse(fs.readFileSync('schemas/definitions.json'));
ajv.addSchema(definitions, 'definitions.json');

// Load and compile schema
const schema = JSON.parse(fs.readFileSync('schemas/production-item-schema.json'));
const validate = ajv.compile(schema);

// Validate item
const item = JSON.parse(fs.readFileSync('production/low-resolution/item-1201/item.json'));
const valid = validate(item);

if (!valid) {
    console.log(validate.errors);
} else {
    console.log('Validation passed!');
}
```

## Schema Structure

### Shared Definitions (definitions.json)

The `definitions.json` file contains reusable schema components:

- **stac_version**: STAC version constant (1.1.0)
- **provider**: STAC provider object
- **extent**: Spatial and temporal extent
- **link**: STAC link object
- **asset**: STAC asset object
- **geometry**: GeoJSON geometry (Polygon/MultiPolygon)
- **bbox**: Bounding box array
- **hu4_code**: 4-digit Hydrologic Unit code pattern
- **version**: Semantic version pattern
- **processing_status**: Processing status enumeration
- **projection_properties**: Projection extension properties
- **raster_band**: Raster band metadata
- **table_column**: Table extension column definition

### Collection-Specific Properties

| Collection | Key Properties |
|------------|---------------|
| Provenance | `source_count`, `authority_localities`, `min_resolution`, `max_resolution` |
| Production | `gsd`, `vertical_datum`, `vertical_units`, `min_elevation`, `max_elevation` |
| Validation | `validation_point_count`, `rmse_overall`, `percent_within_tolerance` |
| Mapping | `tiling_scheme`, `tile_size`, `min_zoom`, `max_zoom`, `tile_count` |

## STAC Extensions

These schemas validate the following STAC extensions:

| Extension | Version | Description |
|-----------|---------|-------------|
| [projection](https://stac-extensions.github.io/projection/v2.0.0/schema.json) | v2.0.0 | Coordinate reference system and transforms |
| [raster](https://stac-extensions.github.io/raster/v2.0.0/schema.json) | v2.0.0 | Raster band information |
| [file](https://stac-extensions.github.io/file/v2.1.0/schema.json) | v2.1.0 | File size and checksum |
| [table](https://stac-extensions.github.io/table/v1.2.0/schema.json) | v1.2.0 | Tabular data columns |
| [web-map-links](https://stac-extensions.github.io/web-map-links/v1.2.0/schema.json) | v1.2.0 | Web mapping tile links |

## Validation Requirements

### Required Links (Items)

All STAC items must include these link relations:
- `self` - Link to the item itself
- `root` - Link to the root catalog
- `parent` - Link to the parent collection
- `collection` - Link to the item's collection

### Required Links (Collections)

All STAC collections must include:
- `self` - Link to the collection itself
- `root` - Link to the root catalog
- `parent` - Link to the parent catalog/collection

### Projection Requirements

- **Production/Provenance/Validation**: EPSG:5070 (NAD83 / Conus Albers)
- **Mapping**: EPSG:3857 (Web Mercator)

## Contributing

When adding new schemas:

1. Add shared definitions to `definitions.json`
2. Reference definitions using `$ref: "definitions.json#/$defs/definition_name"`
3. Follow the naming convention: `{type}-{collection|item}-schema.json`
4. Update this README with the new schema information
