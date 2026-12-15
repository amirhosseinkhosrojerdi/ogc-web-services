"""Publish the air-quality PostGIS tables in GeoServer through its REST API.

Creates a workspace, a PostGIS data store, one layer per table and SLD styles.
Run after `docker compose up -d` in this folder:

    python geoserver/publish.py
"""

from __future__ import annotations

import os
import time
from pathlib import Path

import requests

GS = os.getenv("GEOSERVER_URL", "http://localhost:8080/geoserver")
AUTH = (os.getenv("GEOSERVER_USER", "admin"), os.getenv("GEOSERVER_PASSWORD", "geoserver"))
WS = "airquality"
STORE = "airquality_db"
LAYERS = ["district", "station", "road", "green_area"]
STYLES = {"station": "station_status", "district": "district_outline"}  # layer -> SLD file in styles/
HERE = Path(__file__).parent


def call(method: str, path: str, ok=(200, 201), **kw) -> requests.Response:
    r = requests.request(method, f"{GS}/rest/{path}", auth=AUTH, timeout=30, **kw)
    if r.status_code not in ok:
        raise RuntimeError(f"{method} {path} -> {r.status_code}: {r.text[:300]}")
    return r


def wait_for_geoserver(timeout: int = 300) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            if requests.get(f"{GS}/rest/about/version.json", auth=AUTH, timeout=5).ok:
                return
        except requests.RequestException:
            pass
        time.sleep(3)
    raise TimeoutError("GeoServer did not start")


def main() -> None:
    wait_for_geoserver()
    if call("GET", f"workspaces/{WS}.json", ok=(200, 404)).status_code == 404:
        call("POST", "workspaces", json={"workspace": {"name": WS}})

    if call("GET", f"workspaces/{WS}/datastores/{STORE}.json", ok=(200, 404)).status_code == 404:
        params = {"host": "db", "port": "5432", "database": "airquality", "schema": "public",
                  "user": "postgres", "passwd": "postgres", "dbtype": "postgis", "Expose primary keys": "true"}
        call("POST", f"workspaces/{WS}/datastores", json={"dataStore": {
            "name": STORE,
            "connectionParameters": {"entry": [{"@key": k, "$": v} for k, v in params.items()]},
        }})

    for table in LAYERS:
        if call("GET", f"workspaces/{WS}/datastores/{STORE}/featuretypes/{table}.json", ok=(200, 404)).status_code == 404:
            call("POST", f"workspaces/{WS}/datastores/{STORE}/featuretypes",
                 json={"featureType": {"name": table, "nativeName": table, "srs": "EPSG:25830"}})
        print("published", f"{WS}:{table}")

    for layer, style in STYLES.items():
        sld = (HERE / "styles" / f"{style}.sld").read_bytes()
        headers = {"Content-Type": "application/vnd.ogc.sld+xml"}
        if call("GET", f"workspaces/{WS}/styles/{style}.json", ok=(200, 404)).status_code == 404:
            call("POST", f"workspaces/{WS}/styles", params={"name": style}, data=sld, headers=headers)
        else:
            call("PUT", f"workspaces/{WS}/styles/{style}", data=sld, headers=headers)
        call("PUT", f"layers/{WS}:{layer}", json={"layer": {"defaultStyle": {"name": f"{WS}:{style}"}}})
        print(f"style {style} applied to {layer}")
    print(f"WMS: {GS}/{WS}/wms?service=WMS&request=GetCapabilities")
    print(f"WFS: {GS}/{WS}/wfs?service=WFS&request=GetCapabilities")


if __name__ == "__main__":
    main()
