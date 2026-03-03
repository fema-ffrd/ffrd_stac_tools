# FFRD Dams STAC Catalog

## Overview

Each dam is represented as a single flat **STAC Item** within the catalog. Items are sourced from the [National Inventory of Dams (NID)](https://nid.usace.army.mil/) and augmented with FFRD project metadata, derived structural datasets, rating curves, risk summaries, and links to operational time-series data.

Item IDs follow the convention `dam-nid-{state}{nid_id}` (e.g., `dam-nid-tx00008`).

## Folder Structure

```
dams/
├── catalog.json                    # Root STAC catalog
├── validate_stac.py                # Validation helper script
├── shared/
│   └── ffrd-job-aid-dam-modeling.json   # Shared modeling guidance document
└── dam-nid-{id}/
    └── item.json                   # STAC Item for the dam
```

---

## Creating a Dam STAC Item

### Geometry

| Field | Type | Description |
|-------|------|-------------|
| `type` | `"Feature"` | Fixed value |
| `geometry.type` | `"Point"` | Lat/lon of the dam structure |
| `geometry.coordinates` | `[lon, lat]` | From NID `longitude` / `latitude` fields |
| `bbox` | `[lon, lat, lon, lat]` | Same point repeated for Point geometry |

### Required Properties

| Property | Type | Source | Description |
|----------|------|--------|-------------|
| `title` | string | NID | Dam name and reservoir name |
| `description` | string | Authored | Summary of the dam, operator, purpose, and associated datasets |
| `datetime` | null | — | Set to `null`; use `start_datetime` / `end_datetime` instead |
| `start_datetime` | datetime | NID `yearCompleted` | ISO 8601, year the dam was completed |
| `end_datetime` | null | — | Set to `null` for operational dams |
| `created` | datetime | Authored | Date the STAC record was first created |
| `updated` | datetime | Authored | Date the STAC record was last modified |
| `version` | string | Authored | Semantic version of the item (e.g., `"1.0.0"`) |
| `proj:epsg` | integer | — | `4326` (WGS84) |

### NID Properties (`nid:` namespace)

Sourced directly from the NID API (`/api/dams/{federal_id}/inventory`):

| Property | Type | Description |
|----------|------|-------------|
| `nid:federal_id` | string | NID unique identifier (e.g., `"TX00008"`) |
| `nid:dam_name` | string | Official dam name |
| `nid:owner` | string | Owning organization |
| `nid:owner_type` | string | `Federal`, `State`, `Local`, `Private` |
| `nid:primary_purpose` | string | Primary operational purpose |
| `nid:all_purposes` | string[] | All operational purposes |
| `nid:operational_status` | string | `Active`, `Removed`, etc. |
| `nid:year_completed` | integer | Year of original construction |
| `nid:dam_height_ft` | number | Maximum dam height (ft) |
| `nid:hydraulic_height_ft` | number | Hydraulic head height (ft) |
| `nid:structural_height_ft` | number | Total structural height (ft) |
| `nid:dam_length_ft` | number | Crest length of the dam (ft) |
| `nid:dam_type` | string | Primary material (e.g., `"Earth"`) |
| `nid:core_type` | string | Internal core material |
| `nid:foundation_type` | string[] | Foundation material types |
| `nid:spillway_type` | string | Spillway type (e.g., `"Uncontrolled"`) |
| `nid:spillway_width_ft` | number | Spillway width (ft) |
| `nid:drainage_area_sqmi` | number | Drainage area (square miles) |
| `nid:max_storage_acre_ft` | number | Maximum pool storage (acre-ft) |
| `nid:normal_storage_acre_ft` | number | Conservation pool storage (acre-ft) |
| `nid:surface_area_acres` | number | Reservoir surface area at normal pool (acres) |
| `nid:river` | string | River or stream name |
| `nid:city` | string | Nearest city |
| `nid:county` | string | County name |
| `nid:state` | string | State name |
| `nid:fema_region` | string | FEMA administrative region |
| `nid:usace_district` | string | USACE district responsible for inspection |
| `nid:inspection_date` | date | Date of the most recent inspection |
| `nid:inspection_frequency_years` | integer | Required inspection interval |
| `nid:eap_last_revised` | date | Last revision date of the Emergency Action Plan |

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
| `nid_inventory` | `application/json` | `metadata`, `general-info` | Full NID dam inventory record from the NID REST API. Also include key `nid:` properties directly on this asset object. |

### Recommended Assets

| Key | Type | Role(s) | Description |
|-----|------|---------|-------------|
| `nid_outlet_gates` | `application/json` | `data`, `structural-info` | Outlet gate and discharge structure specifications from NID API |
| `nid_modifications` | `application/json` | `metadata`, `structural-info`, `provenance` | Historical modification records from NID API |
| `nid_associated_structures` | `application/json` | `data`, `structural-info` | Associated dikes, levees, and auxiliary structures |
| `nid_data_source` | `application/json` | `metadata`, `provenance` | Data provenance and steward information from NID API |
| `nid_risk_inventory` | `application/json` | `data`, `risk-assessment` | External risk classification (hazard potential, DSAC rating) |
| `usace_water_data` | `text/html` | `data`, `timeseries` | USACE Water Control web page for real-time pool and release data |
| `structural_data` | `application/x-parquet` | `data`, `structural-info` | Physical and hydraulic characteristics (dimensions, materials) |
| `rating_curves` | `application/x-parquet` | `data`, `rating-curves` | Elevation-storage-discharge relationships |
| `risk_assessment_summary` | `application/json` | `metadata`, `risk-assessment` | Risk classification rationale and potential failure modes |
| `operational_records_dss` | `application/octet-stream` | `data`, `timeseries` | Historical pool elevations, releases, and inflows in HEC-DSS format |
| `dam_safety_modifications` | `text/html` | `metadata`, `documentation` | Public webpage for ongoing dam safety projects |
| `modeling_guidance` | `application/json` | `metadata`, `documentation` | Shared FFRD modeling job aid (relative path to `../shared/`) |
| `rating_curves_plot` | `image/png` | `overview`, `visualization` | Elevation-storage and elevation-discharge plot |

### Asset Schema Conventions

- External (API) assets: use the full URL as `href`; no `file:size` or `storage:` fields are required
- Local files: include `file:size` (bytes), `storage:platform`, `storage:region`, `storage:tier`, and `storage:requester_pays`
- Placeholder assets not yet populated: include `"_placeholder": true` and a `TODO` href

---

## Links

| `rel` | Description |
|-------|-------------|
| `root` | Points to `catalog.json` |
| `parent` | Points to `catalog.json` |
| `self` | Points to the item's own `item.json` |
| `related` | Related model items (HEC-RAS, HEC-HMS); mark with `"_placeholder": true` when not yet available |

---

## Minimal Item Skeleton

```json
{
  "stac_version": "1.1.0",
  "type": "Feature",
  "id": "dam-nid-{state}{nid_id}",
  "geometry": { "type": "Point", "coordinates": [lon, lat] },
  "bbox": [lon, lat, lon, lat],
  "properties": {
    "title": "Dam Name (Reservoir Name)",
    "description": "...",
    "datetime": null,
    "start_datetime": "YYYY-01-01T00:00:00Z",
    "end_datetime": null,
    "created": "YYYY-MM-DDT00:00:00Z",
    "updated": "YYYY-MM-DDT00:00:00Z",
    "version": "1.0.0",
    "proj:epsg": 4326,
    "nid:federal_id": "STXXXXX",
    "nid:dam_name": "...",
    "FFRD:project_title": "...",
    "FFRD:project_start": "YYYY",
    "FFRD:project_end": "YYYY",
    "FFRD:project_status": "started",
    "sci:citation": "U.S. Army Corps of Engineers (USACE). National Inventory of Dams (NID). https://nid.usace.army.mil/"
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
    "nid_inventory": {
      "href": "https://nid.sec.usace.army.mil/api/dams/{NID_ID}/inventory",
      "type": "application/json",
      "title": "NID Dam Inventory Data",
      "roles": ["metadata", "general-info"]
    }
  },
  "links": [
    { "rel": "root",   "href": "../catalog.json", "type": "application/json" },
    { "rel": "parent", "href": "../catalog.json", "type": "application/json" },
    { "rel": "self",   "href": "./item.json",      "type": "application/geo+json" }
  ]
}
```

## Migration Path from v1

To convert existing v1 items to v2 structure:
1. Split combined item into separate items
2. Assign correct coordinates to each item
3. Set independent temporal extents
4. Add USGS API links to gage items
5. Add NID API links to infrastructure item
6. Create collection.json for the dam
7. Update catalog to reference dam collection

## Validation

All STAC objects validated successfully:
- ✓ Catalog (1)
- ✓ Collection (1 - Trinity Dam)
- ✓ Items (4 - infrastructure, 2 gages, 1 survey)

Run validation:
```bash
cd dams-levees-v2
python validate_stac.py
```

## Next Steps

1. Add more dams as collections
2. Implement STAC API server to enable dynamic queries
3. Create helper scripts to generate gage items from USGS API
4. Add provenance tracking for data lineage
5. Integrate with HEC-DSS reading tools for time series extraction
