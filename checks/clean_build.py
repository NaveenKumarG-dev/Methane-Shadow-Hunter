"""Two clean builds using the same locked inputs. Never modify the active install."""
from hashlib import file_digest, sha256
import json
from pathlib import Path
import os
from shutil import copytree, copy2, which
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / "requirements-offline.win-amd64-py311.txt"


def run(args, cwd, env):
    subprocess.run(args, cwd=cwd, env=env, check=True)


def verify_wheels(wheels):
    expected = json.loads((ROOT / "checks/windows-wheel-hashes.json").read_bytes())
    actual = {}
    for wheel in wheels.glob("*.whl"):
        with wheel.open("rb") as stream:
            actual[wheel.name] = file_digest(stream, "sha256").hexdigest()
    if not actual or actual != expected:
        raise RuntimeError("Downloaded wheels do not match the reviewed artifact set")


def build(folder, target):
    env = {k: v for k, v in os.environ.items() if k.upper() in {
        "SYSTEMROOT", "WINDIR", "PATH", "TEMP", "TMP", "PATHEXT", "COMSPEC", "SYSTEMDRIVE"}}
    env.update(HOME=str(folder), USERPROFILE=str(folder), LOCALAPPDATA=str(folder),
               APPDATA=str(folder), PIP_CONFIG_FILE=os.devnull, PROJ_NETWORK="OFF",
               PIP_DISABLE_PIP_VERSION_CHECK="1")
    if target == "frontend":
        source = ROOT / "frontend"
        packages = json.loads((source / "package-lock.json").read_bytes())["packages"]
        for key, package in packages.items():
            if package.get("inBundle"):
                parent, _, name = key.rpartition("/node_modules/")
                if (not parent or name not in packages[parent].get("bundleDependencies", [])
                        or not packages[parent].get("integrity") or "resolved" in package):
                    raise RuntimeError("Unverified bundled dependency")
                continue
            if key and (urlparse(package["resolved"]).hostname != "registry.npmjs.org"
                        or not package["resolved"].startswith("https://") or not package["integrity"]):
                raise RuntimeError("Unexpected package source")
        for name in ("package-lock.json", "package.json", "index.html", "vite.config.js",
                     "tailwind.config.js", "postcss.config.js"):
            copy2(source / name, folder)
        for name in ("public", "src", "tests"):
            copytree(source / name, folder / name)
        run([which("npm.cmd"), "ci", "--ignore-scripts", "--no-audit", "--no-fund",
             "--prefer-offline", "--registry=https://registry.npmjs.org",
             "--cache", str(Path(os.environ["LOCALAPPDATA"]) / "npm-cache")], folder, env)
        run(["node", "--test", "tests/session.test.js"], folder, env)
        run(["node", "node_modules/vite/bin/vite.js", "build", "--configLoader", "runner"], folder, env)
        return {str(p.relative_to(folder)): sha256(p.read_bytes()).hexdigest()
                for p in (folder / "dist").rglob("*") if p.is_file()}

    wheels = Path(os.environ.get("METHANE_WHEELHOUSE", folder.parent / "wheels"))
    if "METHANE_WHEELHOUSE" in os.environ and not wheels.is_dir():
        raise RuntimeError("Wheel archive unavailable")
    if not wheels.exists():
        wheels.mkdir()
        pins = LOCK.read_text().splitlines()
        normal = [p for p in pins if p and not p.startswith("#")]
        pip = [sys.executable, "-m", "pip", "--isolated", "--disable-pip-version-check",
               "download", "--retries", "1", "--only-binary=:all:", "--no-deps",
               "--dest", str(wheels), "--cache-dir", str(Path(os.environ["LOCALAPPDATA"]) / "pip/cache")]
        run(pip + ["--index-url", "https://pypi.org/simple", *normal], folder, env)
    verify_wheels(wheels)
    run([sys.executable, "-m", "venv", "venv"], folder, env)
    python = folder / "venv/Scripts/python.exe"
    run([python, "-m", "pip", "install", "--no-index", "--find-links", str(wheels),
         "-r", str(LOCK)], folder, env)
    run([python, "-m", "pip", "check"], folder, env)
    run([python, "-B", "-X", "utf8", "verify.py"], ROOT, env)
    run([python, "-B", "-X", "utf8", "checks/mysql_rehearsal.py"], ROOT, env)
    return json.loads(subprocess.check_output(
        [python, "-m", "pip", "list", "--no-index", "--format=json"], env=env, cwd=folder))


if __name__ == "__main__":
    target, = sys.argv[1:]
    if target not in ("frontend", "python"):
        raise SystemExit("Choose frontend or python")
    with TemporaryDirectory(prefix="build-") as temp:
        previous = None
        for index in range(2):
            with TemporaryDirectory(dir=temp) as work:
                result = build(Path(work), target)
                if previous is not None and result != previous:
                    raise SystemExit("Builds differ")
                previous = result
        print(target, "both builds match", len(result), "entries")
