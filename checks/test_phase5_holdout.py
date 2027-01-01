"""No study labels, signatures or release authority in these fixtures."""
from dataclasses import replace
from unittest import TestCase

from checks.phase5_holdout import Evaluation, Opportunity, check_partition, describe


class HoldoutTests(TestCase):
    def setUp(self):
        self.train = Opportunity("e1", "s1", "g1", "west", "dry-23", "2023-04-01",
                                 "2023-04-02", 0, 179.999, "2023-03-31")
        self.test = Opportunity("e2", "s2", "g2", "east", "wet-24", "2024-05-01",
                                "2024-05-02", 0, -178, "2024-04-30")
        self.options = dict(protocol_frozen="2023-05-01", inventory_frozen="2023-04-28",
                            opened="2024-06-01", buffer_m=500)

    def test_disjoint_holdout(self):
        self.assertEqual(check_partition([self.train], [self.test, self.test], **self.options), 1)
        for key in ("event", "site", "scene", "region", "season"):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "shared_" + key):
                check_partition([self.train], [replace(self.test, **{key: getattr(self.train, key)})],
                                **self.options)

    def test_leakage_and_freeze(self):
        for change in (dict(background_available=self.test.start), dict(longitude=-179.999),
                       dict(start=self.train.end, background_available="2023-03-31"), dict(event="")):
            with self.assertRaises(ValueError):
                check_partition([self.train], [replace(self.test, **change)], **self.options)
        for key in ("protocol_frozen", "inventory_frozen"):
            with self.assertRaisesRegex(ValueError, "late_freeze"):
                check_partition([self.train], [self.test], **dict(self.options, **{key: "2024-06-01"}))

    def test_distinct_support_denominators(self):
        rows = [Evaluation("a", 0, 3), Evaluation("b", 10, 8, (7, 10)),
                Evaluation("c", 20, 24, (22, 27)), Evaluation("d", 10, None),
                Evaluation("e", None, 12, (1, 50))]
        self.assertEqual(describe(rows), dict(
            events=5, missing_truth=1, missing_estimate=1, positive_pairs=2, zero_pairs=1,
            zero_positive_estimates=1, bias=1, mae=3, unavailable_fraction=.4,
            interval_pairs=2, empirical_coverage=.5, mean_width=4))
        for subset in ([], rows[:1], rows[3:]):
            self.assertIsNone(describe(subset)["empirical_coverage"])
            self.assertIsNone(describe(subset)["mean_width"])

    def test_invalid_evidence(self):
        one = Evaluation("a", 10, 9, (8, 11))
        for rows in ([one, one], [replace(one, estimate=None)], [replace(one, interval=(11, 8))],
                     [replace(one, truth=float("nan"))], [replace(one, interval=(0, float("inf")))]):
            with self.assertRaises(ValueError):
                describe(rows)
