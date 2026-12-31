from unittest import TestCase
from unittest.mock import patch

from src.validation import bounds, count, nearby, window


class InputTests(TestCase):
    def test_numeric_and_time_boundaries(self):
        self.assertEqual(nearby(0, "0", "1.5"), (0, 0, 1.5))
        for value in (None, True, "nan", float("inf"), "1e500", 91):
            with self.assertRaises(ValueError):
                nearby(value, 0, 1)
        for box in ((0, 0, 70, 2), (2, 1, 1, 3), (0, -91, 1, 1), (1, 2)):
            with self.assertRaises(ValueError):
                bounds(box)
        self.assertEqual(window("2025-01-01T01:00+01:00", "2025-01-01")[0],
                         "2025-01-01T00:00:00+00:00")
        for start in ("2025-01-02", "2024-05-01T13:05", "invalid", "1990-01-01"):
            with self.assertRaises(ValueError):
                window(start, "2025-01-01")
        for value in (-1, 0, 1.5, 1001):
            with self.assertRaises(ValueError):
                count(value, 1000)

    def test_invalid_input_precedes_access(self):
        from src.data.carbonmapper import CarbonMapperClient
        from src.data.infrastructure import InfrastructureDB
        from src.plume.wind import WindField

        with patch("requests.get") as get, patch.object(InfrastructureDB, "load_facilities") as load:
            with self.assertRaises(ValueError):
                CarbonMapperClient(token="").search_plumes((1, 1, 2, 2), limit=99999)
            with self.assertRaises(ValueError):
                WindField(use_live=True).get_wind(10, 181)
            with self.assertRaises(ValueError):
                InfrastructureDB().find_nearest(0, 0, "nan")
            get.assert_not_called()
            load.assert_not_called()
