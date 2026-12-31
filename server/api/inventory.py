"""Stage full snapshots without updating or truncating the legacy facilities."""
from hashlib import sha256
import json

from django.db import transaction

from src.validation import point
from .models import Facility, InventoryHead, InventoryRevision


def normalize(rows):
    unique = {}
    allowed = {f.name for f in Facility._meta.fields if f.editable and not f.primary_key}
    for record in rows:
        if len(unique) >= 100000:
            raise ValueError("inventory_budget")
        if not isinstance(record, dict) or not set(record) <= allowed or "facility_id" not in record:
            raise ValueError("missing_identity")
        candidate = Facility(**record)
        candidate.full_clean(validate_unique=False, exclude=["id", "created_at", "updated_at"])
        point(candidate.latitude, candidate.longitude)
        key = candidate.facility_id
        if key in unique or key != key.strip() or not key:
            raise ValueError("duplicate_or_invalid_identity")
        unique[key] = {f.name: f.value_to_string(candidate) for f in Facility._meta.fields
                       if f.editable and not f.primary_key}
        for field in ("latitude", "longitude"):
            unique[key][field] = format(getattr(candidate, field), ".6f")
    if not unique:
        raise ValueError("empty_inventory")
    return [unique[key] for key in sorted(unique)]


def fingerprint(rows):
    return sha256(json.dumps(rows, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def stage(rows):
    snapshot = normalize(rows)
    digest = fingerprint(snapshot)
    revision, _ = InventoryRevision.objects.get_or_create(pk=digest, defaults={"rows": snapshot})
    if revision.rows != snapshot:
        raise ValueError("inventory_integrity")
    return digest


@transaction.atomic
def promote(digest, *, expected):
    revision = InventoryRevision.objects.get(pk=digest)
    if fingerprint(normalize(revision.rows)) != digest:
        raise ValueError("inventory_integrity")
    if expected is None:
        InventoryHead.objects.create(name="current", revision=revision)
    else:
        matched = InventoryHead.objects.filter(name="current", revision_id=expected).update(revision=revision)
        if matched != 1:
            raise ValueError("stale_inventory")


def current_rows():
    revision = InventoryHead.objects.select_related("revision").get(pk="current").revision
    if fingerprint(revision.rows) != revision.pk:
        raise ValueError("inventory_integrity")
    return revision.rows
