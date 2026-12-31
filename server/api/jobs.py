"""Durable simulation-only jobs. No provider budget and no external adapters."""
from datetime import timedelta
from uuid import uuid4

from django.db import transaction
from django.utils.timezone import now

from .decisions import persist_fits, summary
from .models import ReplayJob, ReplayQueue
from .replay import label

CAPACITY = 8
MAX_ACTIVE = 2
ATTEMPTS = 3
LEASE = timedelta(seconds=60)
LIFETIME = timedelta(minutes=15)
ACTIVE = ("pending", "running")


def _admission(stamp):
    ReplayQueue.objects.select_for_update().get_or_create(name="simulation")
    active = ReplayJob.objects.filter(state__in=ACTIVE)
    active.filter(deadline__lte=stamp).update(state="failed", token=None, expires=None)
    expired = active.filter(state="running", expires__lte=stamp)
    expired.filter(attempts__gte=ATTEMPTS).update(state="failed", token=None, expires=None)
    expired.update(state="pending", token=None, expires=None)
    return active


@transaction.atomic
def submit(run_id, version, clock=now):
    stamp = clock()
    active = _admission(stamp)
    existing = ReplayJob.objects.filter(run_id=run_id, version=label(version)).first()
    if existing:
        return existing
    if active.count() >= CAPACITY:
        raise ValueError("queue_full")
    return ReplayJob.objects.create(run_id=run_id, version=version, deadline=stamp + LIFETIME)


@transaction.atomic
def claim(clock=now):
    stamp = clock()
    active = _admission(stamp)
    if active.filter(state="running").count() >= MAX_ACTIVE:
        return None
    job = active.select_for_update().filter(state="pending").order_by("pk").first()
    if job:
        job.state = "running"
        job.attempts += 1
        job.token = uuid4()
        job.expires = min(stamp + LEASE, job.deadline)
        job.save()
    return job


def _owned(job_id, token, stamp):
    job = ReplayJob.objects.select_for_update().get(pk=job_id)
    if job.state != "running" or job.token != token or job.expires <= stamp:
        raise ValueError("lease_lost")
    return job


@transaction.atomic
def heartbeat(job_id, token, clock=now):
    stamp = clock()
    job = _owned(job_id, token, stamp)
    job.expires = min(stamp + LEASE, job.deadline)
    job.save(update_fields=["expires"])


def cancel(job_id):
    return ReplayJob.objects.filter(pk=job_id, state__in=ACTIVE).update(
        state="cancelled", token=None, expires=None)


@transaction.atomic
def checkpoint(job_id, token, solve, clock=now):
    job = _owned(job_id, token, clock())
    if job.checkpoint == "imported":
        persist_fits(job.run_id, job.version, solve)
        job.checkpoint = "persisted"
    elif job.checkpoint == "persisted":
        result = summary(job.run_id, job.version)
        job.state = "completed" if result["complete"] else "failed"
        job.checkpoint = "reconciled"
        job.token = None
        job.expires = None
    else:
        raise ValueError("invalid_checkpoint")
    # Roll back any decisions if the calculation outlived the lease.
    _owned(job_id, token, clock())
    job.save()
    return job
