"""Run the required offline groups with python -B verify.py [group ...]."""
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
GROUPS = {
    "unit": ("unittest", "checks.test_runner", "checks.test_validation",
             "checks.test_advisories", "test_custody"),
    "science": ("unittest", "checks.test_science", "checks.test_phase5", "checks.test_phase5_holdout",
                "checks.test_observations", "checks.test_environment"),
    "contract": ("django", "api.tests", "api.test_diagnostics"),
    "integration": ("sqlite", "checks.test_integration", "checks.test_sessions", "checks.test_access",
                    "checks.test_replay"),
}


def run_group(group):
    # Install before discovery, even when a dependency catches connection errors.
    blocked = []

    def offline(event, args):
        if event in {"socket.connect", "socket.getaddrinfo", "socket.sendto"}:
            blocked.append(event)
            raise PermissionError("External access denied in offline tests")

    sys.addaudithook(offline)
    sys.path[:0] = [str(ROOT / "server"), str(ROOT / "containment")]
    kind, *labels = GROUPS[group]
    if kind == "unittest":
        import unittest
        loader = unittest.TestLoader()
        suites = [loader.loadTestsFromName(label) for label in labels]
        if any(not suite.countTestCases() for suite in suites):
            raise RuntimeError("Empty required test group")
        result = unittest.TextTestRunner().run(unittest.TestSuite(suites))
        failed = not result.wasSuccessful() or result.testsRun == len(result.skipped)
    else:
        os.environ["DJANGO_SETTINGS_MODULE"] = (
            "server.test_settings" if kind == "sqlite" else "server.settings"
        )
        import django
        django.setup()
        from server.runner import RequiredRunner
        failed = RequiredRunner(interactive=False).run_tests(labels)
    if blocked:
        print(f"Offline boundary blocked {len(blocked)} network attempts", file=sys.stderr)
    return int(bool(blocked or failed))


def main(groups):
    if not set(groups) <= GROUPS.keys():
        raise SystemExit("Choose from " + ", ".join(GROUPS))
    keep = {"PATH", "SYSTEMROOT", "WINDIR", "TEMP", "TMP", "USERPROFILE", "HOME",
            "LOCALAPPDATA", "APPDATA", "SYSTEMDRIVE", "COMSPEC", "PATHEXT"}
    env = {key: value for key, value in os.environ.items() if key.upper() in keep}
    env.update(PYTHON_DOTENV_DISABLED="1", DJANGO_SECRET_KEY="offline-synthetic-test-key",
               PROJ_NETWORK="OFF", OMP_NUM_THREADS="1")
    status = 0
    for group in groups or GROUPS:
        print(f"Running {group}", flush=True)
        result = subprocess.run([sys.executable, "-B", "-X", "utf8", __file__, "--child", group],
                                env=env, cwd=ROOT)
        status |= int(result.returncode != 0)
    return status


if __name__ == "__main__":
    if sys.argv[1:2] == ["--child"]:
        raise SystemExit(run_group(sys.argv[2]))
    raise SystemExit(main(sys.argv[1:]))
