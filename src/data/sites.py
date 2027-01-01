"""Fixture-only inventory adjudication. No real-world reviewer or scoring authority."""
from collections import Counter
from dataclasses import asdict, dataclass

from src.fixtures import canonical, digest
from src.validation import bounds, utc

SECTORS = {"coal", "oil_gas", "agriculture", "waste", "other_industry"}


@dataclass(frozen=True)
class Site:
    identity: str
    name: str
    kind: str
    extent: tuple
    sector: str
    operator: str
    status: str
    start: str
    end: str
    evidence: str
    lineage: tuple
    reviewed: bool = False


@dataclass(frozen=True)
class District:
    reference: str
    extent: tuple
    start: str
    end: str


def known(value):
    return isinstance(value, str) and value.strip().lower() not in {"", "unknown", "n/a", "none"}


def freeze(sites, district, as_of, selection):
    """Freeze a canonical fixture snapshot before any holdout is supplied."""
    when = utc(as_of)
    if not (known(district.reference) and known(selection) and utc(district.start) <= when < utc(district.end)):
        raise ValueError("missing selection or expired district")
    west, south, east, north = bounds(district.extent)
    rows = sorted(sites, key=lambda s: canonical(asdict(s)))
    identities = Counter(s.identity for s in rows)
    extents = Counter(tuple(s.extent) for s in rows)
    decisions, covered = [], set()
    for site in rows:
        reason = "lead"
        if site.lineage != ("independent_fixture",):
            reason = "excluded_lineage"
        elif identities[site.identity] > 1 or extents[tuple(site.extent)] > 1:
            reason = "ambiguous"
        elif (site.reviewed is True and site.kind == "industrial_site" and site.status == "active"
              and site.sector in SECTORS and all(map(known, (site.identity, site.evidence, site.operator)))):
            try:
                w, s, e, n = bounds(site.extent)
                if not (west < w and south < s and east > e and north > n):
                    reason = "border_or_outside"
                elif utc(site.start) <= when < utc(site.end):
                    reason = "fixture_site"
                    covered.add(site.sector)
            except ValueError:
                reason = "missing_geometry_or_dates"
        decisions.append({"site": asdict(site), "decision": reason})
    record = dict(as_of=as_of, district=asdict(district), selection=selection, rows=decisions,
                  missing_sectors=sorted(SECTORS - covered), scope="simulation")
    return canonical(record), digest(record)


def check_freeze(payload, expected, holdout, *, purpose):
    import json
    record = json.loads(payload)
    if (purpose != "simulation" or record["scope"] != purpose or digest(record) != expected
            or utc(record["as_of"]) >= utc(holdout)):
        raise ValueError("unqualified inventory")
    return [row["site"] for row in record["rows"] if row["decision"] == "fixture_site"]
