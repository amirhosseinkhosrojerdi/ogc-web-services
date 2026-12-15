"""Tile-matrix arithmetic used by WMTS (and XYZ web tiles).

WMTS defines resolution through the *scale denominator* with a standardised
pixel size of 0.28 mm × 0.28 mm, so:

    pixel_span (m) = scale_denominator × 0.00028
    tile_span  (m) = tile_size (px) × pixel_span
    tile_col       = floor((x − x_top_left) / tile_span_x)
    tile_row       = floor((y_top_left − y) / tile_span_y)
"""

from __future__ import annotations

import math

STANDARD_PIXEL_M = 0.00028
EARTH_RADIUS = 6378137.0
WEB_MERCATOR_ORIGIN = math.pi * EARTH_RADIUS  # 20037508.34 m


def scale_denominator(metres_per_pixel: float) -> float:
    return metres_per_pixel / STANDARD_PIXEL_M


def wmts_tile_index(x: float, y: float, top_left: tuple[float, float], scale_denom: float,
                    tile_size: int = 256) -> tuple[int, int]:
    """Return (tile_col, tile_row) of the tile containing (x, y) in the matrix CRS."""
    span = tile_size * scale_denom * STANDARD_PIXEL_M
    return math.floor((x - top_left[0]) / span), math.floor((top_left[1] - y) / span)


def lonlat_to_tile(lon: float, lat: float, zoom: int) -> tuple[int, int]:
    """Web Mercator (EPSG:3857, 'GoogleMapsCompatible') tile (col, row) at a zoom level."""
    n = 2 ** zoom
    col = int((lon + 180.0) / 360.0 * n)
    lat_r = math.radians(lat)
    row = int((1.0 - math.asinh(math.tan(lat_r)) / math.pi) / 2.0 * n)
    return col, row


def tile_bounds(col: int, row: int, zoom: int) -> tuple[float, float, float, float]:
    """(west, south, east, north) in degrees of a Web Mercator tile."""
    n = 2 ** zoom

    def lat(r: int) -> float:
        return math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * r / n))))

    return col / n * 360 - 180, lat(row + 1), (col + 1) / n * 360 - 180, lat(row)


def web_mercator_resolution(zoom: int, tile_size: int = 256) -> float:
    """Metres per pixel at the equator for a Web Mercator zoom level."""
    return 2 * WEB_MERCATOR_ORIGIN / (tile_size * 2 ** zoom)
