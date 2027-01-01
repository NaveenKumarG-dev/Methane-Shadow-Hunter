"""Disconnected product qualification regressions."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import numpy as np
import rasterio
from rasterio.transform import from_origin, rowcol

from src.data.sentinel5p import Sentinel5PClient
from src.fixtures import DATA, DEMO_FILES, fixture_frame, verify_bundle


class ExportTests(TestCase):
    def test_retired_exports(self):
        for purpose in ("benchmark", "operational"):
            with self.assertRaisesRegex(ValueError, "unqualified"):
                verify_bundle(purpose=purpose)
        with TemporaryDirectory() as directory:
            (Path(directory) / next(iter(DEMO_FILES))).write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "digest"):
                verify_bundle(Path(directory))

    def test_native_intersections(self):
        frame, candidates = fixture_frame()
        client = Sentinel5PClient(DATA)
        grid = client.load_ch4_raster()
        flags = client.load_ch4_raster("India_Methane_Hotspot_Map.tif")
        self.assertEqual((grid.crs, grid.transform, grid.data.shape),
                         (flags.crs, flags.transform, flags.data.shape))
        self.assertEqual((grid.valid.sum(), (~grid.valid).sum()), (31151, 64429))
        self.assertEqual((len(frame), len(candidates), flags.data.sum()), (171, 5, 522))
        y, x = rowcol(grid.transform, frame.longitude, frame.latitude)
        self.assertTrue(((y >= 0) & (x >= 0) & (y < 295) & (x < 324)).all())
        self.assertEqual(flags.data[y, x].sum(), 53)
        self.assertEqual((~grid.valid[y, x]).sum(), 1)
        self.assertTrue((flags.valid & (flags.data == 0) & ~grid.valid).any())
        native, valid = flags.categorical(1)
        np.testing.assert_array_equal(native, flags.data)
        np.testing.assert_array_equal(valid, flags.valid)
        reduced, support = flags.categorical(2)
        blocks = np.pad(flags.data.filled(0), ((0, 1), (0, 0))).reshape(148, 2, 162, 2)
        votes = blocks.sum(axis=(1, 3))
        np.testing.assert_array_equal(reduced.mask, votes == 2 * support)
        np.testing.assert_array_equal(reduced.data, votes > 2 * support)
        for raster, binary in ((grid, False), (flags, True)):
            mean, support = raster.aggregate(4, binary=binary)
            self.assertEqual(support.sum() * 16, raster.valid.sum())
            self.assertAlmostEqual(np.nansum(mean * support * 16), raster.data.sum(), places=5)

    def test_projected_masks(self):
        from os import pathsep
        from rasterio._env import get_proj_data_search_paths, set_proj_data_search_path
        with TemporaryDirectory() as folder, rasterio.Env(PROJ_NETWORK="OFF"):
            self.addCleanup(set_proj_data_search_path, pathsep.join(get_proj_data_search_paths()))
            set_proj_data_search_path(str(Path(rasterio.__file__).parent / "proj_data"))
            path = Path(folder) / "partial.tif"
            with rasterio.open(path, "w", driver="GTiff", width=4, height=2, count=1,
                               dtype="float32", crs="EPSG:3857", nodata=-99,
                               transform=from_origin(100, 200, 10, 10)) as dst:
                dst.write(np.array([[0, 4, -99, np.inf], [8, np.nan, -np.inf, -99]], "f4"), 1)
                dst.write_mask(np.array([[255]*4, [0, 255, 255, 255]], "uint8"))
            grid = Sentinel5PClient(Path(folder)).load_ch4_raster(path.name)
            self.assertEqual(grid.crs, "EPSG:3857")
            self.assertEqual(grid.data.mean(), 2)
            mean, support = grid.aggregate(2)
            np.testing.assert_equal(mean, [[2, np.nan]])
            np.testing.assert_equal(support, [[0.5, 0]])


class OpportunityTests(TestCase):
    def test_independent_support_and_weights(self):
        from dataclasses import replace
        from src.data.opportunities import Pass, composite

        a = Pass("a", "1", "r1", "2024-03-15T00:00Z", (-1, -1, 1, 1), 5000, 1, "clear", 1800, 2)
        b = replace(a, granule="b", orbit="2", timestamp="2024-03-15T03:00Z",
                    support=.5, value_ppb=1860, precision_ppb=1)
        gaps = [replace(a, granule="c", orbit="3", qa="cloud"),
                replace(a, granule="d", orbit="4", support=0),
                replace(a, granule="e", orbit="5", precision_ppb=None)]
        rows = [replace(a, granule="f", support=.1), a, a, b, *gaps]
        for order in (rows, reversed(rows)):
            out = composite(0, 0, order)
            self.assertEqual((out["valid"], out["opportunities"], out["valid_support"]), (2, 5, 1.5))
            self.assertAlmostEqual(out["mean_ppb"], 1840, delta=1e-9)
            self.assertCountEqual([r["decision"] for r in out["ledger"]],
                                  ["overlap", "selected", "duplicate", "selected",
                                   "rejected", "unavailable", "rejected"])
        for missing in ([], gaps):
            self.assertIsNone(composite(0, 0, missing)["mean_ppb"])
        with self.assertRaises(ValueError):
            composite(0, 0, [a, replace(a, revision="r2")])


class CatalogTests(TestCase):
    square = [[[-1, -1], [1, -1], [1, 1], [-1, 1], [-1, -1]]]

    def feature(self, name, **props):
        return {"type": "Feature", "id": name, "collection": "fixture-ch4-v1",
                "geometry": {"type": "Polygon", "coordinates": self.square},
                "properties": {"units": "kg/h", "gas": "CH4", "cm:emission": 0,
                               "datetime": "2024-01-01T12:00Z", **props}}

    def test_mixed(self):
        from src.data.catalog import replay
        a = self.feature("a", sector="other")
        b = self.feature("b", source=[0, 0])
        b["geometry"] = {"type": "MultiPolygon", "coordinates": [self.square]}
        batch = [a, b, a, dict(a, geometry=None), self.feature("c", units="g"),
                 self.feature("d", **{"cm:emission": None}), self.feature("e", uncertainty=-1)]
        cat = replay(lambda _: dict(features=batch, matched=len(batch), next=None))
        self.assertFalse(cat.complete)
        self.assertEqual((len(cat.items), len(cat.duplicates), len(cat.rejected)), (2, 1, 4))
        item = cat.items["a"]
        self.assertEqual((item.source_point, item.rate, item.sector, item.quality, item.uncertainty),
                         (None, 0, "unknown", "unknown", None))
        self.assertEqual(cat.items["b"].source_point, (0, 0))

    def test_paged_simulation(self):
        from types import SimpleNamespace
        from src.data.catalog import replay
        from src.fusion.tasking_simulator import TaskingSimulator
        sim = TaskingSimulator()
        tasks = sim.create_tasking_requests(
            [SimpleNamespace(hotspot_id=str(i), latitude=i, longitude=0) for i in range(22)], 15)
        for task in tasks:
            task.requested_at = "2024-01-01T00:00Z"
            self.assertEqual(task.status, "simulated")
        fields = dict(platform=tasks[0].satellite, quality="clear", coverage=1,
                      request=tasks[0].request_id)
        a = self.feature("a", **fields)
        pages = {None: dict(features=[a, self.feature("old", **fields, datetime="2023-01-01T00:00Z")],
                            matched=5, next="p2"),
                 "p2": dict(features=[a, self.feature("gap", **dict(fields, coverage=0)),
                                      self.feature("far", **dict(fields, request=tasks[3].request_id))],
                            matched=5, next=None)}
        catalog = replay(pages.__getitem__)
        self.assertTrue(catalog.complete)
        self.assertEqual((catalog.pages, len(catalog.items)), (2, 4))
        result = sim.reconcile(catalog)
        self.assertEqual(result[0], ("0", "simulation_match", ("a",)))
        self.assertEqual([row[1] for row in result[1:]], ["unmatched"] * 14 + ["untasked"] * 7)

        def late(cursor):
            if cursor:
                raise TimeoutError
            return pages[cursor]

        for incomplete in (replay(late), replay({None: pages[None]}.__getitem__),
                           replay(pages.__getitem__, max_pages=1),
                           replay(lambda _: pages[None]), replay(lambda _: dict(pages[None], next=None))):
            self.assertFalse(incomplete.complete)
            self.assertEqual(sim.reconcile(incomplete)[0], ("0", "incomplete", ()))


class InventoryTests(TestCase):
    def test_freeze(self):
        from dataclasses import replace
        from json import loads
        from src.data.sites import District, Site, freeze, check_freeze

        district = District("test-rectangle", (0, 0, 10, 10), "2023-01-01", "2025-01-01")
        site = Site("id", "Example", "industrial_site", (1, 1, 2, 2), "coal", "Example operator",
                    "active", "2023-12-01", "2025-01-01", "fixture record", ("independent_fixture",), True)

        def snapshot(rows):
            return freeze(rows, district, "2024-01-01", "fixture census v1")

        def selected(frozen, purpose="simulation", date="2024-02-01"):
            return check_freeze(*frozen, date, purpose=purpose)

        for change in ({"extent": (1, 1)}, {"extent": (0, 0, 2, 2)}, {"kind": "park"},
                       {"kind": "office", "name": "Example oil and gas"}, {"status": "inactive"},
                       {"operator": "unknown"}, {"reviewed": False}, {"evidence": ""},
                       {"start": "2024-05-01"}, {"lineage": ("independent_fixture", "plume")},
                       {"lineage": ("candidate",), "name": "Renamed"}):
            self.assertEqual(selected(snapshot([replace(site, **change)])), [])
        self.assertEqual(selected(snapshot([site, site])), [])
        self.assertEqual(selected(snapshot([site, replace(site, identity="b", sector="waste")])), [])
        sites = [site, replace(site, identity="b", extent=(3, 3, 4, 4), sector="waste"),
                 replace(site, identity="c", extent=(4, 4, 5, 5), sector="agriculture")]
        frozen = snapshot(sites)
        self.assertEqual(frozen, snapshot(reversed(sites)))
        self.assertEqual(len(selected(frozen)), 3)
        self.assertEqual(loads(frozen[0])["missing_sectors"], ["oil_gas", "other_industry"])
        with self.assertRaises(ValueError):
            selected(frozen, date="2024-01-01")
        with self.assertRaises(ValueError):
            selected((frozen[0].replace("coal", "waste"), frozen[1]))
        for purpose in ("evaluation", "reporting"):
            with self.assertRaises(ValueError):
                selected(frozen, purpose)

    def test_inventory_simulations(self):
        from generate_demo_industries import _seed_facilities
        from src.data.carbonmapper import CarbonMapperClient
        from src.data.infrastructure import Facility, InfrastructureDB
        from src.fusion.spatial_join import SpatialJoiner

        _, candidates = fixture_frame()
        coords = [(c.latitude, c.longitude) for c in candidates]
        plumes = CarbonMapperClient(token="").generate_synthetic_plumes(coords)
        generated = _seed_facilities([(x, y, "demo") for x, y in coords], 55,
                                     np.random.RandomState(42), ["a", "b", "c"])
        anchored = [Facility(facility_type=row.pop("type"), **row) for row in generated]
        fallback = InfrastructureDB(use_database=False).load_facilities()
        supplied = InfrastructureDB(DATA / "demo_industries.csv", False).load_facilities()
        self.assertEqual((len(supplied), len(fallback), len(anchored)), (55, 122, 55))
        for inventory, count in ((supplied, 0), (fallback, 1), (anchored, 5), ([], 0),
                                 (anchored * 10, 5), (anchored[::-1], 5)):
            joiner = SpatialJoiner(5)
            result = joiner.metrics(joiner.join(plumes, inventory))
            self.assertEqual((result["scope"], result["within_radius"]), ("simulation", count))
            self.assertEqual((result["events"], result["unmatched"], result["total_attributed"]),
                             (5, 5 - count, 0))
            self.assertFalse(any(site.lineage == "independent_fixture" for site in inventory))
