# Terrain Catalog - New HUC4 Watershed Structure

## Overview

The terrain catalog has been redesigned to organize DEM data by **HUC4 watersheds** (Hydrologic Unit Code, 4-digit level). This provides intuitive navigation aligned with natural drainage boundaries and hydrologic modeling workflows.

## Structure

```
terrain/
├── catalog.json                              # Root catalog
└── terrain-huc4-YYYY/                        # HUC4 watershed collection (e.g., 1201 = San Jacinto)
    ├── collection.json                       # Watershed-level metadata & provenance
    ├── mapping/                              # Web Mercator DEMs for visualization
    │   ├── collection.json                   # Collection stats & metadata
    │   ├── low-resolution/                   # 10m GSD
    │   │   └── item.json                     # Consolidated DEM item
    │   └── full-resolution/                  # 0.5-3.0m GSD
    │       └── item.json                     # Consolidated DEM item
    ├── production/                           # NAD83 Albers DEMs for modeling
    │   ├── collection.json                   # Validation stats & metadata
    │   ├── low-resolution/                   # 10m GSD with validation
    │   │   └── item.json                     # Consolidated DEM item
    │   └── full-resolution/                  # 0.5-3.0m GSD with validation
    │       └── item.json                     # Consolidated DEM item
    └── shared/                               # Shared resources
        ├── study_boundary.geojson            # FFRD study limits
        ├── data_extraction_boundary.geojson  # DEM processing extent
        ├── terrain-processing-report.pdf     # Technical documentation
        └── *.py                              # Processing scripts
```

## Key Design Principles

### 1. Watershed-Based Organization
- Each **HUC4 watershed** gets its own collection (e.g., `terrain-huc4-1201` for San Jacinto)
- Aligns with hydrologic modeling boundaries
- Enables watershed-specific queries and analysis

### 2. Product Type Hierarchy
- **Mapping DEMs**: Web Mercator (EPSG:3857) for web visualization and mapping applications
- **Production DEMs**: NAD83 Conus Albers (EPSG:5070) for hydrologic/hydraulic modeling
- Each product type has full-resolution and low-resolution variants

### 3. Consolidated Assets
Each DEM item includes **all relevant assets**:

**Mapping Items:**
- DEM raster file(s) (COG format)
- Virtual raster (VRT) for mosaics
- Tile index (if tiled)
- Thumbnail visualization
- Processing document
- Provenance table & layer
- Extraction boundary

**Production Items:**
All mapping assets **plus**:
- Validation points layer (847 points at hydraulic structures)
- Variance statistics table (RMSE by structure type)

### 4. Metadata Preservation
Provenance and validation metadata from original separate collections are preserved:

**From `provenance/item-1201`:**
- 12 DEM sources
- Authority localities (county, state, national)
- Source dates and URIs
- Resolution range (0.5-3.0m)
- Spatial boundary layer

**From `validation/item-1201`:**
- 847 validation points
- 8 hydraulic structure classifiers
- RMSE: 0.23 ft (full-res), 1.87 ft (low-res)
- Valid %: 94.6% (full-res), 78.2% (low-res)
- Point-level variance data

**From `mapping/collection_statistics`:**
- Coverage area: 12,500 km²
- Tile count: 4,096 (low-res), 18,432 (full-res)
- Elevation range: 0.5 - 425.2 ft
- Storage: 2.4 GB (low-res), 8.7 GB (full-res)

## Example: San Jacinto Watershed (HUC4: 1201)

### Collection Hierarchy
1. **terrain-huc4-1201/collection.json**
   - Watershed-level metadata
   - Provenance assets at collection level (shared by all products)
   - Links to mapping & production child collections

2. **terrain-huc4-1201/mapping/collection.json**
   - Web Mercator DEM collection
   - Embedded collection statistics
   - Links to USGS 3DEP, H-GAC LiDAR providers

3. **terrain-huc4-1201/production/collection.json**
   - NAD83 Albers DEM collection
   - Validation summary statistics
   - Links to HCFCD, validation methodology

### Item Structure
Each resolution variant (4 items total) consolidates:
- DEM data (raster, VRT, tile index, thumbnail)
- Processing documentation
- Provenance tracking (table + spatial layer)
- Validation data (production items only)

## Benefits

### vs. Previous Data-Type Organization
| Aspect | Old Structure | New Structure |
|--------|--------------|---------------|
| **Organization** | By data type (provenance, validation, mapping, production) | By watershed (HUC4), then product type |
| **Provenance** | Separate collection | Assets within each DEM item |
| **Validation** | Separate collection | Assets within production items |
| **Discoverability** | Fragmented across 4 collections | Complete in watershed collection |
| **Query Pattern** | "Find all validation for area X" requires cross-collection | Single watershed query returns everything |
| **Scalability** | Add collections for each watershed | Add HUC4 collections (clean hierarchy) |

### STAC Best Practices

- **Items represent spatiotemporal data**: Each DEM is a discrete item with complete metadata
- **Collections organize related items**: Watershed → product type → resolution
- **Assets are comprehensive**: All data/metadata for an item in one place
- **Relationships are clear**: Parent/child links maintain hierarchy
- **Metadata inheritance**: Shared provenance at collection level, specific validation at item level

## Validation

All 26 STAC files validate successfully:

- 1 root catalog
- 1 HUC4 collection (terrain-huc4-1201)
- 2 product collections (mapping, production)
- 4 consolidated items (2 mapping, 2 production)
- 2 shared boundary files

## Migration Path

To add a new watershed:
1. Create `terrain-huc4-YYYY` collection
2. Add mapping collection with 2 items (low/full resolution)
3. Add production collection with 2 items (low/full resolution)
4. Create shared folder with boundaries and documentation
5. Update root catalog with child link

## File Locations

**New HUC4 Structure:**
- `examples/terrain/terrain-huc4-1201/collection.json` 
- `examples/terrain/terrain-huc4-1201/mapping/collection.json` 
- `examples/terrain/terrain-huc4-1201/mapping/low-resolution/item.json` 
- `examples/terrain/terrain-huc4-1201/mapping/full-resolution/item.json` 
- `examples/terrain/terrain-huc4-1201/production/collection.json` 
- `examples/terrain/terrain-huc4-1201/production/low-resolution/item.json` 
- `examples/terrain/terrain-huc4-1201/production/full-resolution/item.json` 
- `examples/terrain/terrain-huc4-1201/shared/study_boundary.geojson` 
- `examples/terrain/terrain-huc4-1201/shared/data_extraction_boundary.geojson` 

**Legacy Structure (retained for reference):**
- `examples/terrain/provenance/` - Original provenance collection
- `examples/terrain/validation/` - Original validation collection  
- `examples/terrain/mapping/` - Original mapping collection
- `examples/terrain/production/` - Original production collection

## STAC Extensions Used

- **Projection v2.0.0**: CRS metadata (EPSG codes, WKT2)
- **Raster v2.0.0**: Band statistics, data types, nodata values
- **Version v1.2.0**: Version tracking
- **File v2.1.0**: File sizes, checksums
- **Table v1.2.0**: Tabular asset schemas (provenance, validation, tile index)
- **Scientific v1.0.0**: Citations and publications

## References

- STAC Specification: https://stacspec.org
- Collection Best Practices: https://github.com/radiantearth/stac-spec/blob/master/best-practices.md
- FFRD Job Aid: Terrain Data Processing and Quality Standards
- Harris County Flood Control District: https://www.hcfcd.org
- USGS 3D Elevation Program: https://www.usgs.gov/3d-elevation-program
