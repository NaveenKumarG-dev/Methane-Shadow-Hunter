"""Single-cell fixture composites. An orbit contributes at most once per cell."""
from dataclasses import dataclass
from math import fsum

from src.validation import bounds, number, point, utc


@dataclass(frozen=True)
class Pass:
    granule: str
    orbit: str
    revision: str
    timestamp: str
    footprint: tuple
    resolution_m: float
    support: float
    qa: str
    value_ppb: float | None
    precision_ppb: float | None


def composite(lat, lon, passes):
    """Fixture policy v1 selects maximum support, breaking ties by granule ID."""
    lat, lon = point(lat, lon)
    ledger, selected, seen = [], {}, {}
    for item in passes:
        if not all(isinstance(v, str) and v.strip() for v in
                   (item.granule, item.orbit, item.revision, item.qa)):
            raise ValueError("missing provenance")
        if len(item.timestamp) <= 10:
            raise ValueError("pass time required")
        utc(item.timestamp)
        west, south, east, north = bounds(item.footprint)
        number(item.resolution_m, 1e-6, 1e7)
        support = number(item.support, 0, 1)
        row = {"pass": item, "decision": "unavailable"}
        ledger.append(row)
        if item.granule in seen:
            if item != seen[item.granule]:
                raise ValueError("conflicting granule")
            row["decision"] = "duplicate"
            continue
        seen[item.granule] = item
        if not support or not (west <= lon < east and south <= lat < north):
            continue
        row["decision"] = "rejected"
        if item.qa != "clear":
            continue
        try:
            value = number(item.value_ppb, 0, 1e7)
            sigma = number(item.precision_ppb, 1e-6, 1e7)
        except ValueError:
            continue
        row.update(value=value, weight=support / sigma**2, decision="overlap")
        old = selected.get(item.orbit)
        if old and (-old["support"], old["pass"].granule) <= (-support, item.granule):
            continue
        if old:
            old["decision"] = "overlap"
        row.update(decision="selected", support=support)
        selected[item.orbit] = row
    rows = selected.values()
    total = fsum(r["weight"] for r in rows)
    return dict(policy="fixture-clear-v1", ledger=ledger, valid=len(rows),
                opportunities=len({p.orbit for p in seen.values()}),
                valid_support=fsum(r["support"] for r in rows),
                mean_ppb=fsum(r["weight"] * r["value"] for r in rows) / total if total else None)
