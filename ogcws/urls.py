"""Build key-value-pair (KVP) request URLs for WMS 1.3.0 and WFS 2.0.0.

A request to an OGC service is "just a URL": these functions make the
parameters explicit and handle the one classic trap, **axis order**.
"""

from __future__ import annotations

from urllib.parse import urlencode

# In WMS 1.3.0 / WFS 2.0, EPSG:4326 and most geographic CRSs use latitude first.
# CRS:84 is the same datum with longitude first.
LAT_FIRST = {"EPSG:4326", "EPSG:4258", "EPSG:4230"}


def _bbox(bbox: tuple[float, float, float, float], crs: str) -> str:
    """bbox is always given as (min_x/lon, min_y/lat, max_x/lon, max_y/lat)."""
    minx, miny, maxx, maxy = bbox
    if crs.upper() in LAT_FIRST:
        return f"{miny},{minx},{maxy},{maxx}"
    return f"{minx},{miny},{maxx},{maxy}"


def wms_getmap_url(base: str, layers: list[str], bbox, crs: str = "CRS:84", width: int = 800,
                   height: int = 600, fmt: str = "image/png", styles: list[str] | None = None,
                   transparent: bool = True) -> str:
    params = {
        "SERVICE": "WMS", "VERSION": "1.3.0", "REQUEST": "GetMap",
        "LAYERS": ",".join(layers), "STYLES": ",".join(styles or [""] * len(layers)),
        "CRS": crs, "BBOX": _bbox(bbox, crs), "WIDTH": width, "HEIGHT": height,
        "FORMAT": fmt, "TRANSPARENT": str(transparent).upper(),
    }
    return f"{base}?{urlencode(params)}"


def wms_getfeatureinfo_url(base: str, layers: list[str], bbox, i: int, j: int, crs: str = "CRS:84",
                           width: int = 800, height: int = 600, info_format: str = "application/json",
                           feature_count: int = 5) -> str:
    """GetFeatureInfo = the GetMap parameters + the clicked pixel (I = column, J = row)."""
    params = {
        "SERVICE": "WMS", "VERSION": "1.3.0", "REQUEST": "GetFeatureInfo",
        "LAYERS": ",".join(layers), "QUERY_LAYERS": ",".join(layers), "STYLES": "",
        "CRS": crs, "BBOX": _bbox(bbox, crs), "WIDTH": width, "HEIGHT": height,
        "I": i, "J": j, "INFO_FORMAT": info_format, "FEATURE_COUNT": feature_count,
        "FORMAT": "image/png",
    }
    return f"{base}?{urlencode(params)}"


def wfs_getfeature_url(base: str, type_names: str, count: int | None = None, bbox=None,
                       srs_name: str | None = None, cql_filter: str | None = None,
                       property_names: list[str] | None = None,
                       output_format: str = "application/json") -> str:
    """WFS 2.0.0 GetFeature. ``cql_filter`` is a GeoServer vendor parameter (ECQL)."""
    params: dict[str, object] = {
        "SERVICE": "WFS", "VERSION": "2.0.0", "REQUEST": "GetFeature",
        "TYPENAMES": type_names, "OUTPUTFORMAT": output_format,
    }
    if count is not None:
        params["COUNT"] = count
    if srs_name:
        params["SRSNAME"] = srs_name
    if bbox is not None:
        crs = srs_name or "EPSG:4326"
        params["BBOX"] = f"{_bbox(bbox, crs)},{crs}"
    if cql_filter:
        params["CQL_FILTER"] = cql_filter
    if property_names:
        params["PROPERTYNAME"] = ",".join(property_names)
    return f"{base}?{urlencode(params)}"
