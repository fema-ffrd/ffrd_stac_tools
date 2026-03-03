# FFRD Levees STAC Catalog

## Overview

Each levee system is represented as a single flat **STAC Item** within the catalog. Items are sourced from the [National Levee Database (NLD)](https://levees.sec.usace.army.mil/) and augmented with FFRD project metadata, structural datasets, risk summaries, and links to NLD API endpoints. All associated data files are stored flat alongside `item.json`.

Item IDs follow the convention `levee-nld-{system_id}` (e.g., `levee-nld-1605561001`).

## Folder Structure

```
levees/
├── catalog.json                                      # Root STAC catalog
├── validate_stac.py                                  # Validation helper script
├── shared/                                           # Shared documentation
│   ├── ffrd_job_aid_modeling_levees.pdf
│   └── ffrd_job_aid_data_capture_requirements.pdf
└── levee-nld-{system_id}/
    ├── item.json                                     # STAC Item with all metadata
    ├── levee_{id}_structural_info.parquet
    ├── levee_{id}_risk_assessment.parquet
    ├── levee_{id}_segments.geojson
    ├── levee_{id}_protected_area.geojson
    ├── levee_{id}_inspection_summary.json
    ├── levee_{id}_accreditation.json          (if FEMA accredited)
    └── levee_{id}_profile.png
```

---

## Creating a Levee STAC Item

### Geometry

The primary item geometry is a **Point** representing the centroid of the levee system for catalog indexing. Use the `bbox` field to capture the full spatial extent of the levee alignment.

| Field | Type | Description |
|-------|------|-------------|
| `geometry.type` | `"Point"` | Centroid of the levee system |
| `geometry.coordinates` | `[lon, lat]` | Approximate center of the system |
| `bbox` | `[min_lon, min_lat, max_lon, max_lat]` | Bounding box of the full levee alignment |

### Required Properties

| Property | Type | Source | Description |
|----------|------|--------|-------------|
| `title` | string | NLD | Official levee system name |
| `description` | string | Authored | Summary of the system including location, waterway, operator, and purpose |
| `datetime` | null | — | Set to `null`; use `start_datetime` / `end_datetime` instead |
| `start_datetime` | datetime | NLD / record | ISO 8601 approximate date of original construction |
| `end_datetime` | null | — | Set to `null` for active systems |
| `created` | datetime | Authored | Date the STAC record was first created |
| `updated` | datetime | Authored | Date the STAC record was last modified |
| `version` | string | Authored | Semantic version (e.g., `"1.0.0"`) |
| `proj:epsg` | integer | — | `4326` (WGS84) |

### NLD Properties (`nld:` namespace)

Sourced from the NLD API (`/api-local/system/{system_id}/detail`):

| Property | Type | Description |
|----------|------|-------------|
| `nld:system_id` | string | Unique NLD system identifier (e.g., `"1605561001"`) |
| `nld:system_name` | string | Official system name |
| `nld:waterway` | string | Water body the levee protects against |
| `nld:flood_source` | string | Primary flooding source |
| `nld:system_length_miles` | number | Total length of the levee system (miles) |
| `nld:levee_length_miles` | number | Length of earthen/structural levee (miles) |
| `nld:floodwall_length_miles` | number | Length of floodwall component (miles); `null` if none |
| `nld:leveed_area_sqmi` | number | Area protected by the system (sq mi) |
| `nld:population_protected` | integer | Population within the leveed area |
| `nld:structures_protected` | integer | Number of structures protected |
| `nld:financial_risk` | number | Estimated financial exposure ($) |
| `nld:is_federal` | boolean | Whether the system is federally recognized |
| `nld:owner` | string | Owning organization |
| `nld:sponsor` | string | Sponsoring organization |
| `nld:sponsor_types` | string | Type of sponsoring entity |
| `nld:primary_purpose` | string | Primary function (e.g., `"Flood Risk Reduction"`) |
| `nld:operational_status` | string | `"Active"`, `"Inactive"`, etc. |
| `nld:accredited` | boolean | FEMA accreditation status |
| `nld:fema_accreditation_rating` | string | FEMA accreditation classification label |
| `nld:fema_accreditation_date` | date | Date FEMA accreditation was granted |
| `nld:lsac_rating` | string | Levee Safety Action Classification rating |
| `nld:overtopping_ace` | string | Annual chance exceedance of overtopping |
| `nld:segment_count` | integer | Number of segments in the system |
| `nld:state` | string | State name |
| `nld:counties` | string[] | Counties encompassed by the system |
| `nld:city` | string | Primary city served |
| `nld:fema_region` | string | FEMA administrative region |
| `nld:usace_district` | string | USACE district overseeing the system |
| `nld:huc4` | string | HUC4 watershed name |
| `nld:data_updated` | datetime | ISO 8601 date of the NLD record last update |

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
| `projection` | v2.0.0 | `proj:epsg` on item |
| `file` | v2.1.0 | `file:size` on local assets |
| `table` | v1.2.0 | `table:row_count` on tabular assets |
| `version` | v1.2.0 | `version` field |
| `scientific` | v1.0.0 | `sci:citation` |
| `storage` | v2.0.0 | `storage:platform`, `storage:region`, `storage:tier` on cloud assets |

---

## Assets

### Required Assets

| Key | Type | Role(s) | Description |
|-----|------|---------|-------------|
| `nld_system_info` | `application/json` | `metadata`, `general-info` | Full NLD system metadata from the NLD REST API |

### Recommended Assets

**NLD API assets** (external; no `file:size` or `storage:` fields required):

| Key | Type | Role(s) | Description |
|-----|------|---------|-------------|
| `nld_segments` | `application/json` | `data`, `structural-info` | Individual levee segment details from NLD |
| `nld_route` | `application/json` | `data`, `vector` | Spatial alignment of the levee system |
| `nld_leveed_areas` | `application/json` | `data`, `vector` | Geographic boundaries of protected areas |
| `nld_leveed_areas_geojson` | `application/geo+json` | `data`, `vector` | GeoJSON representation of protected areas |
| `nld_external_risk` | `application/json` | `data`, `risk-assessment` | External risk assessment data |
| `nld_high_level_risk` | `application/json` | `data`, `risk-assessment` | High-level risk screening results |
| `nld_screenings` | `application/json` | `data`, `risk-assessment` | Levee screening assessment records |

**Local file assets** (include `file:size`, `storage:platform`, `storage:region`, `storage:tier`, `storage:requester_pays`):

| Key | Type | Role(s) | File Name Pattern |
|-----|------|---------|-------------------|
| `structural_information` | `application/x-parquet` | `data`, `structural-info` | `levee_{id}_structural_info.parquet` |
| `risk_data` | `application/x-parquet` | `data`, `risk-assessment` | `levee_{id}_risk_assessment.parquet` |
| `segments_geojson` | `application/geo+json` | `data`, `vector` | `levee_{id}_segments.geojson` |
| `protected_area_boundary` | `application/geo+json` | `data`, `vector` | `levee_{id}_protected_area.geojson` |
| `inspection_summary` | `application/json` | `metadata`, `inspection` | `levee_{id}_inspection_summary.json` |
| `accreditation_docs` | `application/json` | `metadata`, `accreditation` | `levee_{id}_accreditation.json` (if applicable) |
| `system_profile` | `image/png` | `overview`, `visualization` | `levee_{id}_profile.png` |
| `modeling_guidance` | `application/pdf` | `metadata`, `documentation` | Relative path to `../shared/ffrd_job_aid_modeling_levees.pdf` |
| `data_capture_requirements` | `application/pdf` | `metadata`, `documentation` | Relative path to `../shared/ffrd_job_aid_data_capture_requirements.pdf` |

---

## Links

| `rel` | Description |
|-------|-------------|
| `root` | Points to `catalog.json` |
| `parent` | Points to `catalog.json` |
| `self` | Points to the item own `item.json` |
| `related` | Related model items (HEC-RAS, HEC-HMS); mark with `"_placeholder": true` when not yet available |

---

## Minimal Item Skeleton

```json
{
  "stac_version": "1.1.0",
  "type": "Feature",
  "id": "levee-nld-{system_id}",
  "geometry": { "type": "Point", "coordinates": [lon, lat] },
  "bbox": [min_lon, min_lat, max_lon, max_lat],
  "properties": {
    "title": "Levee System Name",
    "description": "...",
    "datetime": null,
    "start_datetime": "YYYY-01-01T00:00:00Z",
    "end_datetime": null,
    "created": "YYYY-MM-DDT00:00:00Z",
    "updated": "YYYY-MM-DDT00:00:00Z",
    "version": "1.0.0",
    "proj:epsg": 4326,
    "nld:system_id": "XXXXXXXXXX",
    "nld:system_name": "...",
    "FFRD:project_title": "...",
    "FFRD:project_start": "YYYY",
    "FFRD:project_end": "YYYY",
    "FFRD:project_status": "started",
    "sci:citation": "U.S. Army Corps of Engineers (USACE). National Levee Database (NLD). https://levees.sec.usace.army.mil/"
  },
  "stac_extensions": [
    "https://stac-extensions.github.io/projection/v2.0.0/schema.json",
    "https://stac-extensions.github.io/file/v2.1.0/schema.json",
    "https://stac-extensions.github.io/table/v1.2.0/schema.json",
    "https://stac-extensions.github.io/version/v1.2.0/schema.json",
    "https://stac-extensions.github.io/scientific/v1.0.0/schema.json",
    "https://stac-extensions.github.io/storage/v2.0.0/schema.json"
  ],
  "assets": {
    "nld_system_info": {
      "href": "https://levees.sec.usace.army.mil/api-local/system/{system_id}/detail",
      "type": "application/json",
      "title": "NLD System Information",
      "roles": ["metadata", "general-info"],
      "nld:system_id": "{system_id}"
    }
  },
  "links": [
    { "rel": "root",   "href": "../catalog.json", "type": "application/json" },
    { "rel": "parent", "href": "../catalog.json", "type": "application/json" },
    { "rel": "self",   "href": "./item.json",      "type": "application/geo+json" }
  ]
}
```
