"""Private rehearsal only. These tables cannot supply observations or deliveries."""
from django.db import transaction

from src.fixtures import canonical, digest
from src.lineage import Evidence
from src.validation import point
from .models import FixtureObservation, RunEvent, SimulationRun


def label(value, limit=64):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError("invalid_identifier")
    return value


def _prepare(rows):
    prepared = {}
    for original in rows:
        row = dict(original)
        row["latitude"], row["longitude"] = point(row["latitude"], row["longitude"])
        key = [label(row["source"]), label(row["granule"], 128), label(row["provider_id"], 128)]
        identity = digest(key)
        if identity in prepared:
            raise ValueError("duplicate_identity")
        evidence = Evidence.from_record(row)
        if not evidence.allows("fixture_ledger") or type(row.get("requires_task")) is not bool:
            raise ValueError("simulation_only")
        severity = label(row.pop("severity"), 16)
        task = row.pop("requires_task")
        prepared[identity] = (digest(row), row, severity, task)
    if not prepared:
        raise ValueError("empty_request")
    return prepared


def checked_events(run):
    """Validate the stored inputs, not just the number of links, before reuse."""
    events = list(run.events.select_related("observation").order_by("identity"))
    if len(events) != run.expected_events:
        raise ValueError("incomplete_membership")
    prepared = {}
    for event in events:
        item = event.observation
        row = item.payload
        identity = [item.source, item.granule, item.provider_id]
        if (digest(row) != item.digest or digest(identity) != event.identity
                or identity != [row["source"], row["granule"], row["provider_id"]]
                or not Evidence.from_record(row).allows("fixture_ledger")):
            raise ValueError("acquisition_conflict")
        prepared[event.identity] = (item.digest, row, event.severity, event.requires_task)
    if digest([run.classifier, prepared]) != run.payload_digest:
        raise ValueError("membership_conflict")
    return events


@transaction.atomic
def ingest(request_key, rows, classifier="quantile-v1"):
    prepared = _prepare(rows)
    payload = digest([label(classifier), prepared])
    run, created = SimulationRun.objects.get_or_create(
        request_digest=digest(label(request_key, 256)),
        defaults=dict(payload_digest=payload, classifier=classifier, expected_events=len(prepared)))
    if not created:
        if run.payload_digest != payload:
            raise ValueError("request_conflict")
        checked_events(run)
        return run

    # Stable acquisition lock order for concurrent runs that share observations.
    for identity in sorted(prepared):
        checksum, row, severity, task = prepared[identity]
        observation, _ = FixtureObservation.objects.get_or_create(
            digest=checksum, defaults=dict(source=row["source"], granule=row["granule"],
                                           provider_id=row["provider_id"], canonical_payload=canonical(row)))
        if digest(observation.payload) != checksum:
            raise ValueError("acquisition_conflict")
        RunEvent.objects.create(run=run, observation=observation, identity=identity,
                                severity=severity, requires_task=task)
    return run
