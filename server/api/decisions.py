"""Rehearse solver persistence on simulation events. Never expose these as measurements."""
from dataclasses import dataclass
from hashlib import sha256
from math import fsum

from django.db import transaction

from src.validation import number
from .models import PrivateDraft, SimulatedFit, SimulationRun
from .replay import label


@dataclass(frozen=True)
class Decision:
    outcome: str
    estimate: float | None = None
    truth: float | None = None
    interval: tuple[float, float] | None = None

    def fields(self):
        if self.outcome not in {"converged", "nonconverged", "failed", "skipped", "absent"}:
            raise ValueError("invalid_outcome")
        truth = number(self.truth, 0, float("inf")) if self.truth is not None else None
        estimate = interval = None
        if self.outcome == "converged":
            estimate = number(self.estimate, 0, float("inf"))
            if self.interval is not None:
                lower, upper = self.interval
                interval = [number(lower, 0, estimate), number(upper, estimate, float("inf"))]
        return dict(outcome=self.outcome, estimate_kg_hr=estimate, truth_kg_hr=truth,
                    interval_kg_hr=interval)


@transaction.atomic
def persist_fits(run_id, version, solve):
    """Serialize per run. Retrying reuses decisions. A changed solver needs a new version."""
    label(version)
    run = SimulationRun.objects.select_for_update().get(pk=run_id)
    events = list(run.events.select_related("observation").order_by("identity"))
    if len(events) != run.expected_events:
        raise ValueError("incomplete_membership")
    for event in events:
        if not event.requires_task or event.fits.filter(version=version).exists():
            continue
        try:
            decision = solve(event.observation.payload)
        except Exception:
            decision = Decision("failed")
        if decision is None:
            decision = Decision("absent")
        SimulatedFit.objects.create(event=event, version=version, **decision.fields())
    return summary(run_id, version)


def summary(run_id, version):
    """Compute from saved values only. Include positive truths and converged fits.
    Round once, at the end, to three decimal places using Python round.
    """
    run = SimulationRun.objects.get(pk=run_id)
    required = run.events.filter(requires_task=True)
    expected = required.count()
    fits = SimulatedFit.objects.filter(event__in=required, version=version).order_by("event__identity")
    rows, errors = [], []
    for fit in fits:
        ok = fit.outcome == "converged" and fit.estimate_kg_hr is not None
        ape = None
        if ok and fit.truth_kg_hr and fit.truth_kg_hr > 0:
            ape = abs(fit.estimate_kg_hr - fit.truth_kg_hr) * 100 / fit.truth_kg_hr
            errors.append(ape)
        rows.append(dict(id=fit.pk, event_id=fit.event_id, outcome=fit.outcome,
                         estimate_kg_hr=fit.estimate_kg_hr if ok else None,
                         interval_kg_hr=fit.interval_kg_hr if ok else None, ape=ape))
    complete = (run.events.count() == run.expected_events and expected > 0 and
                len(rows) == expected and all(r["estimate_kg_hr"] is not None for r in rows))
    return dict(product="simulation_only", complete=complete, expected=expected, decisions=rows,
                eligible=len(errors), mean_ape=round(fsum(errors) / len(errors), 3)
                if complete and errors else None)


@transaction.atomic
def save_draft(run_id, fit_id, revision, content):
    """Opaque, immutable quarantine copy. No approval or distribution path."""
    if type(revision) is not int or revision < 1 or not isinstance(content, bytes) or not content:
        raise ValueError("invalid_draft")
    fit = SimulatedFit.objects.select_for_update().get(pk=fit_id, event__run_id=run_id,
                                                       outcome="converged")
    checksum = sha256(content).hexdigest()
    draft, created = PrivateDraft.objects.get_or_create(
        fit=fit, revision=revision, defaults={"digest": checksum, "content": content})
    if not created and (draft.digest != checksum or bytes(draft.content) != content):
        raise ValueError("draft_revision_conflict")
    return draft
