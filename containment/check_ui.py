"""Render the built hold page without a server, live provider or existing profile."""
import argparse
import csv
import json
import re
from itertools import product
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "frontend/dist"
STATES = ("missing", "expired", "outside-scope")
PATHS = ("/", "/login", "/signup", "/dashboard", "/dashboard/map",
         "/dashboard/super-emitters", "/dashboard/reports", "/dashboard/alerts",
         "/reports/example.md", "/dashboard/reports/1", "/unknown")
FORBIDDEN = re.compile(r"94\s*%|312\+|4\.2M|24/7|64\.63|~40%|~850\s*m|mockHeatmapPoints", re.I)
EXPECTED = """Methane Shadow Hunter Offline Monitoring paused We’re reviewing the data behind earlier
results. Please set aside any previous reports or alerts until the review is complete.
Methane concentration Unavailable Observation source Unavailable Observation time Unavailable
Source attribution Unknown Reports and alerts Suspended Sign-in, data collection and downloads
are disabled during the review."""


def check_files():
    with (ROOT / "containment/claims.csv").open(encoding="utf8") as stream:
        claims = list(csv.DictReader(stream))
    assert len(claims) >= 9 and all(row["status"] == "withdrawn" and row["allowed_scope"] == "none"
                                   and all(row.values()) for row in claims)
    files = [file for file in DIST.rglob("*") if file.is_file()]
    assert len(files) == 4 and {f.suffix for f in files} == {".html", ".css", ".js", ".svg"}
    files += list((ROOT / "frontend/src").rglob("*.jsx")) + list((ROOT / "frontend/src").rglob("*.js"))
    files += [ROOT / path for path in ("frontend/index.html", "README.md", "frontend/README.md",
                                       "server/README.md", "demo_pipeline.ipynb")]
    for path in files:
        assert not FORBIDDEN.search(path.read_text(encoding="utf8")), path


def check_browser(output):
    origin = "http://127.0.0.1:4173"
    assets = {"/" + f.relative_to(DIST).as_posix(): f for f in DIST.rglob("*") if f.is_file()}
    unexpected = []

    def intercept(route):
        request = route.request
        path = urlsplit(request.url).path
        if request.url.startswith(origin + "/") and request.method == "GET":
            if request.resource_type == "document" and path in PATHS:
                return route.fulfill(path=assets["/index.html"])
            if path in assets:
                return route.fulfill(path=assets[path])
        unexpected.append(request.resource_type)
        route.abort()

    with sync_playwright() as engine:
        browser = engine.chromium.launch(args=["--disable-background-networking"])
        context = browser.new_context(service_workers="block")
        context.route("**/*", intercept)
        page = context.new_page()
        page.on("download", lambda _: unexpected.append("download"))
        page.on("pageerror", lambda _: unexpected.append("pageerror"))
        page.on("console", lambda msg: unexpected.append("console error") if msg.type == "error" else None)
        stale = {"claim": "94%", "rate": 228.0794, "status": "completed", "source": "Fixture",
                 "ppb": 1847, "approved": True, "history": [100, 100, 100]}
        page.add_init_script("const stale = " + json.dumps(stale) + """
            stale.evidence = new URLSearchParams(location.search).get('evidence')
            localStorage.setItem('cachedResults', JSON.stringify(stale))
        """)
        for width, height in ((1280, 900), (360, 800)):
            page.set_viewport_size({"width": width, "height": height})
            for path, state in product(PATHS, STATES):
                page.goto(origin + path + "?claim=94%25&evidence=" + state)
                assert json.loads(page.evaluate("localStorage.cachedResults")) == dict(stale, evidence=state)
                page.locator("main h1").wait_for(timeout=4000)
                assert page.inner_text("body").split() == EXPECTED.split(), path
                assert not page.locator("a,button,form,iframe,table,canvas,[download]").count()
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                if output and state == "missing" and path in ("/", "/dashboard/reports", "/dashboard/map"):
                    name = path.split("/")[-1] or "landing"
                    page.screenshot(path=output / f"{name}-{width}.png", full_page=True)
        browser.close()
    assert not unexpected, unexpected
    print(f"Passed {2 * len(PATHS) * len(STATES)} renders. Zero unexpected requests, downloads or browser errors.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions must be enabled for the UI checks.")
    parser = argparse.ArgumentParser()
    parser.add_argument("--snapshots", type=Path)
    args = parser.parse_args()
    if args.snapshots:
        args.snapshots.mkdir(exist_ok=True, parents=True)
    check_files()
    check_browser(args.snapshots)
