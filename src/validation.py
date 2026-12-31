"""Input budgets for the offline adapters. Coordinates are decimal degrees."""
from datetime import date, datetime, timezone
from math import isfinite


def number(value, low, high):
    if isinstance(value, bool):
        raise ValueError("invalid_number")
    try:
        parsed = float(value)
    except (ValueError, TypeError, OverflowError):
        raise ValueError("invalid_number") from None
    if not isfinite(parsed) or not low <= parsed <= high:
        raise ValueError("number_out_of_bounds")
    return parsed


def count(value, maximum):
    parsed = number(value, 1, maximum)
    if not parsed.is_integer():
        raise ValueError("invalid_count")
    return int(parsed)


def point(lat, lon):
    return number(lat, -90, 90), number(lon, -180, 180)


def nearby(lat, lon, radius_km):
    return *point(lat, lon), number(radius_km, 0.001, 500)


def bounds(box):
    if not isinstance(box, (tuple, list)) or len(box) != 4:
        raise ValueError("invalid_bbox")
    south, west = point(box[1], box[0])
    north, east = point(box[3], box[2])
    if not (0 < east - west <= 60 and 0 < north - south <= 60):
        raise ValueError("invalid_extent")
    return west, south, east, north


def utc(value):
    if not isinstance(value, str):
        raise ValueError("invalid_timestamp")
    try:
        if len(value) == 10:
            day = date.fromisoformat(value)
            return datetime(day.year, day.month, day.day, tzinfo=timezone.utc)
        stamp = datetime.fromisoformat(value)
        if stamp.tzinfo is not None:
            return stamp.astimezone(timezone.utc)
    except (ValueError, OverflowError):
        pass
    raise ValueError("invalid_timestamp")


def window(start, end):
    a, b = utc(start), utc(end)
    if not 0 <= (b - a).total_seconds() <= 1096 * 86400:
        raise ValueError("invalid_window")
    return a.isoformat(), b.isoformat()
