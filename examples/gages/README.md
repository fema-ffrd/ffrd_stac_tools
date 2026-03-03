# FFRD Gages STAC Catalog

## Overview

Each USGS monitoring location is represented as a single **STAC Item** within a STAC Collection. Items are sourced from the [USGS Water Data for the Nation (NWIS)](https://waterdata.usgs.gov/) OGC API and augmented with FFRD project metadata, statistical frequency analyses, and derived data assets.

The catalog structure is:
- **Catalog** (`catalog.json`) — root catalog linking to the gages collection
- **Collection** (`gages/collection.json`) — groups all gage items for the watershed
- **Items** (`gages/{site_no}/{site_no}.json`) — one item per USGS monitoring location

Item IDs match the USGS site number (e.g., `06693800`).

## Folder Structure

```
gages/
├── catalog.json                          # Root STAC catalog
└── gages/
    ├── collection.json                   # Gage collection for the watershed
    ├── all_gages_ams.pq                  # Combined AMS table for all gages
    ├── all_gages_time_range.pq           # Combined time range summary for all gages
    ├── gages.geojson                     # Point layer of all gages in the collection
    └── {site_no}/                        # One folder per gage
        ├── {site_no}.json                # STAC Item
        ├── {site_no}-ams.pq              # Annual Maxima Series (AMS)
        ├── {site_no}-ams.png             # AMS time series plot
        ├── {site_no}-ams-seasonal.png    # AMS seasonality plot
        ├── {site_no}-ams-lpiii.png       # Log-Pearson III flood frequency curve plot
        ├── {site_no}-flow-stats.pq       # USGS daily flow statistics
        ├── {site_no}-flow-stats.png      # Flow statistics / FDC plot
        ├── {site_no}-rating-curve.csv    # Stage-discharge rating curve
        ├── {site_no}-rating-curve.png    # Rating curve plot
        ├── {site_no}-field-measurements-flow.csv    # Discrete discharge measurements
        └── {site_no}-field-measurements-stage.csv   # Discrete stage measurements
```

---

## Creating a Gage STAC Item

### Geometry

Gage items use a **Point** geometry at the monitoring location coordinates.

| Field | Type | Description |
|-------|------|-------------|
| `geometry.type` | `"Point"` | Location of the USGS monitoring station |
| `geometry.coordinates` | `[lon, lat]` | WGS84 longitude and latitude |
| `bbox` | `[lon, lat, lon, lat]` | Same point repeated for Point geometry |

### Required Properties

| Property | Type | Source | Description |
|----------|------|--------|-------------|
| `datetime` | datetime | Authored | ISO 8601 datetime of record creation or last retrieval |
| `start_datetime` | datetime | USGS NWIS | Start of continuous daily streamflow record (ISO 8601) |
| `end_datetime` | datetime | USGS NWIS | End of continuous daily streamflow record (ISO 8601) |
| `version` | string | Authored | Semantic version (e.g., `"1.0.0"`) |
| `proj:code` | string | — | `"EPSG:4326"` |
| `site_retrieved` | datetime | Authored | ISO 8601 date and time the USGS data was fetched |

### USGS Gage Properties (`usgs_gage:` namespace)

Sourced from the USGS NWIS OGC API (`monitoring-locations` and `time-series-metadata` endpoints):

| Property | Type | Description |
|----------|------|-------------|
| `usgs_gage:monitoring_id` | string | USGS monitoring location ID (e.g., `"USGS-06693800"`) |
| `usgs_gage:station_name` | string | Official USGS station name |
| `usgs_gage:state_code` | string | Two-digit FIPS state code |
| `usgs_gage:state_name` | string | State name |
| `usgs_gage:county_code` | string | Three-digit FIPS county code |
| `usgs_gage:county_name` | string | County name |
| `usgs_gage:site_type_code` | string | `"ST"` (stream), `"LK"` (lake), etc. |
| `usgs_gage:site_type` | string | Human-readable site type |
| `usgs_gage:huc12` | string | 12-digit HUC containing the gage |
| `usgs_gage:basin_code` | string | USGS water resources region code |
| `usgs_gage:district_code` | string | USGS district code |
| `usgs_gage:drain_area_sqmi` | number | Drainage area upstream of the gage (sq mi) |
| `usgs_gage:altitude_ft` | number | Gage datum elevation above sea level (ft) |
| `usgs_gage:altitude_accuracy_ft` | number | Vertical accuracy of the gage altitude (ft) |
| `usgs_gage:altitude_method_code` | string | Method used to determine altitude |
| `usgs_gage:altitude_method_name` | string | Description of altitude determination method |
| `usgs_gage:vertical_datum` | string | `"NAVD88"`, `"NGVD29"`, etc. |
| `usgs_gage:horizontal_datum` | string | `"NAD83"`, `"NAD27"`, etc. |
| `usgs_gage:time_zone` | string | Local standard time zone abbreviation |
| `usgs_gage:uses_daylight_savings` | boolean | Whether daylight saving time is observed |
| `daily_values` | object | `{ "begin_date": "YYYY-MM-DD", "end_date": "YYYY-MM-DD" }` |

### Gage Properties (`gage:` namespace)

FFRD-specific operational and calibration flags:

| Property | Type | Description |
|----------|------|-------------|
| `gage:source` | string[] | Data source(s): `["USGS"]` |
| `gage:huc4` | string | 4-digit Hydrologic Unit Code |
| `gage:huc10` | string or null | 10-digit HUC if available |
| `gage:is_daily_streamflow` | boolean or null | Whether the gage has a daily streamflow record |
| `gage:is_daily_stage` | boolean or null | Whether the gage has a daily stage record |
| `gage:is_instantaneous_streamflow` | boolean or null | Whether instantaneous (IV) streamflow is available |
| `gage:reporting_interval` | string or null | Reporting interval for instantaneous data |
| `gage:flooding_source` | string or null | Flooding source body (if applicable) |

### Calibration Properties (`calibration:` namespace)

| Property | Type | Description |
|----------|------|-------------|
| `calibration:used` | boolean or null | Whether this gage was used for model calibration |
| `calibration:notes` | string or null | Calibration notes or qualifications |
| `calibration:category` | string or null | Calibration category/tier |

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
| `projection` | v1.2.0 | `proj:code` on item |
| `file` | v2.1.0 | `file:values` on AMS asset |
| `table` | v1.2.0 | `table:columns` on tabular assets |
| `version` | v1.2.0 | `version` field |

---

## Assets

All assets are stored locally within the gage folder. Use relative `./` hrefs.

### Required Assets

| Key | Type | Role(s) | File Pattern | Description |
|-----|------|---------|--------------|-------------|
| `flow_stats` | `application/x-parquet` | `data` | `{site_no}-flow-stats.pq` | USGS daily streamflow statistics (mean, median, min, max, percentiles by month) |
| `annual_maxima_series` | `application/x-parquet` | `data` | `{site_no}-ams.pq` | Annual Maxima Series for flood frequency analysis; embed Log-Pearson III estimates for standard return periods (2, 5, 10, 25, 50, 100, 500-yr) in `file:values` |

### Recommended Assets

| Key | Type | Role(s) | File Pattern | Description |
|-----|------|---------|--------------|-------------|
| `flow_statistics_plot` | `image/png` | `thumbnail` | `{site_no}-flow-stats.png` | Flow duration curve and statistics visualization |
| `ams_plot` | `image/png` | `thumbnail` | `{site_no}-ams.png` | Annual maximum peak flow time series plot |
| `ams_seasons_plot` | `image/png` | `thumbnail` | `{site_no}-ams-seasonal.png` | Seasonality plot of annual maximum events |
| `ams_LPIII_plot` | `image/png` | `thumbnail` | `{site_no}-ams-lpiii.png` | Log-Pearson Type III flood frequency curve (Bulletin 17C) |
| `rating_curve` | `text/csv` | `data` | `{site_no}-rating-curve.csv` | Stage-discharge rating table (gage height → discharge) |
| `rating_curve_plot` | `image/png` | `thumbnail`, `overview` | `{site_no}-rating-curve.png` | Rating curve visualization |
| `field_measurements_flow` | `text/csv` | `data` | `{site_no}-field-measurements-flow.csv` | Discrete field measurements of discharge (cfs) used to calibrate the active rating |
| `field_measurements_stage` | `text/csv` | `data` | `{site_no}-field-measurements-stage.csv` | Discrete field measurements of gage height (ft) |

#### Flow Statistics Table Schema (`flow_stats`)

| Column | Type | Description |
|--------|------|-------------|
| `statistic_cd` | str | USGS statistic code (e.g., `00001`=max, `00003`=mean) |
| `statistic_nm` | str | Human-readable statistic name |
| `value_cfs` | float | Streamflow statistic value (cfs) |
| `site_no` | str | USGS station number |

#### Annual Maxima Series Table Schema (`annual_maxima_series`)

| Column | Type | Description |
|--------|------|-------------|
| `year` | int | Water year of the annual peak |
| `peak_va` | float | Annual maximum peak streamflow (cfs) |
| `peak_dt` | str | Date of annual peak (ISO 8601) |
| `site_no` | str | USGS station number |

Include flood frequency estimates in `file:values` on the `annual_maxima_series` asset, one entry per return period (2, 5, 10, 25, 50, 100, 500 years).

#### Rating Curve Table Schema

| Column | Type | Description |
|--------|------|-------------|
| `indep_var` | float | Gage height / stage (ft) |
| `dep_var` | float | Discharge (cfs) |
| `shift` | float | Rating shift applied (ft); `0` if none |
| `point_type` | str | `M`=measured, `E`=extended beyond record |
| `curve_no` | str | USGS rating revision number |

---

## Links

| `rel` | Description |
|-------|-------------|
| `root` | Points to the root `catalog.json` |
| `collection` | Points to `collection.json` |
| `parent` | Points to `collection.json` |
| `self` | Points to the item own `.json` |
| `via` | USGS NWIS site page and OGC API endpoints for the monitoring location |
| `related` | Related USGS NLDI, continuous, daily, and field measurement queries |

USGS OGC API `via` links to include:

| Title | URL Template |
|-------|-------------|
| USGS NWIS Site Information | `https://waterdata.usgs.gov/nwis/inventory/?site_no={site_no}` |
| USGS NWIS Monitoring Location (OGC API) | `https://api.waterdata.usgs.gov/ogcapi/v0/collections/monitoring-locations/items/USGS-{site_no}` |
| USGS Time-Series Metadata — Daily (OGC API) | `https://api.waterdata.usgs.gov/ogcapi/v0/collections/time-series-metadata/items?...&monitoring_location_id=USGS-{site_no}` |
| USGS Daily Streamflow Records (OGC API) | `https://api.waterdata.usgs.gov/ogcapi/v0/collections/daily/items?...&monitoring_location_id=USGS-{site_no}` |
| USGS Continuous Streamflow — IV (OGC API) | `https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items?...&monitoring_location_id=USGS-{site_no}` |
| USGS Continuous Gage Height — IV (OGC API) | Same as above with `parameter_code=00065` |
| USGS Field Measurements (OGC API) | `https://api.waterdata.usgs.gov/ogcapi/v0/collections/field-measurements/items?...&monitoring_location_id=USGS-{site_no}` |
| NLDI Hydrologic Network Linked Data | `https://api.water.usgs.gov/nldi/linked-data/nwissite/USGS-{site_no}?f=json` |
| Water Data for the Nation — Monitoring Location Page | `https://waterdata.usgs.gov/monitoring-location/USGS-{site_no}` |

---

## Minimal Item Skeleton

```json
{
  "type": "Feature",
  "stac_version": "1.1.0",
  "id": "{site_no}",
  "geometry": { "type": "Point", "coordinates": [lon, lat] },
  "bbox": [lon, lat, lon, lat],
  "properties": {
    "datetime": "YYYY-MM-DDTHH:MM:SSZ",
    "start_datetime": "YYYY-MM-DDT00:00:00Z",
    "end_datetime": "YYYY-MM-DDT00:00:00Z",
    "version": "1.0.0",
    "proj:code": "EPSG:4326",
    "usgs_gage:monitoring_id": "USGS-{site_no}",
    "usgs_gage:station_name": "...",
    "usgs_gage:drain_area_sqmi": 0.0,
    "daily_values": { "begin_date": "YYYY-MM-DD", "end_date": "YYYY-MM-DD" },
    "site_retrieved": "YYYY-MM-DDTHH:MM:SS",
    "gage:source": ["USGS"],
    "gage:huc4": "XXXX",
    "gage:is_daily_streamflow": true,
    "calibration:used": null,
    "FFRD:project_title": "...",
    "FFRD:project_start": "YYYY",
    "FFRD:project_end": "YYYY",
    "FFRD:project_status": "started"
  },
  "stac_extensions": [
    "https://stac-extensions.github.io/file/v2.1.0/schema.json",
    "https://stac-extensions.github.io/projection/v1.2.0/schema.json",
    "https://stac-extensions.github.io/table/v1.2.0/schema.json",
    "https://stac-extensions.github.io/version/v1.2.0/schema.json"
  ],
  "assets": {
    "flow_stats": {
      "href": "./{site_no}-flow-stats.pq",
      "type": "application/x-parquet",
      "title": "Flow Statistics",
      "roles": ["data"],
      "table:columns": [
        { "name": "statistic_cd", "type": "str", "description": "USGS statistic code" },
        { "name": "statistic_nm", "type": "str", "description": "Statistic name" },
        { "name": "value_cfs",    "type": "float", "description": "Value (cfs)" },
        { "name": "site_no",      "type": "str", "description": "USGS station number" }
      ]
    },
    "annual_maxima_series": {
      "href": "./{site_no}-ams.pq",
      "type": "application/x-parquet",
      "title": "Annual Maxima Series (AMS)",
      "roles": ["data"],
      "file:values": [
        { "values": [2],   "summary": "2-year return period estimate (LPIII, cfs)" },
        { "values": [10],  "summary": "10-year return period estimate (LPIII, cfs)" },
        { "values": [100], "summary": "100-year return period estimate (LPIII, cfs)" },
        { "values": [500], "summary": "500-year return period estimate (LPIII, cfs)" }
      ],
      "table:columns": [
        { "name": "year",    "type": "int",   "description": "Water year" },
        { "name": "peak_va", "type": "float", "description": "Annual max discharge (cfs)" },
        { "name": "peak_dt", "type": "str",   "description": "Date of peak (ISO 8601)" },
        { "name": "site_no", "type": "str",   "description": "USGS station number" }
      ]
    }
  },
  "links": [
    { "rel": "via",        "href": "https://waterdata.usgs.gov/nwis/inventory/?site_no={site_no}", "title": "USGS NWIS Site Information" },
    { "rel": "root",       "href": "../../catalog.json",    "type": "application/json" },
    { "rel": "collection", "href": "../collection.json",    "type": "application/json" },
    { "rel": "parent",     "href": "../collection.json",    "type": "application/json" },
    { "rel": "self",       "href": "./{site_no}.json",      "type": "application/geo+json" }
  ],
  "collection": "gages"
}
```
