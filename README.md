# OGC Web Services by Example

[![ci](https://github.com/amirhosseinkhosrojerdi/ogc-web-services/actions/workflows/ci.yml/badge.svg)](https://github.com/amirhosseinkhosrojerdi/ogc-web-services/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![GeoServer 2.27](https://img.shields.io/badge/GeoServer-2.27-1b6f9c)
![License: all rights reserved](https://img.shields.io/badge/license-all%20rights%20reserved-lightgrey)

Notebooks for the OGC standards behind spatial data
infrastructures (**WMS, WMTS, WFS and OGC API – Features**) using real public
services from Spain's National Geographic Institute (IGN) and a local
**GeoServer** that publishes a PostGIS database.

![IGN base map from WMS with air-quality layers from GeoServer](docs/img/wms_overlay.png)

Every request is shown as the plain URL it really is, then parsed with Python.

## Notebooks

| # | Notebook | What it shows |
|---|---|---|
| 01 | [WMS](notebooks/01_wms.ipynb) | `GetCapabilities` with OWSLib, `GetMap` from two servers stacked, `GetFeatureInfo` (HTML and JSON), the EPSG:4326 axis-order trap |
| 02 | [WMTS](notebooks/02_wmts.ipynb) | tile matrix sets, scale denominator and the 0.28 mm pixel, computing tile row/column, `GetTile` mosaic, WMS vs WMTS |
| 03 | [WFS](notebooks/03_wfs.ipynb) | `DescribeFeatureType`, `GetFeature` as GeoJSON with reprojection, ECQL and FES 2.0 filters, spatial `DWITHIN`, client-side rendering |
| 04 | [OGC API – Features](notebooks/04_ogc_api_features.ipynb) | landing page, collections, items, paging and bbox on the pygeoapi demo; mapping to WFS operations |

## Publishing your own services with GeoServer

[`geoserver/`](geoserver/) starts PostGIS with the air-quality database from
[spatial-database-design](https://github.com/amirhosseinkhosrojerdi/spatial-database-design)
and a GeoServer instance, then configures everything through the **REST API** with no clicking in the admin UI:

```bash
docker compose -f geoserver/docker-compose.yml up -d
python geoserver/publish.py
# WMS  http://localhost:8080/geoserver/airquality/wms?service=WMS&request=GetCapabilities
# WFS  http://localhost:8080/geoserver/airquality/wfs?service=WFS&request=GetCapabilities
```

`publish.py` creates the workspace, the PostGIS data store and four layers, and
uploads two **SLD** styles:
[`station_status.sld`](geoserver/styles/station_status.sld) (rule-based
symbology with a filter and labels) and
[`district_outline.sld`](geoserver/styles/district_outline.sld).
If port 8080 is busy, set `GEOSERVER_PORT=8088` before `docker compose` and
`GEOSERVER_URL=http://localhost:8088/geoserver` for the notebooks.

## The `ogcws` helper module

Small, dependency-free functions used by the notebooks and covered by tests:

```python
from ogcws import wms_getmap_url, wfs_getfeature_url, wmts_tile_index, lonlat_to_tile

wms_getmap_url("https://www.ign.es/wms-inspire/ign-base", ["IGNBaseTodo"],
               bbox=(-0.08, 39.96, -0.005, 40.01), crs="EPSG:4326")
# → ...&CRS=EPSG:4326&BBOX=39.96,-0.08,40.01,-0.005...   (lat/lon order handled for you)
```

| Function | Purpose |
|---|---|
| `wms_getmap_url`, `wms_getfeatureinfo_url` | WMS 1.3.0 KVP requests with correct axis order |
| `wfs_getfeature_url` | WFS 2.0.0 `GetFeature` with bbox, ECQL filter, paging, reprojection |
| `scale_denominator`, `wmts_tile_index` | WMTS tile-matrix arithmetic |
| `lonlat_to_tile`, `tile_bounds` | Web Mercator (XYZ) tiles |

## Run it

```bash
git clone https://github.com/amirhosseinkhosrojerdi/ogc-web-services.git
cd ogc-web-services
python -m venv .venv && source .venv/bin/activate
pip install -e ".[notebooks,dev]"
pytest                      # unit tests for ogcws
jupyter lab notebooks/
```

Notebooks 01, 02 and 04 call public services over the internet; 01 and 03 also
need the local GeoServer.

## Cheat sheet

| | WMS | WMTS | WFS | OGC API – Features |
|---|---|---|---|---|
| Returns | rendered image | pre-rendered tiles | vector features | vector features |
| Style decided by | server (SLD) | server, fixed | client | client |
| Main request | `GetMap` | `GetTile` | `GetFeature` | `GET /collections/{id}/items` |
| Encoding | KVP | KVP, REST | KVP, XML POST | REST + JSON, OpenAPI |
| Good for | dynamic maps | fast base maps | analysis, editing (WFS-T) | modern web and apps |

## Data and credits

Base maps and administrative units © Instituto Geográfico Nacional de España
(CC BY 4.0). OGC API demo: pygeoapi project. Air-quality data are synthetic.

## License

Copyright (c) 2026 Amirhossein Khosrojerdi. All rights reserved.
The code is public so it can be read and learned from; it is not licensed for
reuse. See [LICENSE](LICENSE).
