from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from django.db import connection, connections
from django.test import TestCase, TransactionTestCase

from api.models import FixtureObservation, RunEvent, SimulationRun
from api.replay import ingest
from src.fixtures import fixture_rows


def sample():
    return dict(source="fixture", granule="pass", provider_id="local-1", origin="simulation",
                latitude=0, longitude=75, severity="Low", requires_task=True)


class ReplayTests(TestCase):
    def test_same_count_corruption_fails_before_reuse_or_fit(self):
        from api.decisions import persist_fits, summary
        from unittest.mock import Mock
        run = ingest("immutable", [sample()])
        # Simulate an inconsistent restore using only the disposable test DB.
        RunEvent._base_manager.filter(run=run).update(severity="changed")
        solver = Mock()
        for operation in (lambda: ingest("immutable", [sample()]),
                          lambda: persist_fits(run.pk, "v1", solver),
                          lambda: summary(run.pk, "v1")):
            with self.assertRaisesRegex(ValueError, "membership_conflict"):
                operation()
        solver.assert_not_called()

    def test_three_runs_and_changed_coordinates(self):
        row = sample()
        first = ingest("first", [row])
        self.assertEqual(ingest("first", [row]), first)
        second = ingest("second", [row])
        moved = dict(row, latitude=10)
        third = ingest("third", [moved])
        with self.assertRaisesRegex(ValueError, "request_conflict"):
            ingest("first", [moved])
        with self.assertRaisesRegex(ValueError, "duplicate_identity"):
            ingest("duplicate", [row, row])
        self.assertEqual(first.events.get().observation, second.events.get().observation)
        self.assertEqual(first.events.get().observation.payload["latitude"], 0)
        self.assertEqual(third.events.get().observation.payload["latitude"], 10)
        self.assertEqual(SimulationRun.objects.count(), 3)
        self.assertEqual(FixtureObservation.objects.count(), 2)
        self.assertEqual(RunEvent.objects.count(), 3)

    def test_reordered_import_and_classifier_version(self):
        import csv
        from statistics import mean, quantiles, stdev
        from src.fixtures import DATA
        with (DATA / "India_Methane_Hotspots.csv").open(encoding="utf-8-sig") as stream:
            raw = {r["system:index"]: int(r["count"]) for r in csv.DictReader(stream)}
        cuts = quantiles(raw.values(), n=100, method="inclusive")
        threshold = mean(raw.values()) + 2 * stdev(raw.values())
        rows = list(fixture_rows())
        self.assertEqual(set(raw), {row["provider_id"] for row in rows})
        for row in rows:
            count = raw[row["provider_id"]]
            self.assertEqual(row["severity"], "Severe" if count > cuts[84]
                             else "Moderate" if count > cuts[49] else "Low")
            self.assertEqual(row["requires_task"], count > threshold)
        first = ingest("original", rows)
        self.assertEqual(first, ingest("original", reversed(rows)))
        second = ingest("revision", reversed(rows), classifier="quantile-v2")
        self.assertEqual(FixtureObservation.objects.count(), 171)
        self.assertEqual(first.events.filter(requires_task=True).count(), 5)
        def membership(run):
            return set(run.events.values_list("observation_id", "identity", "severity", "requires_task"))
        self.assertEqual(membership(first), membership(second))
        self.assertEqual(first.classifier, "quantile-v1")
        with self.assertRaisesRegex(ValueError, "immutable"):
            first.events.update(severity="other")


class ConcurrentReplayTests(TransactionTestCase):
    def test_duplicate_and_distinct_requests(self):
        if connection.vendor != "mysql":
            # The independent MySQL group exercises real parallel writers.
            self.assertEqual(ingest("same", [sample()]), ingest("same", [sample()]))
            return
        barrier = Barrier(4)

        def issue(key):
            try:
                barrier.wait(timeout=15)
                return ingest(key, [sample()]).pk
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=4) as pool:
            ids = list(pool.map(issue, ["same", "same", "two", "three"]))
        self.assertEqual(ids[0], ids[1])
        self.assertEqual(len(set(ids)), 3)
        self.assertEqual(RunEvent.objects.count(), 3)
        self.assertEqual(FixtureObservation.objects.count(), 1)


class DecisionTests(TestCase):
    def setUp(self):
        from pathlib import Path
        import json
        from api.decisions import Decision
        records = json.loads((Path(__file__).resolve().parents[1] / "audit/worker.json").read_bytes())
        self.inputs = [dict(sample(), provider_id=str(i)) for i in range(5)]
        self.run = ingest("five", self.inputs)
        self.decisions = [Decision("converged" if ok else "nonconverged", estimate, truth)
                          for truth, estimate, _, ok in records["runs"][0]["actual"]]

    def solve(self, payload):
        return self.decisions[int(payload["provider_id"])]

    def test_five_fit_replay_and_idempotent_decisions(self):
        from unittest.mock import Mock
        from api.decisions import persist_fits, summary
        solve = Mock(side_effect=self.solve)
        result = persist_fits(self.run.pk, "captured", solve)
        self.assertEqual(result, persist_fits(self.run.pk, "captured", solve))
        self.assertEqual(solve.call_count, 5)
        self.assertEqual(summary(self.run.pk, "captured"), result)
        self.assertTrue(result["complete"])
        self.assertEqual(result["eligible"], 5)
        self.assertEqual(result["mean_ape"], 19.902)
        self.assertIn(228.0794, [d["estimate_kg_hr"] for d in result["decisions"]])
        from decimal import Decimal
        errors = []
        for row in result["decisions"]:
            source = RunEvent.objects.get(pk=row["event_id"], run=self.run).observation
            original = self.decisions[int(source.provider_id)]
            self.assertEqual(row["estimate_kg_hr"], original.estimate)
            truth = Decimal(str(original.truth))
            errors.append(abs(Decimal(str(original.estimate)) - truth) * 100 / truth)
        self.assertEqual(round(sum(errors) / len(errors), 3), Decimal("19.902"))

    def test_persistence_rollback_and_ineligible_outcomes(self):
        from api.decisions import Decision, persist_fits, summary
        from api.models import SimulatedFit
        from unittest.mock import patch
        from django.db import DatabaseError
        create = SimulatedFit.objects.create

        def fail(**fields):
            create(**fields)
            raise DatabaseError("fixture")

        with patch.object(SimulatedFit.objects, "create", side_effect=fail):
            with self.assertRaises(DatabaseError):
                persist_fits(self.run.pk, "v1", self.solve)
        self.assertFalse(summary(self.run.pk, "v1")["complete"])
        self.assertFalse(SimulatedFit.objects.exists())
        with self.assertRaises(SimulationRun.DoesNotExist):
            persist_fits(999999, "missing", self.solve)
        self.decisions[0] = Decision("converged", 1, None)
        result = persist_fits(self.run.pk, "v1", self.solve)
        self.assertEqual(result["eligible"], 4)
        for outcome in ("nonconverged", "skipped", "absent", "failed"):
            self.decisions[1] = Decision(outcome, 45, 100)
            result = persist_fits(self.run.pk, outcome, self.solve)
            self.assertFalse(result["complete"])
            self.assertIsNone(result["mean_ape"])
            self.assertEqual(result["eligible"], 3)

    def test_zero_denominators_and_abstentions(self):
        from api.decisions import Decision, persist_fits
        self.decisions = [Decision("converged", 0, 10), Decision("converged", 1, 0),
                          Decision("converged", 1, None), Decision("no_detection", None, 0),
                          Decision("invalid")]
        result = persist_fits(self.run.pk, "nullable", self.solve)
        self.assertEqual((result["eligible"], result["excluded"], result["expected"]), (1, 4, 5))
        self.assertFalse(result["complete"])
        self.assertIsNone(result["mean_ape"])
        self.assertEqual([r["ape"] for r in result["decisions"] if r["ape"] is not None], [100.])

    def test_private_revision_and_parent_scope(self):
        from api.decisions import persist_fits, save_draft
        from api.models import PrivateDraft, SimulatedFit
        fits = persist_fits(self.run.pk, "v1", self.solve)["decisions"]
        for _ in range(2):
            for row in fits[:3]:
                save_draft(self.run.pk, row["id"], 1, b"private")
        self.assertEqual(PrivateDraft.objects.count(), 3)
        other = ingest("other", self.inputs)
        with self.assertRaises(SimulatedFit.DoesNotExist):
            save_draft(other.pk, fits[0]["id"], 2, b"other")
        with self.assertRaisesRegex(ValueError, "conflict"):
            save_draft(self.run.pk, fits[0]["id"], 1, b"changed")
        save_draft(self.run.pk, fits[0]["id"], 2, b"revised")
        updated = persist_fits(other.pk, "v2", self.solve)["decisions"]
        save_draft(other.pk, updated[0]["id"], 1, b"other")
        self.assertEqual(PrivateDraft.objects.filter(review="quarantined", attribution="unknown").count(), 5)
        self.assertEqual(bytes(PrivateDraft.objects.get(fit_id=fits[0]["id"], revision=1).content), b"private")


class LeaseTests(TestCase):
    def setUp(self):
        from django.utils.timezone import now
        self.stamp = now()
        self.run = ingest("leased", [sample()])

    def clock(self):
        return self.stamp

    def test_restart_fencing_and_checkpoint_retry(self):
        from api import jobs
        from api.decisions import Decision
        from unittest.mock import Mock
        solve = Mock(return_value=Decision("converged", 2, 1))
        original = jobs.submit(self.run.pk, "v1", self.clock)
        self.assertEqual(original, jobs.submit(self.run.pk, "v1", self.clock))
        first = jobs.claim(self.clock)
        self.stamp += jobs.LEASE
        next_job = jobs.claim(self.clock)
        with self.assertRaisesRegex(ValueError, "lease_lost"):
            jobs.checkpoint(first.pk, first.token, solve, self.clock)
        jobs.heartbeat(first.pk, next_job.token, self.clock)
        jobs.checkpoint(first.pk, next_job.token, solve, self.clock)
        self.stamp += jobs.LEASE
        last = jobs.claim(self.clock)
        done = jobs.checkpoint(last.pk, last.token, solve, self.clock)
        self.assertEqual(done.state, "completed")
        self.assertEqual(done.attempts, jobs.ATTEMPTS)
        solve.assert_called_once()
        self.assertIsNone(jobs.claim(self.clock))

    def test_timeout_rollback_and_attempt_budget(self):
        from api import jobs
        from api.decisions import Decision
        from api.models import SimulatedFit

        def timeout(_):
            self.stamp += jobs.LEASE
            return Decision("converged", 1)

        job = jobs.submit(self.run.pk, "v1", self.clock)
        for _ in range(jobs.ATTEMPTS):
            claimed = jobs.claim(self.clock)
            with self.assertRaisesRegex(ValueError, "lease_lost"):
                jobs.checkpoint(job.pk, claimed.token, timeout, self.clock)
        self.assertIsNone(jobs.claim(self.clock))
        job.refresh_from_db()
        self.assertEqual(job.state, "failed")
        self.assertFalse(SimulatedFit.objects.exists())

    def test_budget_and_cancellation(self):
        from api import jobs
        for i in range(jobs.CAPACITY):
            jobs.submit(self.run.pk, str(i), self.clock)
        with self.assertRaisesRegex(ValueError, "queue_full"):
            jobs.submit(self.run.pk, "over", self.clock)
        active = [jobs.claim(self.clock) for _ in range(jobs.MAX_ACTIVE)]
        self.assertIsNone(jobs.claim(self.clock))
        self.assertEqual(jobs.cancel(active[0].pk), 1)
        self.assertIsNotNone(jobs.claim(self.clock))
        self.stamp += jobs.LIFETIME
        self.assertIsNone(jobs.claim(self.clock))
        self.assertEqual(jobs.ReplayJob.objects.filter(state="cancelled").count(), 1)


class LineageTests(TestCase):
    def test_mixed_ancestry_and_unverified_products_are_never_released(self):
        from src.lineage import Evidence
        from src.fixtures import digest
        simulated = Evidence("fixture", "simulation", "received", digest("fixture"))
        mixed = Evidence("catalog", "observed", "received", digest("rate"),
                         "2026-01-01", "verified", parents=(simulated,))
        child = Evidence("derived", "observed", "received", digest(1),
                         "2026-01-01", "verified", parents=(mixed,))
        unknown = Evidence("catalog", "unknown", "received", digest(2))
        self.assertEqual(child.disposition, "mixed")
        for sink in ("observed", "report", "delivery"):
            for record in (mixed, child, simulated, unknown):
                self.assertFalse(record.allows(sink))
        self.assertEqual(sum(simulated.allows("observed") for _ in range(5)), 0)
        with self.assertRaisesRegex(ValueError, "simulation_only"):
            ingest("false-live", [dict(sample(), origin="observed")])
        self.assertFalse(SimulationRun.objects.exists())

    def test_unavailable_outcomes(self):
        from src.lineage import acquire
        from src.containment import AcquisitionUnavailable
        from unittest.mock import Mock
        for source in ("gee", "catalog", "inventory", "wind"):
            for reason in ("empty", "unavailable", "failed", "rejected", "malformed"):
                fetch = Mock(side_effect=AcquisitionUnavailable(source, reason))
                self.assertEqual(acquire(source, fetch).disposition, reason)
                fetch.assert_called_once()
