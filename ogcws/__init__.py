"""Small, dependency-free helpers for OGC web service requests."""

from .tiles import lonlat_to_tile, scale_denominator, tile_bounds, wmts_tile_index
from .urls import wfs_getfeature_url, wms_getfeatureinfo_url, wms_getmap_url

__all__ = [
    "lonlat_to_tile",
    "scale_denominator",
    "tile_bounds",
    "wfs_getfeature_url",
    "wms_getfeatureinfo_url",
    "wms_getmap_url",
    "wmts_tile_index",
]
