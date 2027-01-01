"""Offline source hypotheses. A distance or a ranking cannot identify a responsible party."""
from dataclasses import asdict, dataclass
import json
from math import atan2, degrees, hypot

import pandas as pd

from src.data.sites import check_freeze, SECTORS
from src.plume.wind import aligned, select_archive
from src.validation import number, utc


@dataclass(frozen=True)
class Proximity:
    plume_id: str
    distance_m: float | None
    attribution: str = "unknown"
    scope: str = "simulation"


class SpatialJoiner:
    """Distance-only baseline. Preserve a row for every input including unmatched events."""
    def __init__(self, radius_km=5.):
        self.radius_km = number(radius_km, 0, 500)

    def join(self, plumes, facilities):
        from src.data.infrastructure import InfrastructureDB
        sites = tuple(facilities)
        results = []
        for plume in plumes:
            nearest = min((InfrastructureDB._haversine(plume.latitude, plume.longitude,
                                                        f.latitude, f.longitude)
                           for f in sites), default=float("inf"))
            results.append(Proximity(plume.plume_id, nearest * 1000 if nearest <= self.radius_km else None))
        return results

    def to_dataframe(self, rows):
        return pd.DataFrame([asdict(row) for row in rows])

    def metrics(self, rows):
        matches = sum(row.distance_m is not None for row in rows)
        return dict(scope="simulation", events=len(rows), within_radius=matches,
                    unmatched=len(rows)-matches, total_attributed=0)


def hypotheses(event, archive, frozen, *, sector, location_error_m):
    """Rank fixture hypotheses by alignment. Never issue a named attribution."""
    packet = dict(scope="simulation", attribution="unknown", decision="abstain",
                  candidates=[], reason="missing_evidence")
    try:
        wind = select_archive(event, archive)
        error = number(location_error_m, 0, 5000)
        if not wind or sector not in SECTORS:
            return packet
        payload, expected = frozen
        sites = check_freeze(payload, expected, event.timestamp, purpose="simulation")
        snapshot = json.loads(payload)
        district = snapshot["district"]
        when = utc(event.timestamp)
        if not utc(district["start"]) <= when < utc(district["end"]):
            return packet
        packet.update(weather=wind.record, inventory=expected, missing_sectors=snapshot["missing_sectors"])
        for site in sites:
            if not utc(site["start"]) <= when < utc(site["end"]):
                continue
            w, s, e, n = site["extent"]
            # Require all corners to remain upwind of the receptor even after perturbation.
            offsets = [aligned((lat, lon), (event.latitude, event.longitude), wind.from_deg)
                       for lat in (s, n) for lon in (w, e)]
            along = min(dx for dx, _ in offsets) - error
            across = max(abs(dy) for _, dy in offsets) + error
            distance = max(hypot(dx, dy) for dx, dy in offsets)
            deviation = degrees(atan2(across, along)) + wind.direction_sd
            if along > 0 and distance + error <= 5000 and deviation <= 30:
                packet["candidates"].append(dict(site_id=site["identity"], evidence=site["evidence"],
                                                 sector_match=site["sector"] == sector,
                                                 deviation_deg=deviation, far_edge_m=distance))
    except (ValueError, TypeError, AttributeError, KeyError):
        return dict(packet, candidates=[], reason="invalid_evidence")
    choices = packet["candidates"]
    choices.sort(key=lambda c: (not c["sector_match"], c["deviation_deg"], c["site_id"]))
    if not choices:
        return dict(packet, reason="unmatched")
    if len(choices) > 1 or not choices[0]["sector_match"]:
        return dict(packet, reason="competing_or_inconsistent")
    return dict(packet, decision="review_only", reason="independent_verification_required")
