"""One-time evidence capture for the original checkout. Never import auth tables."""
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT / ".phase1-private"
TABLES = ("pipeline_runs", "facilities", "methane_hotspots", "detected_hotspots",
          "plume_observations", "tasking_requests", "attributed_emissions",
          "inversion_results", "audit_reports")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def database_copy():
    import MySQLdb.cursors
    from dotenv import dotenv_values

    config = dotenv_values(ROOT / "server/.env", interpolate=False)
    if config.get("DB_HOST", "localhost") not in {"localhost", "127.0.0.1"}:
        raise RuntimeError("Only an IPv4 loopback database is eligible")
    try:
        connection = MySQLdb.connect(
            host="127.0.0.1", port=int(config.get("DB_PORT", 3306)),
            db=config["DB_NAME"], user=config["DB_USER"], passwd=config["DB_PASSWORD"],
            charset="utf8mb4", connect_timeout=5,
        )
        try:
            cursor = connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
            cursor.execute("START TRANSACTION WITH CONSISTENT SNAPSHOT, READ ONLY")
            rows = {}
            for name in TABLES:
                cursor.execute("SELECT ENGINE FROM information_schema.tables "
                               "WHERE table_schema=DATABASE() AND table_name=%s", (name,))
                if cursor.fetchone()["ENGINE"] != "InnoDB":
                    raise RuntimeError("Snapshot requires transactional tables")
                cursor.execute(f"SELECT * FROM {name} ORDER BY id")
                rows[name] = cursor.fetchall()
            return rows
        finally:
            connection.rollback()
            connection.close()
    except MySQLdb.Error as error:
        raise RuntimeError(f"Snapshot failed (database code {error.args[0]})") from None


def capture():
    if not PRIVATE.is_dir() or any(p.is_file() for p in PRIVATE.rglob("*")):
        raise RuntimeError("Prepare an empty, access-restricted evidence folder first")
    manifest = {"utc": datetime.now(timezone.utc).isoformat(), "files": {}, "drafts": []}
    with (ROOT / "audit/inventory.csv").open(encoding="utf8") as stream:
        originals = {r["path"]: r["sha256"] for r in csv.DictReader(stream)}
    for pattern in ("frontend/dist/**/*", "reports/*.md", "audit/*"):
        for item in ROOT.glob(pattern):
            if item.is_file():
                originals.setdefault(item.relative_to(ROOT).as_posix(), None)
    for name, expected in originals.items():
        source = (ROOT / name).resolve()
        if not source.is_relative_to(ROOT) or source.name == ".env":
            raise RuntimeError("Unexpected evidence path")
        data = source.read_bytes()
        if name == ".gitignore" and digest(data) != expected:
            # The evidence location had to be excluded before capture.
            data = data.replace(b"/.phase1-private/\r\n", b"").rstrip(b"\r\n")
        actual = digest(data)
        if expected and actual != expected:
            raise RuntimeError(f"Original changed: {name}")
        dest = PRIVATE / "original" / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("xb") as stream:
            stream.write(data)
        manifest["files"][name] = actual
        if name.startswith("reports/"):
            manifest["drafts"].append(dict(source=name, sha256=actual, disposition="quarantine"))
    tables = database_copy()
    for row in tables["audit_reports"]:
        manifest["drafts"].append(dict(source=f"audit_reports/{row['id']}",
                                      sha256=digest(row["report_markdown"].encode()),
                                      disposition="quarantine"))
    payload = json.dumps(tables, default=str, sort_keys=True).encode()
    manifest["database"] = dict(sha256=digest(payload), counts={k: len(v) for k, v in tables.items()})
    with (PRIVATE / "history.json").open("xb") as stream:
        stream.write(payload)
    with (PRIVATE / "manifest.json").open("x", encoding="utf8") as stream:
        json.dump(manifest, stream, indent=2)
    print("Manifest SHA256", digest((PRIVATE / "manifest.json").read_bytes()))
    print("Quarantined drafts", len(manifest["drafts"]), "counts", manifest["database"]["counts"])


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--capture-local-baseline", action="store_true", required=True)
    parser.parse_args()
    capture()
