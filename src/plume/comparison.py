"""Nullable evaluation contract, separate from optimization and live output."""
from math import isfinite


def comparison(outcome, estimate, truth):
    def valid(value):
        return type(value) in (int, float) and 0 <= value <= 1e12 and isfinite(value)

    if outcome not in ("converged", "failed", "nonconverged", "absent", "skipped",
                       "no_detection", "insufficient_support", "invalid", "exhausted", "unavailable"):
        outcome = "invalid"
    if outcome != "converged":
        estimate = None
    elif not valid(estimate):
        estimate, outcome = None, "invalid"
    ref = "absent" if truth is None else "invalid" if not valid(truth) else "zero" if truth == 0 else "positive"
    if ref == "invalid":
        truth = None
    absolute = abs(estimate - truth) if estimate is not None and truth is not None else None
    ape = absolute * 100 / truth if absolute is not None and truth else None
    if ape is not None and (not isfinite(ape) or ape > 1e300):
        ape = None

    def fmt(value, unit):
        return "unavailable" if value is None else f"{value:.6g}{unit}"

    text = (f"Simulation | {outcome} | estimate {fmt(estimate, ' kg/h')} | reference {ref} "
            f"| absolute error {fmt(absolute, ' kg/h')} | relative error {fmt(ape, '%')} "
            "| interval unavailable")
    return dict(outcome=outcome, estimate_kg_hr=estimate, reference=ref, truth_kg_hr=truth,
                absolute_error_kg_hr=absolute, ape=ape, interval_kg_hr=None, display=text)
