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
        rows = list(fixture_rows())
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
