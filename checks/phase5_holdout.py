"""Preflight and descriptive diagnostics only. No capability can be released here."""
from dataclasses import dataclass
from math import fsum, isfinite

from pyproj import Geod

from src.validation import number, point, utc


@dataclass(frozen=True)
class Opportunity:
    event: str
    site: str
    scene: str
    region: str
    season: str
    start: str
    end: str
    latitude: float
    longitude: float
    background_available: str


def check_partition(training, holdout, *, protocol_frozen, inventory_frozen, opened, buffer_m):
    """Check metadata before using labels. Use the caller's predeclared spatial buffer."""
    training, holdout = tuple(training), tuple(holdout)
    if not training or not holdout:
        raise ValueError("empty_partition")
    if max(utc(protocol_frozen), utc(inventory_frozen)) >= utc(opened):
        raise ValueError("late_freeze")
    buffer_m = number(buffer_m, 0, float("inf"))
    if not buffer_m:
        raise ValueError("missing_buffer")
    keys = ("event", "site", "scene", "region", "season")
    for row in (*training, *holdout):
        if not all(isinstance(getattr(row, k), str) and getattr(row, k).strip()
                   and getattr(row, k) == getattr(row, k).strip() for k in keys):
            raise ValueError("unresolved_identity")
        point(row.latitude, row.longitude)
        if not utc(row.background_available) < utc(row.start) < utc(row.end):
            raise ValueError("invalid_background_or_window")
    for key in keys:
        if {getattr(r, key) for r in training}.intersection(getattr(r, key) for r in holdout):
            raise ValueError("shared_" + key)
    if max(utc(r.end) for r in training) >= min(utc(r.start) for r in holdout):
        raise ValueError("overlapping_or_reversed_time")
    geod = Geod(ellps="WGS84")
    for a in training:
        for b in holdout:
            distance = geod.inv(a.longitude, a.latitude, b.longitude, b.latitude)[2]
            if not isfinite(distance) or distance <= buffer_m:
                raise ValueError("spatial_leakage")
    return len({r.event for r in holdout})


@dataclass(frozen=True)
class Evaluation:
    event: str
    truth: float | None
    estimate: float | None
    interval: tuple | None = None


def describe(events):
    """One independent event per row within a single prespecified method and stratum.

    Unknown truths and missing rates/intervals remain in availability denominators.
    Never pool provider and independent rates or label descriptive coverage calibrated.
    """
    seen, errors, widths, zero_errors = set(), [], [], []
    unknown = missing = hits = intervals = 0
    for row in events:
        if not isinstance(row.event, str) or not row.event.strip() or row.event != row.event.strip():
            raise ValueError("missing_event")
        if row.event in seen:
            raise ValueError("repeated_event")
        seen.add(row.event)
        truth = None if row.truth is None else number(row.truth, 0, 1e12)
        estimate = None if row.estimate is None else number(row.estimate, 0, 1e12)
        unknown += truth is None
        missing += estimate is None
        if row.interval is not None:
            if estimate is None:
                raise ValueError("interval_without_estimate")
            lo, hi = row.interval
            lower, upper = number(lo, 0, estimate), number(hi, estimate, 1e12)
            intervals += 1
            if truth is not None:
                widths.append(upper - lower)
                hits += lower <= truth <= upper
        if truth is not None and estimate is not None:
            (errors if truth else zero_errors).append(estimate - truth)
    n = len(seen)
    return dict(events=n, missing_truth=unknown, missing_estimate=missing,
                positive_pairs=len(errors), zero_pairs=len(zero_errors),
                zero_positive_estimates=sum(x > 0 for x in zero_errors),
                bias=fsum(errors)/len(errors) if errors else None,
                mae=fsum(map(abs, errors))/len(errors) if errors else None,
                unavailable_fraction=(n-intervals)/n if n else None,
                interval_pairs=len(widths), empirical_coverage=hits/len(widths) if widths else None,
                mean_width=fsum(widths)/len(widths) if widths else None)
