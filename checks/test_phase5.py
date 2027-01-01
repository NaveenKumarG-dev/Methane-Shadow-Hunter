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

    def test_default_cli_and_stalled_refinement(self):
        from unittest.mock import patch
        solver = PlumeInverter()
        data = solver.create_synthetic_observation(100/3600, seed=42)
        inputs = [data[k] for k in ("observed_concentrations", "receptor_x", "receptor_y", "receptor_z")]
        result = solver.invert(*inputs)
        self.assertTrue(result.converged)
        self.assertLess(result.n_iterations, solver.max_iter)
        self.assertIsNone(result.independent_rate)
        with patch.object(torch.optim.LBFGS, "step", return_value=None):
            stalled = PlumeInverter(adam_limit=0, min_iterations=0).invert(*inputs)
        self.assertEqual((stalled.reason, stalled.refinement_steps), ("refinement_stalled", 1))
        self.assertIsNone(stalled.estimated_Q_kg_hr)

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


class ScreenTests(unittest.TestCase):
    def test_seven_observations(self):
        from dataclasses import replace
        from pathlib import Path
        import json
        import pandas as pd
        from src.fusion.screen import screen, Sample
        from src.fusion.hotspot_detector import HotspotDetector

        baseline = [Sample(str(i), "2023-01-01", "2023-01-02", value, "dry", True)
                    for i, value in enumerate([1790, 1800, 1810])]
        sample = Sample("holdout", "2024-01-01", "2024-01-02", 1880, "dry")
        history = baseline + [replace(baseline[0], scene="late", available="2024-01-01", xch4_ppb=1e5),
                              replace(sample, scene="future", observed="2025-01-01", available="2025-01-01")]
        rows = json.loads((Path(__file__).parents[1] / "audit/observations.json").read_bytes())["mock_s5p"]["rows"]
        with self.assertRaises(ValueError):
            HotspotDetector().detect(pd.DataFrame(rows))
        counts = pd.Series([r["count"] for r in rows])
        self.assertEqual((counts > counts.mean() + 2 * counts.std()).sum(), 0)
        for method, expected in (("regional", 5), ("seasonal_mad", 3), ("upwind", 5)):
            results = [screen(replace(sample, xch4_ppb=row["ch4_val"]), history, method=method)
                       for row in rows]
            self.assertEqual(sum(r["flagged"] for r in results), expected)
            self.assertEqual(results[-1]["background_ids"], ["0", "1", "2"])
            self.assertTrue(results[-1]["flagged"])
        self.assertEqual(screen(sample, history)["score_sd"], 8)
        self.assertIsNone(screen(sample, [replace(b, xch4_ppb=1800) for b in baseline])["flagged"])
        self.assertIsNone(screen(replace(sample, xch4_ppb=None), history)["flagged"])
        self.assertFalse(screen(replace(sample, xch4_ppb=1820), history)["flagged"])


class TransportTests(unittest.TestCase):
    def setUp(self):
        from src.plume.wind import ArchiveWind, Event
        self.event = Event("2024-05-01T10:00Z", 0, 0, 5., "D")
        self.wind = ArchiveWind("record-a", "2024-05-01T09:50Z", 0, 0, 5., 3., 270., .2, 5., "D")

    def test_wind_rotation_and_eligibility(self):
        from dataclasses import replace
        from src.plume.wind import aligned, select_archive, WindField
        from src.plume.products import transport_control
        from src.containment import AcquisitionUnavailable
        for angle, target in [(0, (-.01, 0)), (90, (0, -.01)), (180, (.01, 0)), (270, (0, .01))]:
            x, y = aligned((0, 0), target, angle)
            self.assertGreater(x, 1100)
            self.assertAlmostEqual(y, 0, delta=1e-8)
            self.assertAlmostEqual(aligned((0, 0), target, (angle+180)%360)[0], -x)
        self.assertGreater(aligned((0, 0), (.01, 0), 270)[1], 1100)
        for change in (dict(observed="2024-05-01T10:01Z"), dict(observed="2024-05-01T09:29Z"),
                       dict(latitude=.1), dict(height_m=None), dict(height_m=10),
                       dict(speed_ms=.2), dict(direction_sd=None), dict(stability="C")):
            self.assertIsNone(select_archive(self.event, [replace(self.wind, **change)]))
        self.assertIsNone(transport_control(replace(self.event, height_m=None), [self.wind], [], [])["simulation_kg_h"])
        with self.assertRaises(AcquisitionUnavailable):
            WindField(use_live=True).get_wind(0, 0, self.event.timestamp)
        for params in (dict(stability_class="X"), dict(source_height=-1)):
            with self.assertRaises(ValueError):
                GaussianPlumeModel(**params)

    def test_provider_separation(self):
        from dataclasses import replace
        from src.data.catalog import Item
        from src.plume.products import provider_record, independent_decision, transport_control
        from pyproj import Geod
        item = Item("p", self.event.timestamp, ((0, 0, 0, 0),), None, 0., None,
                    "unknown", "unknown", None, None, None)
        field, x, y, z = control()
        lon, lat, _ = Geod(ellps="WGS84").fwd(z, z, np.degrees(np.arctan2(x, y)), np.hypot(x, y))
        receptors = list(zip(lat, lon, z))
        for rate, uncertainty in ((0., None), (123., 4.), (None, None)):
            if rate is not None:
                disclosed = provider_record(replace(item, rate=rate, uncertainty=uncertainty))
                self.assertEqual((disclosed["rate"], disclosed["uncertainty"], disclosed["identity"]),
                                 (rate, uncertainty, "p"))
            result = transport_control(self.event, [self.wind], receptors, field)
            self.assertEqual(result["weather"]["record"], "record-a")
            self.assertAlmostEqual(result["simulation_kg_h"], 36., delta=1e-4)
            self.assertIsNone(independent_decision(field)["rate_kg_h"])
        self.assertIsNone(transport_control(self.event, [self.wind], receptors, None)["simulation_kg_h"])
        self.assertEqual(independent_decision(None)["reason"], "missing_field")


class AttributionTests(unittest.TestCase):
    def test_hypotheses(self):
        from dataclasses import replace
        from src.data.sites import District, Site, freeze
        from src.fusion.spatial_join import hypotheses
        from src.plume.wind import ArchiveWind, Event

        event = Event("2024-05-01T10:00Z", 0, 0, 5., "D")
        wind = ArchiveWind("fixture", "2024-05-01T09:50Z", 0, 0, 5., 3., 270., .2, 5., "D")
        district = District("zone", (-1, -1, 1, 1), "2023-01-01", "2025-01-01")
        west = Site("west", "Fixture", "industrial_site", (-.011, -.001, -.01, .001), "coal",
                    "test", "active", district.start, district.end, "ref", ("independent_fixture",), True)
        east = replace(west, identity="east", extent=(.001, -.0001, .002, .0001))
        rival = replace(west, identity="rival", extent=(-.012, -.001, -.01, .001), sector="waste")

        def packet(sites, error=10, winds=(wind,)):
            frozen = freeze(sites, district, "2024-02-01", "test census")
            return hypotheses(event, winds, frozen, sector="coal", location_error_m=error)

        one = packet([east, west])
        self.assertEqual(one, packet([west, east]))
        self.assertEqual(one["decision"], "review_only")
        self.assertEqual(one["candidates"][0]["site_id"], "west")
        self.assertEqual(one["attribution"], "unknown")
        for row in (packet([]), packet([east]), packet([west, rival]), packet([west], error=1000),
                    packet([replace(west, end="2024-03-01")]), packet([west], winds=[]),
                    packet([west, replace(west, identity="copy")]),
                    packet([west], winds=[replace(wind, from_deg=90)])):
            self.assertEqual((row["decision"], row["attribution"]), ("abstain", "unknown"))


class SensitivityTests(unittest.TestCase):
    def test_no_release_and_scenario_spread(self):
        from checks.phase5_sensitivity import sensitivity
        zero = PlumeInverter.create_synthetic_observation(0.)
        self.assertFalse(zero["observed_concentrations"].any())
        field, x, y, z = control()
        empty = sensitivity(z, x, y, z)
        self.assertIsNone(empty["sd_kg_h"])
        self.assertEqual(sensitivity(field, x, z, z), empty)
        base = sensitivity(field, x, y, z)
        scaled = sensitivity(field * 1e9, x, y, z, units="ug/m3")
        self.assertIsNone(base["interval"])
        self.assertEqual(base["unavailable"], 0)
        self.assertGreater(base["sd_kg_h"], 0)
        for key in ("mean_kg_h", "sd_kg_h"):
            self.assertAlmostEqual(base[key], scaled[key], delta=1e-10)

    def test_replay_against_saved_diagnostics(self):
        import csv
        from checks.phase5_replay import cases, evaluate, AUDIT
        with (AUDIT.parent / "checks/phase5-scenarios.csv").open() as f:
            saved = list(csv.DictReader(f))
        designs = list(cases())
        self.assertEqual((len(designs), len(saved)), (170, 170))
        for i, row in enumerate(saved):
            self.assertEqual(row["interval"], "unavailable")
            self.assertLessEqual(int(row["adam"]) + int(row["refinement"]), 170)
            self.assertGreater(int(row["evaluations"]), int(row["adam"]) + int(row["refinement"]))
            if i in (0, 55, 81, 169):
                actual = evaluate(*designs[i])
                self.assertEqual(actual["status"], row["status"])
                self.assertAlmostEqual(actual["simulation_kg_h"], float(row["simulation_kg_h"]), delta=1e-6)


class IndependenceTests(unittest.TestCase):
    def test_external_truth_is_evaluation_only(self):
        from src.plume.comparison import comparison
        from src.plume.products import independent_decision
        from checks.phase5_replay import BUDGET
        field, x, y, z = control()
        solver = PlumeInverter(**BUDGET)
        for argument in ("true_Q_kg_hr", "provider_rate"):
            with self.assertRaises(TypeError):
                solver.invert(field, x, y, z, **{argument: 999})
        q = solver.invert(field, x, y, z).estimated_Q_kg_hr
        self.assertAlmostEqual(q, 36, delta=1e-4)
        for truth in (0, 100, 999, None):
            self.assertEqual(comparison("converged", q, truth)["estimate_kg_hr"], q)
        # Replace the Gaussian lateral profile with a uniform strip and finite
        # sampling width. This deliberately incompatible field has no flux gate.
        box = np.where(abs(y) <= x / 8, .01 / (3 * x / 4 * 100), 0.)
        self.assertGreater(np.count_nonzero(box), 4)
        result = solver.invert(box, x, y, z)
        self.assertIsNone(result.independent_rate)
        self.assertIsNone(independent_decision(box)["rate_kg_h"])
        self.assertIsNone(result.confidence_interval)

    def test_no_live_capability(self):
        from src.containment import resolve_policy
        from src.run_service import execute
        from unittest.mock import Mock
        run = Mock(side_effect=AssertionError)
        out = execute(resolve_policy("live"), simulation=run)
        run.assert_not_called()
        self.assertEqual(out["attribution"], "unknown")
        self.assertIsNone(out["independent_rate"])
        self.assertIsNone(out["interval"])
        self.assertFalse(any(value for key, value in out["policy"].items() if key != "mode"))
