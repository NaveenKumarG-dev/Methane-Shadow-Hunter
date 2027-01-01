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


@dataclass(frozen=True)
class Adjudication:
    event: str
    detected: bool | None
    confirmed: bool | None
    candidate: str | None
    source: str | None  # None means unverified, "unknown" means surveyed unknown


def diagnostic_rates(rows, *, monitored_site_months):
    """Unweighted event diagnostics for one complete stratum. Never grant release.

    A missing screen stays in the opportunity denominator. A known missed event
    counts against end-to-end sensitivity. Only verified outcomes contribute to
    conditional correctness. A candidate ID is a blind prediction, never a name.
    """
    months = number(monitored_site_months, 0, float("inf"))
    seen = set()
    available = positives = alerts = verified_alerts = correct = false = 0
    predictions = judged = wrong = unknown = rejected = known = top_one = 0
    for r in rows:
        for value in (r.event, r.candidate, r.source):
            if value is not None and (not isinstance(value, str) or not value or value.strip() != value):
                raise ValueError("invalid_identifier")
        if r.event is None or r.event in seen:
            raise ValueError("invalid_event")
        seen.add(r.event)
        if any(flag is not None and type(flag) is not bool for flag in (r.detected, r.confirmed)):
            raise ValueError("invalid_label")
        if r.candidate == "unknown" or (r.candidate is not None and r.detected is not True):
            raise ValueError("invalid_prediction")
        if r.source is not None and r.confirmed is not True:
            raise ValueError("invalid_adjudication")
        available += r.detected is not None
        positives += r.confirmed is True
        alerts += r.detected is True
        if r.detected and r.confirmed is not None:
            verified_alerts += 1
            correct += r.confirmed
            false += not r.confirmed
        predictions += r.candidate is not None
        if r.candidate is not None and (r.source is not None or r.confirmed is False):
            judged += 1
            wrong += r.source != r.candidate
        if r.source == "unknown":
            unknown += 1
            rejected += r.candidate is None
        elif r.source is not None:
            known += 1
            top_one += r.candidate == r.source

    def ratio(a, b):
        return a / b if b else None

    n = len(seen)
    return dict(events=n, unavailable=n-available, coverage=ratio(available, n),
                sensitivity=ratio(correct, positives), precision=ratio(correct, verified_alerts),
                unverified_alerts=alerts-verified_alerts,
                confirmed_false_alerts_per_site_month=ratio(false, months) if n else None,
                abstentions=n-predictions, prediction_coverage=ratio(predictions, n),
                unverified_predictions=predictions-judged, wrong_given_judged=ratio(wrong, judged),
                unknown_rejection=ratio(rejected, unknown), top_one=ratio(top_one, known))
