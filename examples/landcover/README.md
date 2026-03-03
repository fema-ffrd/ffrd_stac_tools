# FFRD Land Cover STAC Catalog

## Overview

Each land cover dataset is represented as a single **STAC Item** organized by **HUC4 watershed**. Items contain production land cover rasters used to derive Manning's roughness coefficients for hydraulic and hydrologic modeling, web-optimized mapping tiles, the classification lookup table, and source provenance documentation.

Item IDs follow the convention `landcover-{watershed}-{hu4}` (e.g., `landcover-trinity-1201`).

## Folder Structure

```
landcover/
├── catalog.json                              # Root STAC catalog
├── validate_stac.py                          # Validation helper script
├── shared/
│   └── ffrd-job-aid-landcover-processing.json   # Modeling standards job aid
└── landcover-{watershed}-{hu4}/
    └── item.json                             # STAC Item for the watershed
        data/
        ├── landcover_{hu4}_10m.tif                    # Production raster — 10 m, EPSG:5070
        ├── landcover_{hu4}_10m_thumbnail.png          # Thumbnail — 10 m
        ├── landcover_{hu4}_10m_metadata.json          # Processing metadata — 10 m
        ├── landcover_{hu4}_30m.tif                    # Production raster — 30 m, EPSG:5070
        ├── landcover_{hu4}_30m_thumbnail.png          # Thumbnail — 30 m
        ├── landcover_{hu4}_30m_metadata.json          # Processing metadata — 30 m
        ├── nlcd_classification_table.json             # Manning n lookup table
        ├── provenance_table.json                      # Source dataset lineage
        ├── study_boundary.geojson                     # HU4 study area polygon
        └── tiles/{hu4}/
            ├── landcover_tiles_10m.tif                # Mapping COG — 10 m, EPSG:3857
            ├── tile_index_10m.geojson                 # Tile index — 10 m
            ├── landcover_tiles_30m.tif                # Mapping COG — 30 m, EPSG:3857
            └── tile_index_30m.geojson                 # Tile index — 30 m
```

---

## Creating a Land Cover STAC Item

### Geometry

Land cover items use a **Polygon** geometry representing the bounding extent of the watershed.

| Field | Type | Description |
|-------|------|-------------|
| `geometry.type` | `"Polygon"` | Bounding polygon of the HU4 watershed |
| `geometry.coordinates` | `[[[lon,lat], ...]]` | Clockwise ring of bounding vertices |
| `bbox` | `[min_lon, min_lat, max_lon, max_lat]` | Bounding box of the watershed |

### Required Properties

| Property | Type | Source | Description |
|----------|------|--------|-------------|
| `title` | string | Authored | `"Land Cover Datasets - {Watershed Name} (HU4 {hu4})"` |
| `description` | string | Authored | Summary of classification system, source dataset, resolutions, and intended use |
| `datetime` | datetime | Source | Representative datetime of the source dataset (e.g., `"2021-06-01T00:00:00Z"` for NLCD 2021) |
| `start_datetime` | datetime | Source data | Start of source dataset time window (ISO 8601) |
| `end_datetime` | null or datetime | Source data | End of source dataset time window; `null` if open-ended |
| `created` | datetime | Authored | STAC record creation date |
| `updated` | datetime | Authored | STAC record last modified date |
| `version` | string | Authored | Semantic version (e.g., `"1.0.0"`) |
| `proj:epsg` | integer | — | `5070` (NAD83 / Conus Albers, primary production CRS) |

### Land Cover-Specific Properties

| Property | Type | Description |
|----------|------|-------------|
| `hu4` | string | 4-digit Hydrologic Unit Code (e.g., `"1201"`) |
| `hu_name` | string | Watershed name (e.g., `"San Jacinto"`) |
| `classification_system` | string | `"Anderson Land Cover Classification System"` |
| `source_dataset` | string | Primary source dataset (e.g., `"NLCD 2021"`) |
| `source_count` | integer | Number of source datasets used |
| `authority_localities` | string[] | Government level of sources: `"national agency"`, `"state agency"`, etc. |
| `class_count` | integer | Number of distinct land cover classes |
| `min_resolution_m` | number | Finest resolution in meters (e.g., `10`) |
| `max_resolution_m` | number | Coarsest resolution in meters (e.g., `30`) |
| `processing_status` | string | `"completed"`, `"in-progress"` |
| `storage_size_gb` | number | Approximate total size of all assets (GB) |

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
| `projection` | v2.0.0 | `proj:epsg`, `proj:transform`, `proj:shape` on raster assets |
| `raster` | v2.0.0 | `raster:bands` on classification rasters |
| `file` | v2.1.0 | `file:size`, `file:checksum` on local assets |
| `table` | v1.2.0 | `table:columns`, `table:row_count` on tabular assets |
| `storage` | v2.0.0 | `storage:platform`, `storage:region`, `storage:tier` |
| `version` | v1.2.0 | `version` field |
| `scientific` | v1.0.0 | `sci:citation` |
| `web-map-links` | v1.2.0 | Web tile link metadata |

---

## Assets

### Production Rasters (EPSG:5070 — H&H Modeling)

| Key | Type | Role(s) | GSD | Description |
|-----|------|---------|-----|-------------|
| `landcover_full_res` | COG GeoTIFF | `data`, `visual` | 10 m | 10-meter classification raster in NAD83 Conus Albers |
| `landcover_full_res_thumbnail` | `image/png` | `thumbnail` | 10 m | Rendered color thumbnail |
| `landcover_full_res_metadata` | `application/json` | `metadata` | 10 m | Per-class pixel statistics and processing provenance |
| `landcover_low_res` | COG GeoTIFF | `data`, `visual` | 30 m | 30-meter classification raster in NAD83 Conus Albers |
| `landcover_low_res_thumbnail` | `image/png` | `thumbnail` | 30 m | Rendered color thumbnail |
| `landcover_low_res_metadata` | `application/json` | `metadata` | 30 m | Per-class pixel statistics and processing provenance |

Raster band definition for all classification rasters:

| Band | Data Type | Unit | NoData | Description |
|------|-----------|------|--------|-------------|
| `landcover_class` | `uint8` | classification | `0` | Anderson Land Cover Classification code from NLCD |

Include `raster:bands`, `proj:epsg`, `proj:transform`, `proj:shape`, `gsd`, `classification_system`, and `source_dataset` on each raster asset.  
Include `file:size` and `file:checksum` on local files.

### Mapping Rasters (EPSG:3857 — Web Visualization)

| Key | Type | Role(s) | GSD | Description |
|-----|------|---------|-----|-------------|
| `mapping_full_res_cog` | COG GeoTIFF | `data` | 10 m | Web Mercator COG for tile rendering (zoom 8–14) |
| `mapping_full_res_tile_index` | `application/geo+json` | `metadata` | 10 m | Spatial index of all zoom 8–14 XYZ tiles |
| `mapping_full_res_xyz_tiles` | `image/png` | `tiles` | 10 m | XYZ tile service URL template — `{z}/{x}/{y}.png` |
| `mapping_low_res_cog` | COG GeoTIFF | `data` | 30 m | Web Mercator COG for overview mapping (zoom 6–12) |
| `mapping_low_res_tile_index` | `application/geo+json` | `metadata` | 30 m | Spatial index of all zoom 6–12 XYZ tiles |
| `mapping_low_res_xyz_tiles` | `image/png` | `tiles` | 30 m | XYZ tile service URL template — `{z}/{x}/{y}.png` |

Include `tiling_scheme` (`"WebMercatorQuad"`), `min_zoom`, `max_zoom`, `tile_count`, and `tile_size` on each mapping asset.

### Classification & Provenance

| Key | Type | Role(s) | Description |
|-----|------|---------|-------------|
| `classification_table` | `application/json` | `metadata`, `data` | NLCD-to-Anderson classification lookup table with nominal, lower-bound, and upper-bound Manning's *n* values for all 16 classes |
| `provenance_table` | `application/json` | `metadata`, `provenance` | Source dataset lineage table (managing authority, survey/release dates, CRS, resolution, accessibility) |
| `study_boundary` | `application/geo+json` | `extent`, `data` | HU4 study area polygon used to clip source data |
| `modeling_guidance` | `application/json` | `metadata`, `documentation` | FFRD land cover processing job aid (relative path to `../shared/`) |

#### Classification Table Schema

| Column | Type | Description |
|--------|------|-------------|
| `landcover_code` | integer | NLCD land cover code |
| `landcover_class` | string | Anderson Land Cover Classification label |
| `code_description` | string | Detailed description of the class |
| `nominal_mannings_roughness` | float | Default Manning's *n* for hydraulic modeling |
| `lower_bound_mannings_roughness` | float | Lower-bound Manning's *n* from literature |
| `upper_bound_mannings_roughness` | float | Upper-bound Manning's *n* from literature |

---

## Links

| `rel` | Description |
|-------|-------------|
| `root` | Points to `catalog.json` |
| `parent` | Points to `catalog.json` |
| `self` | Points to the item own `item.json` |
| `derived_from` | Source data portals (MRLC / NLCD) |
| `via` | Authoritative source portal |
| `related` | Related model items (HEC-RAS, HEC-HMS); mark with `"_placeholder": true` when not yet available |

---

## Minimal Item Skeleton

```json
{
  "stac_version": "1.1.0",
  "type": "Feature",
  "id": "landcover-{watershed}-{hu4}",
  "geometry": {
    "type": "Polygon",
    "coordinates": [[[min_lon, min_lat], [max_lon, min_lat], [max_lon, max_lat], [min_lon, max_lat], [min_lon, min_lat]]]
  },
  "bbox": [min_lon, min_lat, max_lon, max_lat],
  "properties": {
    "title": "Land Cover Datasets - {Watershed} (HU4 {hu4})",
    "description": "...",
    "datetime": "YYYY-MM-DDT00:00:00Z",
    "start_datetime": "YYYY-01-01T00:00:00Z",
    "end_datetime": null,
    "created": "YYYY-MM-DDT00:00:00Z",
    "updated": "YYYY-MM-DDT00:00:00Z",
    "version": "1.0.0",
    "proj:epsg": 5070,
    "hu4": "XXXX",
    "hu_name": "Watershed Name",
    "classification_system": "Anderson Land Cover Classification System",
    "source_dataset": "NLCD 2021",
    "class_count": 16,
    "min_resolution_m": 10,
    "max_resolution_m": 30,
    "processing_status": "completed",
    "FFRD:project_title": "...",
    "FFRD:project_start": "YYYY",
    "FFRD:project_end": "YYYY",
    "FFRD:project_status": "started",
    "sci:citation": "Multi-Resolution Land Characteristics Consortium (MRLC). NLCD 2021. https://www.mrlc.gov/"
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
    "landcover_full_res": {
      "href": "./data/landcover_{hu4}_10m.tif",
      "type": "image/tiff; application=geotiff; profile=cloud-optimized",
      "title": "Full Resolution Land Cover Classification Raster (10 m)",
      "roles": ["data", "visual"],
      "proj:epsg": 5070,
      "gsd": 10,
      "raster:bands": [{ "name": "landcover_class", "data_type": "uint8", "nodata": 0, "unit": "classification" }],
      "file:size": 0,
      "storage:platform": "aws-s3",
      "storage:region": "us-east-1",
      "storage:tier": "STANDARD",
      "storage:requester_pays": false
    },
    "classification_table": {
      "href": "./data/nlcd_classification_table.json",
      "type": "application/json",
      "title": "NLCD Default Classification Lookup Table",
      "roles": ["metadata", "data"]
    }
  },
  "links": [
    { "rel": "root",   "href": "../../catalog.json", "type": "application/json" },
    { "rel": "parent", "href": "../../catalog.json", "type": "application/json" },
    { "rel": "self",   "href": "./item.json",         "type": "application/json" }
  ]
}
```
