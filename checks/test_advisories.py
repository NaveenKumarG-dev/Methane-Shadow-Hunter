from unittest import TestCase
from unittest.mock import patch

from checks import advisories


class AdvisoryGateTests(TestCase):
    def test_block_on_dependency_change_missing_results_or_advisories(self):
        with patch.object(advisories, "packages", return_value=[("npm", "example", "1.2.3")]), \
                patch.object(advisories, "lookup", return_value=[{}]):
            clean = advisories.scan()
            advisories.verify_snapshot(clean)
            for change in ({"matches": None}, {"matches": {"npm example 1.2.3": ["fixture"]}},
                           {"coordinates": 0}, {"input_sha256": "changed"}, {"utc": ""}):
                with self.assertRaises(ValueError):
                    advisories.verify_snapshot(dict(clean, **change))

    def test_no_external_data_for_malformed_package(self):
        with patch.object(advisories, "urlopen") as send:
            with self.assertRaises(ValueError):
                advisories.lookup([("npm", "file:private", "1.2.3")])
            send.assert_not_called()
