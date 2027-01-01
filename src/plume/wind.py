"""
Wind Field Module.

Provides wind speed and direction for plume modeling.
Demo mode uses configurable constant wind fields.
"""

import numpy as np
from src.containment import AcquisitionUnavailable
import requests
from dataclasses import dataclass
from typing import Optional


@dataclass
class WindData:
    """Wind conditions at a specific location and time."""
    speed_ms: float            # Wind speed (m/s)
    direction_deg: float       # Direction wind is coming FROM (degrees from N)
    u_component: float         # Eastward wind component (m/s)
    v_component: float         # Northward wind component (m/s)
    stability_class: str       # Pasquill-Gifford stability class (A-F)
    source: str                # "synthetic", "era5", etc.


class WindField:
    """
    Wind field provider.
    
    Currently supports synthetic/constant wind fields.
    Can be extended to integrate with ERA5 reanalysis data.
    """

    def __init__(self, default_speed: float = 3.0, default_direction: float = 270.0, use_live: bool = False):
        """
        Args:
            default_speed: default wind speed (m/s)
            default_direction: default direction wind comes FROM (degrees)
            use_live: if True, fetch real-time wind from Open-Meteo API
        """
        self.default_speed = default_speed
        self.default_direction = default_direction
        self.use_live = use_live

    def get_wind(
        self,
        latitude: float,
        longitude: float,
        datetime_str: Optional[str] = None,
    ) -> WindData:
        """
        Get wind conditions at a location.
        
        If use_live is True, fetches current wind speed from Open-Meteo API.
        In a simulation, returns default wind with slight spatial variation.
        """
        from src.validation import point, utc
        latitude, longitude = point(latitude, longitude)
        if datetime_str is not None:
            utc(datetime_str)
            if self.use_live:
                raise AcquisitionUnavailable("wind", "event_archive_required")
        speed = None
        direction = None
        source = "synthetic"
        
        if self.use_live:
            try:
                # Open-Meteo free API for current wind (10m above ground)
                # Does not require API key
                url = "https://api.open-meteo.com/v1/forecast"
                params = {
                    "latitude": latitude,
                    "longitude": longitude,
                    "current": ["wind_speed_10m", "wind_direction_10m"],
                    "wind_speed_unit": "ms"
                }
                response = requests.get(url, params=params, timeout=5)
                response.raise_for_status()
            except requests.RequestException as exc:
                raise AcquisitionUnavailable("wind", "failed") from exc
            try:
                current = response.json()["current"]
                if current == {} or current is None:
                    raise AcquisitionUnavailable("wind", "empty")
                speed = float(current["wind_speed_10m"])
                direction = float(current["wind_direction_10m"])
                if not np.isfinite(speed) or speed < 0 or not 0 <= direction <= 360:
                    raise ValueError
                raise AcquisitionUnavailable("wind", "missing_transport_metadata")
            except (ValueError, TypeError, KeyError) as exc:
                raise AcquisitionUnavailable("wind", "malformed") from exc
        else:
            # Add some spatial variation
            rng = np.random.RandomState(
                int(abs(latitude * 1000 + longitude * 100)) % 2**31
            )
    
            speed = self.default_speed + rng.uniform(-1.0, 1.0)
            speed = max(speed, 0.5)
    
            direction = self.default_direction + rng.uniform(-30, 30)
            direction = direction % 360

        # Wind components
        dir_rad = np.radians(direction)
        u = -speed * np.sin(dir_rad)  # Eastward
        v = -speed * np.cos(dir_rad)  # Northward

        # Estimate stability class from wind speed (simplified)
        if speed < 2:
            stability = "B"  # Light winds = more unstable
        elif speed < 4:
            stability = "C"
        elif speed < 6:
            stability = "D"  # Neutral
        else:
            stability = "E"  # Strong winds = more stable

        return WindData(
            speed_ms=round(speed, 2),
            direction_deg=round(direction, 1),
            u_component=round(u, 3),
            v_component=round(v, 3),
            stability_class=stability,
            source=source,
        )

    def get_wind_field_grid(
        self,
        lat_range: tuple,
        lon_range: tuple,
        grid_size: int = 10,
    ) -> list[WindData]:
        """Generate a grid of wind data for visualization."""
        lats = np.linspace(lat_range[0], lat_range[1], grid_size)
        lons = np.linspace(lon_range[0], lon_range[1], grid_size)

        winds = []
        for lat in lats:
            for lon in lons:
                winds.append(self.get_wind(lat, lon))
        return winds


@dataclass(frozen=True)
class ArchiveWind:
    record: str
    observed: str
    latitude: float
    longitude: float
    height_m: float
    speed_ms: float
    from_deg: float
    speed_sd: float
    direction_sd: float
    stability: str


@dataclass(frozen=True)
class Event:
    timestamp: str
    latitude: float
    longitude: float
    height_m: float
    stability: str


def aligned(origin, receptor, from_deg):
    """WGS84 (lat, lon) to downwind and left-of-flow metres, using initial bearing."""
    from math import cos, radians, sin
    from pyproj import Geod
    from src.validation import point, number
    lat, lon = point(*origin)
    y, x = point(*receptor)
    azimuth, _, distance = Geod(ellps="WGS84").inv(lon, lat, x, y)
    angle = radians(number(from_deg, 0, 360) + 180 - azimuth)
    return distance * cos(angle), distance * sin(angle)


def select_archive(event, records):
    """Conservative fixture envelope. No extrapolation in height, stability or time."""
    from math import hypot
    from src.validation import utc, number, point

    point(event.latitude, event.longitude)
    when = utc(event.timestamp)
    if len(event.timestamp) <= 10 or event.stability not in ("C", "D"):
        return None
    height = number(event.height_m, .1, 1000)
    options = []
    for wind in records:
        try:
            lag = (when - utc(wind.observed)).total_seconds()
            if (not isinstance(wind.record, str) or not wind.record.strip() or len(wind.observed) <= 10
                    or not 0 <= lag <= 1800 or wind.stability != event.stability
                    or number(wind.height_m, .1, 1000) != height):
                continue
            speed = number(wind.speed_ms, .5, 100)
            sd = number(wind.speed_sd, 0, speed / 2)
            direction_sd = number(wind.direction_sd, 0, 30)
            distance = hypot(*aligned((event.latitude, event.longitude),
                                      (wind.latitude, wind.longitude), wind.from_deg))
            if distance <= 5000:
                options.append(((lag, distance, sd, direction_sd, wind.record), wind))
        except (ValueError, TypeError, AttributeError):
            continue
    if not options or len({w.record for _, w in options}) != len(options):
        return None
    return min(options, key=lambda pair: pair[0])[1]
