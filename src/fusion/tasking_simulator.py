"""
Satellite Tasking Simulator.

Simulates the process of triggering high-resolution satellite imagery
(GHGSat, Planet, CarbonMapper) for confirmed methane hotspots.
"""

import numpy as np
import pandas as pd
from dataclasses import dataclass
from typing import Optional
from datetime import datetime, timezone
from uuid import uuid4
from src.validation import utc, point


@dataclass
class TaskingRequest:
    """A simulated satellite tasking request."""
    request_id: str
    hotspot_id: str
    latitude: float
    longitude: float
    priority: int
    requested_at: str
    satellite: str               # "GHGSat", "Planet-Tanager", "CarbonMapper"
    status: str                  # simulated only
    estimated_revisit_hrs: float


class TaskingSimulator:
    """
    Simulates high-res satellite tasking for methane hotspots.
    
    In real deployment, this would integrate with satellite APIs.
    Here we simulate the tasking workflow and match hotspots
    with CarbonMapper plume observations.
    """

    SATELLITES = [
        {"name": "CarbonMapper-Tanager", "resolution_m": 30, "revisit_hrs": 72},
    ]

    def __init__(self):
        self.rng = np.random.RandomState(99)
        self.requests: list[TaskingRequest] = []
        self.untasked = []

    def create_tasking_requests(
        self, hotspots: list, max_requests: int = 20
    ) -> list[TaskingRequest]:
        """
        Generate tasking requests for hotspots that require high-res imaging.
        Preserve caller priority order and retain the overflow separately.
        """
        # Filter to only those requiring high-res
        candidates = [h for h in hotspots if getattr(h, 'requires_highres', True)]
        if type(max_requests) is not int or max_requests < 0:
            raise ValueError("invalid request cap")
        self.untasked = candidates[max_requests:]
        candidates = candidates[:max_requests]

        batch = uuid4().hex
        requests = []
        for i, hs in enumerate(candidates):
            sat = self.SATELLITES[i % len(self.SATELLITES)]

            req = TaskingRequest(
                request_id=f"TASK-{batch}-{i:04d}",
                hotspot_id=getattr(hs, 'hotspot_id', f'HS-{i:04d}'),
                latitude=hs.latitude,
                longitude=hs.longitude,
                priority=getattr(hs, 'priority', 2),
                requested_at=datetime.now(timezone.utc).isoformat(),
                satellite=sat["name"],
                status="simulated",
                estimated_revisit_hrs=sat["revisit_hrs"],
            )
            requests.append(req)

        self.requests = requests
        return requests

    def reconcile(self, catalog):
        """Simulation rule v1. Require positive support at target and a 24h window."""
        decisions = []
        for req in self.requests:
            lat, lon = point(req.latitude, req.longitude)
            matches = []
            if catalog.complete:
                for item in catalog.items.values():
                    if (item.request == req.request_id and item.platform == req.satellite
                            and item.quality == "clear" and item.coverage
                            and 0 <= (utc(item.timestamp) - utc(req.requested_at)).total_seconds() <= 86400
                            and any(w <= lon <= e and s <= lat <= n for w, s, e, n in item.boxes)):
                        matches.append(item.identity)
            state = "incomplete" if not catalog.complete else "unmatched"
            decisions.append((req.hotspot_id, "simulation_match" if matches else state, tuple(matches)))
        decisions.extend((hs.hotspot_id, "untasked", ()) for hs in self.untasked)
        return decisions

    def summary(self) -> dict:
        """Return tasking summary."""
        return {
            "total_requests": len(self.requests),
            "by_satellite": {
                sat["name"]: sum(
                    1 for r in self.requests if r.satellite == sat["name"]
                )
                for sat in self.SATELLITES
            },
            "priority_breakdown": {
                f"P{p}": sum(1 for r in self.requests if r.priority == p)
                for p in [1, 2, 3]
            },
        }
