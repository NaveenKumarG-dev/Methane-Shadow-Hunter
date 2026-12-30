"""
Google Earth Engine Service for Methane Shadow Hunter.

Provides Sentinel-5P TROPOMI CH4 data as:
  1. Map tile URLs (for Leaflet TileLayer overlay)
  2. Sampled point arrays (for leaflet.heat heatmap)
"""

from src.containment import AcquisitionUnavailable

# Keep stale direct calls closed before client construction.
def _ensure_init():
    raise AcquisitionUnavailable("gee", "disabled")


def get_tile_url(*args, **kwargs):
    _ensure_init()


def get_heatmap_points(*args, **kwargs):
    _ensure_init()


def get_hotspots_by_dates(*args, **kwargs):
    _ensure_init()


def get_hotspots_by_location(*args, **kwargs):
    _ensure_init()
