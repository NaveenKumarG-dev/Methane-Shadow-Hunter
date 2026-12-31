"""Verify the offline Python closure and native data without resolving packages online."""
import json
from importlib.metadata import distribution
from pathlib import Path
import sys
from unittest import TestCase, skipUnless

from packaging.requirements import Requirement

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / "requirements-offline.win-amd64-py311.txt"


def installed():
    todo = ["django", "djangorestframework", "django-cors-headers", "django-filter",
            "numpy", "torch", "rasterio", "pyproj", "pandas", "requests", "earthengine-api",
            "twilio", "python-dotenv", "mysqlclient", "packaging"]
    seen = {}
    while todo:
        req = Requirement(todo.pop())
        if req.marker and not req.marker.evaluate():
            continue
        package = distribution(req.name)
        if not req.specifier.contains(package.version):
            raise ValueError("Unsatisfied dependency " + req.name)
        if package.name not in seen:
            seen[package.name] = package.version
            todo.extend(package.requires or [])
    return sorted(f"{name}=={version}" for name, version in seen.items())


class EnvironmentTests(TestCase):
    @skipUnless(sys.platform == "win32" and sys.version_info[:2] == (3, 11), "Windows 3.11 lock")
    def test_offline_versions_and_native_libraries(self):
        import pyproj
        import rasterio
        self.assertEqual(installed(), [line for line in LOCK.read_text().splitlines()
                                       if line and not line.startswith("#")])
        self.assertEqual((rasterio.__gdal_version__, rasterio.__proj_version__,
                          pyproj.proj_version_str), ("3.10.3", "9.6.0", "9.5.1"))

    def test_bundled_rasters(self):
        import rasterio
        data = Path(rasterio.__file__).parent / "proj_data"
        self.assertTrue((data / "proj.db").is_file())
        with rasterio.Env(PROJ_DATA=str(data), PROJ_NETWORK="OFF"):
            for name in ("India_Methane_Map.tif", "India_Methane_Hotspot_Map.tif"):
                with rasterio.open(ROOT / "models/dataset" / name) as dataset:
                    self.assertEqual(dataset.crs.to_epsg(), 4326)
                    self.assertEqual(dataset.shape, (295, 324))

    def test_frontend_lock(self):
        frontend = ROOT / "frontend"
        deps = json.loads((frontend / "package.json").read_bytes())
        entries = json.loads((frontend / "package-lock.json").read_bytes())["packages"]
        for group in ("dependencies", "devDependencies"):
            self.assertEqual(entries[""][group], deps[group])
            for name in deps[group]:
                self.assertIn("node_modules/" + name, entries)
        for key, package in entries.items():
            if package.get("inBundle"):
                parent, _, name = key.rpartition("/node_modules/")
                self.assertIn(name, entries[parent]["bundleDependencies"])
                self.assertNotIn("resolved", package)
                package = entries[parent]
            if key:
                self.assertRegex(package["integrity"], r"^sha512-[A-Za-z0-9+/]{86}==$")
