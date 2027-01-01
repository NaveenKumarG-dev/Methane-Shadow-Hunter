"""Forward-only XCH4 simulation screen. Never accepts event counts as concentrations."""
from dataclasses import dataclass
from statistics import mean, median, stdev

from src.validation import number, utc


@dataclass(frozen=True)
class Sample:
    scene: str
    observed: str
    available: str
    xch4_ppb: float | None
    season: str
    upwind: bool = False


def screen(sample, history, *, method="regional", threshold=2.):
    """One threshold on an independent background available before observation."""
    if method not in ("regional", "seasonal_mad", "upwind"):
        raise ValueError("unsupported_background")
    threshold = number(threshold, 0, 100)
    when = utc(sample.observed)
    if utc(sample.available) < when or not sample.scene:
        raise ValueError("invalid_sample")
    past = {}
    for row in history:
        if row.scene == sample.scene or utc(row.available) >= when or row.xch4_ppb is None:
            continue
        if utc(row.observed) > utc(row.available) or not row.scene or row.scene in past:
            raise ValueError("invalid_background")
        if method == "seasonal_mad" and (not sample.season or sample.season != row.season):
            continue
        if method == "upwind" and row.upwind is not True:
            continue
        past[row.scene] = number(row.xch4_ppb, 0, 1e6)
    out = dict(method=method, scene=sample.scene, background_ids=sorted(past), scope="simulation",
               residual_ppb=None, score_sd=None, flagged=None, reason="missing_sample")
    if sample.xch4_ppb is None:
        return out
    value = number(sample.xch4_ppb, 0, 1e6)
    if len(past) < 3:
        return dict(out, reason="missing_support")
    data = list(past.values())
    if method == "seasonal_mad":
        center = median(data)
        spread = 1.4826 * median(abs(v - center) for v in data)
    else:
        center, spread = mean(data), stdev(data)
    if spread <= 0:
        return dict(out, reason="flat_background")
    score = (value - center) / spread
    return dict(out, residual_ppb=value - center, score_sd=score,
                flagged=score > threshold, reason="screened")
