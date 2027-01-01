"""Scientific controls using disconnected scenarios only."""
import unittest
import numpy as np
import torch

from src.plume.inversion import PlumeInverter
from src.plume.gaussian_plume import GaussianPlumeModel


def control():
    data = PlumeInverter.create_synthetic_observation(.01, seed=1101, noise_level=0)
    return [data[name] for name in ("observed_concentrations", "receptor_x", "receptor_y", "receptor_z")]


class SolverTests(unittest.TestCase):
    def test_abstentions(self):
        a, x, y, z = control()
        for inputs, state in (
            ((None, x, y, z), "unavailable"), ((a[:-1], x, y, z), "invalid"),
            ((a[:, None], x, y, z), "invalid"), ((a, x, y, z-1), "invalid"),
            ((a, x, y + np.nan, z), "invalid"), ((a + np.inf, x, y, z), "invalid"),
            ((z, x, y, z), "no_detection"), ((z + 1e-17, x, y, z), "no_detection"),
            ((z + 1, x, y, z), "insufficient_support"), ((a, x, z, z), "insufficient_support"),
            ((a, -x, y, z), "insufficient_support"), ((a, x, y+1e5, z), "insufficient_support"),
            ((a[:2], x[:2], y[:2], z[:2]), "insufficient_support"),
            ((np.r_[1., z[1:]], x, y, z), "insufficient_support"),
        ):
            result = PlumeInverter().invert(*inputs)
            self.assertEqual(result.status, state)
            self.assertFalse(result.converged)
            self.assertEqual(result.n_iterations, 0)
            self.assertIsNone(result.estimated_Q_kg_hr)
            self.assertIsNone(result.confidence_interval)

    def test_budget_boundaries(self):
        inputs = control()
        for budget in (0, 10, 3000, 3001):
            result = PlumeInverter(max_iterations=budget, min_iterations=4000).invert(*inputs)
            self.assertEqual(result.status, "exhausted" if budget else "invalid")
            self.assertEqual(result.adam_steps, min(3000, budget))
            self.assertEqual(result.refinement_steps, int(budget > 3000))
            self.assertFalse(result.converged)
            if budget:
                self.assertGreater(result.evaluations, budget)
                self.assertTrue(np.isfinite(result.final_loss))

    def test_final_objective_and_units(self):
        field, *coords = control()
        for factor, units in ((1, "kg/m3"), (1e9, "ug/m3")):
            result = PlumeInverter(min_iterations=1, max_iterations=10).invert(
                field * factor, *coords, units=units)
            self.assertTrue(result.converged)
            self.assertLess(result.n_iterations, 10)
            self.assertAlmostEqual(result.estimated_Q_kg_hr, 36., delta=1e-5)
            self.assertIsNone(result.confidence_interval)
            self.assertIsNone(result.independent_rate)
            model = GaussianPlumeModel(result.estimated_Q_kg_s, result.estimated_source_x,
                                       result.estimated_source_y)
            with torch.no_grad():
                residual = model(*map(torch.as_tensor, coords), 3).numpy() - field
            self.assertAlmostEqual(result.final_loss, np.mean((residual / field.max())**2), delta=1e-14)
