# FFRD STAC Catalog Examples

This folder contains example STAC catalogs for five types of geospatial datasets managed under the FFRD (Flood Frequency for Regional Design) workflow. Each catalog provides a complete, validated set of STAC Item definitions for a watershed or region.

---

## Catalog Types

| Type | ID Convention | Geometry | Source | README |
|------|--------------|----------|--------|--------|
| [Dams](#dams) | `dam-nid-{state}{nid_id}` | Point | National Inventory of Dams (NID) | [dams/README.md](dams/README.md) |
| [Gages](#gages) | `{site_no}` | Point | USGS Water Data for the Nation (NWIS) | [gages/README.md](gages/README.md) |
| [Land Cover](#land-cover) | `landcover-{watershed}-{hu4}` | Polygon | NLCD 2021 | [landcover/README.md](landcover/README.md) |
| [Levees](#levees) | `levee-nld-{system_id}` | Point | National Levee Database (NLD) | [levees/README.md](levees/README.md) |
| [Terrain](#terrain) | `terrain-{watershed}-{hu4}` | Polygon | Multiple LiDAR/survey sources | [terrain/README.md](terrain/README.md) |

All catalogs use **STAC 1.1.0**, and items are GeoJSON `Feature` objects.

---

## Dams

**Source**: [National Inventory of Dams (NID)](https://nid.sec.usace.army.mil/)  
**Geometry**: Point at the dam structure location  
**Properties namespace**: `nid:`, `FFRD:`

Each item documents a single dam structure including design parameters, operational records, and risk classification. Items may include links to inspection reports, modification history, and operational stage-storage-discharge curves in DSS format.

See [dams/README.md](dams/README.md) for the full attribute and asset reference.

---

## Gages

**Source**: [USGS Water Data for the Nation (NWIS)](https://waterdata.usgs.gov/)  
**Geometry**: Point at the monitoring station  
**Properties namespace**: `usgs_gage:`, `gage:`, `calibration:`, `FFRD:`

Each item documents a single USGS stream gage including frequency analysis products (AMS, Log-Pearson III), flow statistics, and stage-discharge rating curves. Items provide structured links to all corresponding USGS OGC API endpoints.

See [gages/README.md](gages/README.md) for the full attribute and asset reference.

---

## Land Cover

**Source**: [NLCD 2021](https://www.mrlc.gov/national-land-cover-database-nlcd-2021)  
**Geometry**: Polygon (HUC4 watershed extent)  
**Properties namespace**: `FFRD:`

Each item covers a 4-digit HUC watershed and provides classified land cover rasters (10m production at EPSG:5070, 30m summary, and web-optimized mappings at EPSG:3857), a Manning's roughness lookup table by class code, and an XYZ tile service URL for visualization.

See [landcover/README.md](landcover/README.md) for the full attribute and asset reference.

---

## Levees

**Source**: [National Levee Database (NLD)](https://levees.sec.usace.army.mil/)  
**Geometry**: Point (system centroid) with full footprint extent in `bbox`  
**Properties namespace**: `nld:`, `FFRD:`

Each item documents a single levee system including geometry layers (levee centerline, protected area footprint), hazard classification, accreditation status, and inspection records. API-hosted NLD endpoints are included as `via` links alongside locally stored Parquet and GeoJSON files.

See [levees/README.md](levees/README.md) for the full attribute and asset reference.

---

## Terrain

**Source**: Multiple LiDAR and survey sources (NED, QL1/QL2 LiDAR, etc.)  
**Geometry**: Polygon (HUC4 watershed extent)  
**Properties namespace**: `FFRD:`

Each item covers a 4-digit HUC watershed and provides a full suite of terrain products: production DEMs in EPSG:5070 at full and reduced resolution (COG + VRT), web mapping COGs and tile indices at EPSG:3857, validation statistics (RMSE, valid point percentages), and provenance tables documenting source datasets and acquisition dates.

See [terrain/README.md](terrain/README.md) for the full attribute and asset reference.

---

## Common Conventions

### STAC Extensions

All items share a common set of STAC extensions:

| Extension | Version | Purpose |
|-----------|---------|---------|
| `projection` | v2.0.0 | CRS information on items and assets |
| `file` | v2.1.0 | File size, checksum, and value enumerations |
| `table` | v1.2.0 | Column schemas on Parquet/CSV assets |
| `version` | v1.2.0 | `version` field on all items |
| `scientific` | v1.0.0 | `sci:citation` on data sources |
| `storage` | v2.0.0 | Cloud storage tier annotations on S3 assets |

Raster-based catalogs (terrain, landcover) additionally use:

| Extension | Version | Purpose |
|-----------|---------|---------|
| `raster` | v2.0.0 | Band statistics, data type, nodata on COG assets |
| `web-map-links` | v1.2.0 | XYZ tile service `href` templates |

### Cloud Storage

Assets hosted on AWS S3 include:

```json
"storage:platform": "aws",
"storage:region": "us-east-1",
"storage:tier": "STANDARD",
"storage:requester_pays": false
```

### Validation

Each catalog type includes a `validate_stac.py` script: it checks that all items conform to the corresponding JSON schema in [`schemas/`](../schemas/) and validates each cataloged asset link.

Run validation for a catalog type:

```bash
python examples/dams/validate_stac.py
python examples/gages/validate_stac.py
python examples/landcover/validate_stac.py
python examples/levees/validate_stac.py
python examples/terrain/validate_stac.py
```
