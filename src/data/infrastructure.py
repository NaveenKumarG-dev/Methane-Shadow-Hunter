"""
Oil & Gas Infrastructure Database.

Loads facility data from the Django Facility table by default.
File and simulation inventories require explicit selection.
"""

import os
import sys
import numpy as np
from src.containment import AcquisitionUnavailable
import pandas as pd
from dataclasses import dataclass
from typing import Optional
from pathlib import Path


@dataclass
class Facility:
    """An oil & gas infrastructure facility."""
    facility_id: str
    name: str
    facility_type: str       # "well", "pipeline", "refinery", "compressor", "terminal"
    latitude: float
    longitude: float
    operator: str
    country: str
    state: str
    status: str              # "active", "inactive", "abandoned"
    capacity: Optional[str] = None
    lineage: str = "unverified"


class InfrastructureDB:
    """
    Oil & Gas Infrastructure facility database.
    
    Supports:
    1. Loading from Django Facility table (database-first)
    2. Explicit file selection
    3. Separate simulation fixtures with no automatic substitution
    """

    # Known Indian O&G infrastructure regions (approximate)
    INDIA_OG_REGIONS = [
        # (lat, lon, name, state, type)
        (23.05, 72.58, "Gujarat Petrochemical Complex", "Gujarat", "refinery"),
        (19.97, 72.82, "Mumbai High Offshore", "Maharashtra", "well"),
        (26.85, 70.09, "Barmer-Sanchor Basin", "Rajasthan", "well"),
        (26.92, 70.85, "Jaisalmer Gas Field", "Rajasthan", "well"),
        (22.30, 68.97, "Jamnagar Refinery", "Gujarat", "refinery"),
        (21.77, 72.15, "Hazira Gas Processing", "Gujarat", "compressor"),
        (19.18, 72.96, "BPCL Mumbai Refinery", "Maharashtra", "refinery"),
        (13.10, 80.29, "Chennai Petroleum", "Tamil Nadu", "refinery"),
        (20.27, 85.84, "Paradip Refinery", "Odisha", "refinery"),
        (26.15, 91.73, "Assam Oil Fields", "Assam", "well"),
        (27.18, 95.05, "Digboi Refinery", "Assam", "refinery"),
        (22.32, 73.17, "Vadodara IOCL Refinery", "Gujarat", "refinery"),
        (21.17, 72.83, "Surat Gas Terminal", "Gujarat", "terminal"),
        (23.25, 69.67, "Kutch Basin Fields", "Gujarat", "well"),
        (24.88, 74.63, "Mangala Oil Field", "Rajasthan", "well"),
        (15.40, 73.88, "Goa Pipeline Junction", "Goa", "pipeline"),
        (9.97, 76.24, "Kochi Refinery", "Kerala", "refinery"),
        (17.68, 83.22, "KG Basin Offshore", "Andhra Pradesh", "well"),
        (10.77, 79.83, "Cauvery Basin Field", "Tamil Nadu", "well"),
        (25.62, 85.12, "Barauni Refinery", "Bihar", "refinery"),
        (30.33, 76.36, "Panipat Refinery", "Haryana", "refinery"),
        (28.42, 77.31, "Mathura Refinery", "Uttar Pradesh", "refinery"),
        (22.76, 75.88, "Bina Refinery", "Madhya Pradesh", "refinery"),
        (26.47, 80.35, "ONGC Ankleshwar", "Gujarat", "well"),
        (20.93, 71.37, "Diu Gas Facility", "Gujarat", "compressor"),
    ]

    OPERATORS = [f"Simulation operator {i}" for i in range(11)]

    def __init__(self, data_path: Optional[Path] = None, use_database: bool = True):
        self.data_path = data_path
        self.use_database = use_database
        self._facilities: Optional[list[Facility]] = None
        self.last_source: str = "uninitialized"

    def load_facilities(self) -> list[Facility]:
        """Load or generate facilities."""
        if self._facilities is not None:
            return self._facilities

        if self.use_database:
            facilities = self._load_from_database()
            if not facilities:
                raise AcquisitionUnavailable("inventory", "empty")
            self.last_source = "database"
            self._facilities = facilities
        elif self.data_path is not None:
            if not self.data_path.is_file():
                raise AcquisitionUnavailable("inventory", "missing")
            self._facilities = self._load_from_file()
            self.last_source = "file"
        else:
            self.last_source = "synthetic"
            self._facilities = self._generate_synthetic()

        return self._facilities

    def _load_from_database(self) -> list[Facility]:
        """Load facilities from Django Facility model when available."""
        try:
            project_root = Path(__file__).resolve().parents[2]
            server_root = project_root / "server"
            if str(server_root) not in sys.path:
                sys.path.insert(0, str(server_root))

            os.environ.setdefault("DJANGO_SETTINGS_MODULE", "server.settings")

            import django
            from django.apps import apps

            if not apps.ready:
                django.setup()

            from api.models import Facility as DbFacility

            rows = list(DbFacility.objects.all())
            return [
                Facility(
                    facility_id=row.facility_id,
                    name=row.name,
                    facility_type=row.type,
                    latitude=float(row.latitude),
                    longitude=float(row.longitude),
                    operator=row.operator,
                    country=row.country,
                    state=row.state or "Unknown",
                    status=row.status,
                )
                for row in rows
            ]
        except Exception as exc:
            raise AcquisitionUnavailable("inventory", "failed") from exc

    def _load_from_file(self) -> list[Facility]:
        """Load facilities from CSV or GeoJSON."""
        path = self.data_path
        if path.suffix == ".csv":
            from src.validation import point
            try:
                df = pd.read_csv(path)
                for lat, lon in zip(df["latitude"], df["longitude"]):
                    point(lat, lon)
            except (KeyError, ValueError, OSError) as exc:
                raise AcquisitionUnavailable("inventory", "malformed") from exc
            if df.empty:
                raise AcquisitionUnavailable("inventory", "empty")
            return [
                Facility(
                    facility_id=row.get("facility_id", f"FAC-{i:04d}"),
                    name=row.get("name", "Unknown"),
                    facility_type=row.get("type", "unknown"),
                    latitude=row["latitude"],
                    longitude=row["longitude"],
                    operator=row.get("operator", "Unknown"),
                    country=row.get("country", "unknown"),
                    state=row.get("state", "Unknown"),
                    status=row.get("status", "unknown"),
                    lineage="unverified_file",
                )
                for i, row in df.iterrows()
            ]
        raise AcquisitionUnavailable("inventory", "malformed")

    def _generate_synthetic(self) -> list[Facility]:
        """Generate synthetic O&G facilities across India."""
        rng = np.random.RandomState(123)
        facilities = []

        for i, (lat, lon, name, state, ftype) in enumerate(self.INDIA_OG_REGIONS):
            name = f"Simulation site {i}"
            facilities.append(
                Facility(
                    lineage="synthetic", facility_id=f"SIM-{i:04d}",
                    name=name,
                    facility_type=ftype,
                    latitude=lat,
                    longitude=lon,
                    operator=rng.choice(self.OPERATORS),
                    country="India",
                    state=state,
                    status="active",
                )
            )

            # Add 2-5 nearby sub-facilities (wells, compressors, etc.)
            n_sub = rng.randint(2, 6)
            for j in range(n_sub):
                sub_lat = lat + rng.normal(0, 0.02)
                sub_lon = lon + rng.normal(0, 0.02)
                sub_type = rng.choice(["well", "compressor", "pipeline", "tank_battery"])
                facilities.append(
                    Facility(
                        lineage="synthetic", facility_id=f"SIM-{i:04d}-{j:02d}",
                        name=f"{name} - {sub_type.title()} {j+1}",
                        facility_type=sub_type,
                        latitude=round(sub_lat, 6),
                        longitude=round(sub_lon, 6),
                        operator=facilities[-1].operator,
                        country="India",
                        state=state,
                        status=rng.choice(["active", "active", "active", "inactive"]),
                    )
                )

        return facilities

    def facilities_to_dataframe(self, facilities: Optional[list] = None) -> pd.DataFrame:
        """Convert facilities to DataFrame."""
        if facilities is None:
            facilities = self.load_facilities()
        return pd.DataFrame([
            {
                "facility_id": f.facility_id,
                "name": f.name,
                "type": f.facility_type,
                "latitude": f.latitude,
                "longitude": f.longitude,
                "operator": f.operator,
                "lineage": f.lineage,
                "country": f.country,
                "state": f.state,
                "status": f.status,
            }
            for f in facilities
        ])

    def find_nearest(self, lat: float, lon: float, radius_km: float = 5.0) -> list[Facility]:
        """Find facilities within radius_km of a point using haversine."""
        from src.validation import nearby
        lat, lon, radius_km = nearby(lat, lon, radius_km)
        facilities = self.load_facilities()
        results = []
        for f in facilities:
            dist = self._haversine(lat, lon, f.latitude, f.longitude)
            if dist <= radius_km:
                results.append((f, dist))
        results.sort(key=lambda x: x[1])
        return [(f, round(d, 2)) for f, d in results]

    @staticmethod
    def _haversine(lat1, lon1, lat2, lon2) -> float:
        """Haversine distance in km."""
        R = 6371.0
        dlat = np.radians(lat2 - lat1)
        dlon = np.radians(lon2 - lon1)
        a = (
            np.sin(dlat / 2) ** 2
            + np.cos(np.radians(lat1))
            * np.cos(np.radians(lat2))
            * np.sin(dlon / 2) ** 2
        )
        return R * 2 * np.arcsin(np.sqrt(a))
