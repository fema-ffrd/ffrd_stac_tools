# FFRD Terrain STAC Catalog

## Overview

Each terrain dataset is represented as a single **STAC Item** organized by **HUC4 watershed**. Items contain all production DEMs (for hydraulic/hydrologic modeling), mapping DEMs (for web visualization), provenance documentation, and validation results for a given watershed.

Item IDs follow the convention `terrain-{watershed}-{hu4}` (e.g., `terrain-trinity-1201`).

## Folder Structure

```
terrain/
├── catalog.json                              # Root STAC catalog
├── validate_stac.py                          # Validation helper script
├── shared/
│   ├── data_extraction_boundary.geojson      # Study area extraction boundary
│   ├── terrain-processing-report.pdf         # Processing technical report
│   └── ffrd-job-aid-terrain-processing.json  # Modeling standards job aid
└── terrain-{watershed}-{hu4}/
    └── item.json                             # STAC Item for the watershed
        data/
        ├── terrain-{hu4}-production-full.tif     # Production DEM, full res (0.5–3.0 m), EPSG:5070
        ├── terrain-{hu4}-production-full.vrt     # VRT mosaic for full-res production DEM
        ├── terrain-{hu4}-production-10m.tif      # Production DEM, low res (10 m), EPSG:5070
        ├── terrain-{hu4}-production-10m.vrt      # VRT mosaic for low-res production DEM
        ├── terrain-{hu4}-mapping-full.tif         # Mapping DEM, full res, EPSG:3857
        ├── terrain-{hu4}-mapping-full.vrt
        ├── terrain-{hu4}-mapping-10m.tif          # Mapping DEM, low res, EPSG:3857
        ├── terrain-{hu4}-mapping-10m.vrt
        ├── thumbnail_*_production_full.png       # Hillshade thumbnails
        ├── thumbnail_*_production_low.png
        ├── thumbnail_*_mapping_full.png
        ├── thumbnail_*_mapping_low.png
        ├── dem_provenance_table.json              # Source DEM lineage table
        ├── dem_provenance_layer.geojson           # Source DEM spatial extents
        ├── study_boundary.geojson                 # HU4 study area polygon
        ├── validation_points.geojson              # Hydraulic structure validation points
        ├── variance_table_full_res.csv            # Validation stats - full resolution
        ├── tile_index_{hu4}_mapping_full.geojson  # Web tile index - full resolution
        └── tile_index_{hu4}_mapping_low.geojson   # Web tile index - low resolution
```

---

## Creating a Terrain STAC Item

### Geometry

Terrain items use a **Polygon** geometry representing the bounding extent of the watershed.

| Field | Type | Description |
|-------|------|-------------|
| `geometry.type` | `"Polygon"` | Bounding polygon of the HU4 watershed extent |
| `geometry.coordinates` | `[[[lon,lat], ...]]` | Clockwise ring of bounding vertices |
| `bbox` | `[min_lon, min_lat, max_lon, max_lat]` | Bounding box of the watershed |

### Required Properties

| Property | Type | Source | Description |
|----------|------|--------|-------------|
| `title` | string | Authored | `"Terrain Datasets - {Watershed Name} (HU4: {hu4})"` |
| `description` | string | Authored | Summary of the DEM products, source count, resolutions, validation results |
| `datetime` | null | — | Set to `null`; use `start_datetime` / `end_datetime` instead |
| `start_datetime` | datetime | Source data | Earliest survey date among DEM sources (ISO 8601) |
| `end_datetime` | datetime | Source data | Latest survey date among DEM sources (ISO 8601) |
| `created` | datetime | Authored | STAC record creation date |
| `updated` | datetime | Authored | STAC record last modified date |
| `version` | string | Authored | Semantic version (e.g., `"1.0.0"`) |
| `proj:epsg` | integer | — | `5070` (NAD83 / Conus Albers, primary production CRS) |
| `proj:vertical_datum` | string | — | `"NAVD88"` |
| `proj:vertical_units` | string | — | `"US Survey Feet"` |

### Terrain-Specific Properties

| Property | Type | Description |
|----------|------|-------------|
| `hu4` | string | 4-digit Hydrologic Unit Code (e.g., `"1201"`) |
| `hu_name` | string | Watershed name (e.g., `"San Jacinto"`) |
| `source_count` | integer | Number of distinct DEM sources used to build the mosaic |
| `authority_localities` | string[] | Government levels of DEM sources: `"county/parish"`, `"state agency"`, `"national agency"` |
| `min_source_resolution_m` | number | Finest source DEM resolution (meters) |
| `max_source_resolution_m` | number | Coarsest source DEM resolution (meters) |
| `min_elevation` | number | Minimum elevation in production DEM (US Survey Feet) |
| `max_elevation` | number | Maximum elevation in production DEM (US Survey Feet) |
| `processing_status` | string | `"completed"`, `"in-progress"` |

### Validation Properties (Production Items)

| Property | Type | Description |
|----------|------|-------------|
| `validation_point_count` | integer | Total number of hydraulic structure validation points |
| `point_classifiers` | string[] | Structure types sampled: dam crown/toe, levee crown/toe, culvert crown/toe, bridge crown, rip-rap toe |
| `accuracy_tolerance` | number | Vertical accuracy threshold in US Survey Feet (e.g., `0.5`) |
| `full_resolution_rmse` | number | RMSE for full-resolution DEM (ft) |
| `full_resolution_valid_pct` | number | % of validation points within tolerance — full resolution |
| `low_resolution_rmse` | number | RMSE for 10 m DEM (ft) |
| `low_resolution_valid_pct` | number | % of validation points within tolerance — low resolution |
| `validation_status` | string | `"completed"`, `"pending"` |

### FFRD Properties (`FFRD:` namespace)

| Property | Type | Description |
|----------|------|-------------|
| `FFRD:project_title` | string | FFRD watershed project name (e.g., `"trinity"`) |
| `FFRD:project_start` | string | Project start year |
| `FFRD:project_end` | string | Project end year |
| `FFRD:project_status` | string | `"started"`, `"completed"` |

### STAC Extensions Used

| Extension | Version | Purpose |
|-----------|---------|---------|
| `projection` | v2.0.0 | `proj:epsg`, `proj:transform`, `proj:shape` |
| `raster` | v2.0.0 | `raster:bands` on raster assets |
| `file` | v2.1.0 | `file:size` on local assets |
| `table` | v1.2.0 | `table:columns`, `table:row_count` on tabular assets |
| `storage` | v2.0.0 | `storage:platform`, `storage:region`, `storage:tier` |
| `version` | v1.2.0 | `version` field |
| `scientific` | v1.0.0 | `sci:citation` |
| `web-map-links` | v1.2.0 | Web tile link metadata |

---

## Assets

### Production DEMs (EPSG:5070 — Primary H&H Modeling)

| Key | Type | Role(s) | GSD | Description |
|-----|------|---------|-----|-------------|
| `dem_full_res` | COG GeoTIFF | `data` | 0.5–3.0 m | Variable-resolution DEM preserving source detail |
| `dem_full_res_vrt` | `application/xml` | `data`, `overview` | — | GDAL VRT mosaic for full-res production DEM |
| `dem_full_res_thumbnail` | `image/png` | `thumbnail` | — | Hillshade visualization of full-res production DEM |
| `dem_low_res` | COG GeoTIFF | `data`, `overview` | 10 m | Resampled 10 m DEM for regional-scale modeling |
| `dem_low_res_vrt` | `application/xml` | `data`, `overview` | — | GDAL VRT mosaic for low-res production DEM |
| `dem_low_res_thumbnail` | `image/png` | `thumbnail` | — | Hillshade visualization of low-res production DEM |

Raster bands for all DEM assets:

| Band | Data Type | Unit | NoData |
|------|-----------|------|--------|
| `elevation` | `float32` | US Survey Feet | `-9999.0` |

Include `raster:bands` with `statistics` (min, max, mean, stddev, valid_percent) on each raster asset.

### Mapping DEMs (EPSG:3857 — Web Visualization)

| Key | Type | Role(s) | GSD | Description |
|-----|------|---------|-----|-------------|
| `mapping_full_res_raster` | COG GeoTIFF | `data` | 0.5–3.0 m | Web Mercator DEM for tile rendering (zoom 12–17) |
| `mapping_full_res_vrt` | `application/xml` | `data`, `overview` | — | VRT for full-res mapping DEM |
| `mapping_full_res_tile_index` | `application/geo+json` | `metadata`, `index` | — | Tile index for all zoom 12–17 tiles |
| `mapping_full_res_thumbnail` | `image/png` | `thumbnail` | — | Hillshade of full-res mapping DEM |
| `mapping_low_res_raster` | COG GeoTIFF | `data` | 10 m | Web Mercator DEM for overview mapping (zoom 10–14) |
| `mapping_low_res_vrt` | `application/xml` | `data`, `overview` | — | VRT for low-res mapping DEM |
| `mapping_low_res_tile_index` | `application/geo+json` | `metadata`, `index` | — | Tile index for all zoom 10–14 tiles |
| `mapping_low_res_thumbnail` | `image/png` | `thumbnail` | — | Hillshade of low-res mapping DEM |

Include `tiling_scheme`, `min_zoom`, `max_zoom`, `tile_count`, and `tile_size_pixels` on each mapping asset.

### Provenance & Validation

| Key | Type | Role(s) | Description |
|-----|------|---------|-------------|
| `provenance_table` | `application/json` | `metadata`, `data`, `provenance` | Source DEM metadata table (managing authority, survey dates, CRS, resolution, priority) |
| `provenance_layer` | `application/geo+json` | `data`, `metadata`, `provenance` | Spatial extents of source DEM datasets |
| `study_boundary` | `application/geo+json` | `metadata`, `extent` | HU4 study area polygon used for DEM extraction |
| `dem_extraction_boundary` | `application/geo+json` | `metadata`, `boundary` | Shared extraction boundary (relative path to `../shared/`) |
| `validation_points` | `application/geo+json` | `data`, `validation` | Hydraulic structure validation point layer |
| `full_resolution_variance_table` | `text/csv` | `validation`, `statistics` | RMSE and pass/fail stats by structure classifier — full resolution |
| `low_resolution_variance_table` | `text/csv` | `validation`, `statistics` | RMSE and pass/fail stats by structure classifier — low resolution |

### Documentation

| Key | Type | Role(s) | Description |
|-----|------|---------|-------------|
| `processing_document` | `application/pdf` | `documentation`, `metadata` | Terrain processing technical report (relative to `../shared/`) |
| `modeling_guidance` | `application/json` | `documentation` | FFRD terrain processing job aid (relative to `../shared/`) |

---

## Links

| `rel` | Description |
|-------|-------------|
| `root` | Points to `catalog.json` |
| `parent` | Points to `catalog.json` |
| `self` | Points to the item own `item.json` |
| `derived_from` | Source data portals (TNRIS, USGS 3DEP, etc.) |
| `related` | Related model items (HEC-RAS, HEC-HMS); mark with `"_placeholder": true` when not yet available |

---

## Minimal Item Skeleton

```json
{
  "stac_version": "1.1.0",
  "type": "Feature",
  "id": "terrain-{watershed}-{hu4}",
  "geometry": {
    "type": "Polygon",
    "coordinates": [[[min_lon, min_lat], [max_lon, min_lat], [max_lon, max_lat], [min_lon, max_lat], [min_lon, min_lat]]]
  },
  "bbox": [min_lon, min_lat, max_lon, max_lat],
  "properties": {
    "title": "Terrain Datasets - {Watershed} (HU4: {hu4})",
    "description": "...",
    "datetime": null,
    "start_datetime": "YYYY-MM-DDT00:00:00Z",
    "end_datetime": "YYYY-MM-DDT00:00:00Z",
    "created": "YYYY-MM-DDT00:00:00Z",
    "updated": "YYYY-MM-DDT00:00:00Z",
    "version": "1.0.0",
    "proj:epsg": 5070,
    "proj:vertical_datum": "NAVD88",
    "proj:vertical_units": "US Survey Feet",
    "hu4": "XXXX",
    "hu_name": "Watershed Name",
    "source_count": 0,
    "processing_status": "completed",
    "validation_point_count": 0,
    "validation_status": "completed",
    "FFRD:project_title": "...",
    "FFRD:project_start": "YYYY",
    "FFRD:project_end": "YYYY",
    "FFRD:project_status": "started",
    "sci:citation": "..."
  },
  "stac_extensions": [
    "https://stac-extensions.github.io/projection/v2.0.0/schema.json",
    "https://stac-extensions.github.io/raster/v2.0.0/schema.json",
    "https://stac-extensions.github.io/file/v2.1.0/schema.json",
    "https://stac-extensions.github.io/storage/v2.0.0/schema.json",
    "https://stac-extensions.github.io/table/v1.2.0/schema.json",
    "https://stac-extensions.github.io/version/v1.2.0/schema.json",
    "https://stac-extensions.github.io/scientific/v1.0.0/schema.json",
    "https://stac-extensions.github.io/web-map-links/v1.2.0/schema.json"
  ],
  "assets": {
    "dem_full_res": {
      "href": "./data/terrain-{hu4}-production-full.tif",
      "type": "image/tiff; application=geotiff; profile=cloud-optimized",
      "title": "Production DEM - Full Resolution",
      "roles": ["data"],
      "proj:epsg": 5070,
      "gsd": [0.5, 3.0],
      "vertical_datum": "NAVD88",
      "vertical_units": "US Survey Feet",
      "raster:bands": [{ "name": "elevation", "data_type": "float32", "unit": "US Survey Feet", "nodata": -9999.0 }],
      "file:size": 0,
      "storage:platform": "aws-s3",
      "storage:region": "us-east-1",
      "storage:tier": "STANDARD",
      "storage:requester_pays": false
    }
  },
  "links": [
    { "rel": "root",   "href": "../catalog.json", "type": "application/json" },
    { "rel": "parent", "href": "../catalog.json", "type": "application/json" },
    { "rel": "self",   "href": "./item.json",      "type": "application/geo+json" }
  ]
}
```
