import math
from urllib.parse import parse_qs, urlparse

import pytest

from ogcws import (lonlat_to_tile, scale_denominator, tile_bounds, wfs_getfeature_url,
                   wms_getfeatureinfo_url, wms_getmap_url, wmts_tile_index)
from ogcws.tiles import WEB_MERCATOR_ORIGIN, web_mercator_resolution


def q(url):
    return {k: v[0] for k, v in parse_qs(urlparse(url).query).items()}


def test_axis_order_crs84_is_lon_lat():
    p = q(wms_getmap_url("https://x/wms", ["a"], (-0.1, 39.9, 0.0, 40.0), crs="CRS:84"))
    assert p["BBOX"] == "-0.1,39.9,0.0,40.0"


def test_axis_order_epsg4326_is_lat_lon():
    p = q(wms_getmap_url("https://x/wms", ["a"], (-0.1, 39.9, 0.0, 40.0), crs="EPSG:4326"))
    assert p["BBOX"] == "39.9,-0.1,40.0,0.0"


def test_getfeatureinfo_has_pixel_and_query_layers():
    p = q(wms_getfeatureinfo_url("https://x/wms", ["a", "b"], (0, 0, 1, 1), i=10, j=20))
    assert (p["I"], p["J"], p["QUERY_LAYERS"], p["REQUEST"]) == ("10", "20", "a,b", "GetFeatureInfo")


def test_wfs_bbox_carries_its_crs_and_filter():
    p = q(wfs_getfeature_url("https://x/wfs", "ws:station", bbox=(1, 2, 3, 4), srs_name="EPSG:25830",
                             cql_filter="code = 'CS-01'", count=5))
    assert p["BBOX"] == "1,2,3,4,EPSG:25830"
    assert p["CQL_FILTER"] == "code = 'CS-01'" and p["COUNT"] == "5"


def test_scale_denominator_uses_standard_pixel():
    assert scale_denominator(0.28) == pytest.approx(1000)


def test_web_mercator_zoom0_is_one_tile():
    assert lonlat_to_tile(-0.05, 39.98, 0) == (0, 0)
    assert web_mercator_resolution(0) == pytest.approx(156543.03, rel=1e-6)


def test_tile_contains_point():
    lon, lat, z = -0.0513, 39.9864, 15
    col, row = lonlat_to_tile(lon, lat, z)
    w, s, e, n = tile_bounds(col, row, z)
    assert w <= lon <= e and s <= lat <= n


def test_generic_wmts_index_matches_xyz_for_web_mercator():
    z = 12
    scale = scale_denominator(web_mercator_resolution(z))
    lon, lat = -0.0513, 39.9864  # Castelló
    x = math.radians(lon) * 6378137.0                                  # EPSG:3857 easting
    y = math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) * 6378137.0
    col, row = wmts_tile_index(x, y, (-WEB_MERCATOR_ORIGIN, WEB_MERCATOR_ORIGIN), scale)
    assert (col, row) == lonlat_to_tile(lon, lat, z)
