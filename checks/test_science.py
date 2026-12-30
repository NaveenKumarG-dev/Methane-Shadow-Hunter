"""Equation and coordinate controls. No inference about field performance."""
from math import degrees, isclose
from unittest import TestCase

import torch
from pyproj import Transformer

from src.data.infrastructure import InfrastructureDB
from src.plume.gaussian_plume import GaussianPlumeModel


class ReferenceTests(TestCase):
    def test_haversine_axis_order_and_known_offset(self):
        distance = InfrastructureDB._haversine
        self.assertAlmostEqual(distance(0, 0, 0, 1), 111.195, delta=.001)
        self.assertAlmostEqual(distance(60, 0, 60, 1), 55.597, delta=.001)
        # UTM central meridian intersects the equator at 500 km false easting.
        transform = Transformer.from_crs(4326, 32643, always_xy=True)
        east, north = transform.transform(75, 0, errcheck=True)
        self.assertAlmostEqual(east, 500000, delta=.001)
        self.assertAlmostEqual(north, 0, delta=.001)
        inverse = Transformer.from_crs(32643, 4326, always_xy=True)
        lon, lat = inverse.transform(east + 100, north, errcheck=True)
        # First-order equatorial arc at the central scale of UTM on WGS 84.
        expected_lon = 75 + degrees(100 / (0.9996 * 6378137))
        self.assertAlmostEqual(lon, expected_lon, delta=1e-8)
        self.assertAlmostEqual(lat, 0, delta=1e-8)
        self.assertLess(abs(transform.transform(lon, lat)[0] - east - 100), .001)

    def test_reflected_gaussian_at_ground(self):
        model = GaussianPlumeModel(.01)
        x = torch.tensor([1000., 1000., 1000., -1000.], dtype=torch.float64)
        y = x.new_tensor([-50., 0., 50., 0.])
        z = torch.zeros_like(y)
        with torch.no_grad():
            c = model(x, y, z, 3)
            self.assertTrue(isclose(c[1].item(), 2.20282e-7, rel_tol=1e-5))
            self.assertEqual(c[0], c[2])
            self.assertEqual(c[3], 0)
            torch.testing.assert_close(c, 2 * model(x, y, z, 6), rtol=1e-10, atol=1e-17)
