"""Offline STAC fixture contract v1. No provider schema or live link is trusted."""
from dataclasses import dataclass, field
from src.validation import number, point, utc


def identifier(value):
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError("invalid_identity")
    return value


def coordinate(pair):
    if not isinstance(pair, (list, tuple)) or len(pair) != 2:
        raise ValueError("invalid_position")
    return point(pair[1], pair[0])[::-1]


def footprint(geometry):
    """Only axis-aligned fixture rectangles. No conversion of plume geometry to a source."""
    kind, coordinates = geometry["type"], geometry["coordinates"]
    if kind == "Point":
        x, y = coordinate(coordinates)
        return ((x, y, x, y),)
    if kind not in ("Polygon", "MultiPolygon") or not coordinates:
        raise ValueError("invalid_geometry")
    boxes = []
    for polygon in ([coordinates] if kind == "Polygon" else coordinates):
        ring, = polygon
        vertices = [coordinate(pair) for pair in ring]
        xs, ys = zip(*vertices)
        if (len(vertices) != 5 or vertices[0] != vertices[-1] or len(set(vertices)) != 4
                or len(set(xs)) != 2 or len(set(ys)) != 2 or max(xs) - min(xs) >= 180
                or any((a == c) == (b == d) for (a, b), (c, d) in zip(vertices, vertices[1:]))):
            raise ValueError("unsupported_ring")
        boxes.append((min(xs), min(ys), max(xs), max(ys)))
    return tuple(boxes)


@dataclass(frozen=True)
class Item:
    identity: str
    timestamp: str
    boxes: tuple
    source_point: tuple | None
    rate: float
    uncertainty: float | None
    sector: str
    quality: str
    request: str | None
    platform: str | None
    coverage: float | None


def parse(feature):
    p = feature["properties"]
    if (feature["type"] != "Feature" or feature["collection"] != "fixture-ch4-v1"
            or p["units"] != "kg/h" or p["gas"] != "CH4"):
        raise ValueError("unsupported_contract")
    stamp = identifier(p["datetime"])
    if len(stamp) <= 10:
        raise ValueError("missing_time")
    utc(stamp)
    sector = p.get("sector")
    quality = p.get("quality")
    return Item(identifier(feature["id"]), stamp, footprint(feature["geometry"]),
                coordinate(p["source"]) if p.get("source") is not None else None,
                number(p["cm:emission"], 0, 1e9),
                number(p["uncertainty"], 0, 1e9) if p.get("uncertainty") is not None else None,
                sector if sector in ("oil_gas", "coal", "waste", "agriculture") else "unknown",
                quality if quality in ("clear", "poor") else "unknown",
                identifier(p["request"]) if p.get("request") is not None else None,
                identifier(p["platform"]) if p.get("platform") is not None else None,
                number(p["coverage"], 0, 1) if p.get("coverage") is not None else None)


@dataclass
class Catalog:
    items: dict = field(default_factory=dict)
    rejected: list = field(default_factory=list)
    duplicates: list = field(default_factory=list)
    pages: int = 0
    failure: str | None = None

    @property
    def complete(self):
        return self.pages > 0 and self.failure is None and not self.rejected


def replay(fetch, *, max_pages=10, max_items=1000):
    """Consume recorded pages by opaque cursor. Never dereference STAC links."""
    result = Catalog()
    cursor, visited, total, expected = None, set(), 0, None
    try:
        while True:
            if cursor in visited or result.pages >= max_pages:
                raise ValueError("pagination_limit")
            visited.add(cursor)
            page = fetch(cursor)
            features = page["features"]
            if not isinstance(features, list) or page.get("links"):
                raise ValueError("unsupported_page")
            if type(page["matched"]) is not int or page["matched"] < 0:
                raise ValueError("invalid_count")
            if expected is None:
                expected = page["matched"]
            total += len(features)
            if total > max_items or expected != page["matched"]:
                raise ValueError("count_mismatch")
            result.pages += 1
            for index, feature in enumerate(features):
                try:
                    item = parse(feature)
                    if item.identity in result.items:
                        if item != result.items[item.identity]:
                            raise ValueError("conflicting_identity")
                        result.duplicates.append(item.identity)
                    else:
                        result.items[item.identity] = item
                except (KeyError, TypeError, ValueError, AttributeError) as exc:
                    result.rejected.append((result.pages, index,
                                            str(exc) if isinstance(exc, ValueError) else "malformed"))
            cursor = page["next"]
            if cursor is None:
                if total != expected:
                    raise ValueError("count_mismatch")
                return result
            identifier(cursor)
    except (KeyError, TypeError, ValueError, OSError, AttributeError) as exc:
        result.failure = str(exc) if isinstance(exc, ValueError) else "page_unavailable"
        return result
