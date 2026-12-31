"""Read-only verification for the custodian. Prints counts, never row contents."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path

from ledger import reconstruct
from snapshot import PRIVATE, ROOT, TABLES, database_copy, digest

PIN = "203d57c3b2c3d2a28eacea7f93b123f92bdc62d8c10d022cf7d478036a9efdb5"
MANIFEST_BYTES = 20384


def require(condition, description):
    if not condition:
        raise RuntimeError(description)


def check_reconstruction():
    # Small synthetic copy exercises anomalies absent from the original snapshot.
    fixture = {name: [] for name in TABLES}
    fixture["pipeline_runs"] = [{"id": i, "status": "running"} for i in (1, 2)]
    fixture["facilities"] = [{"id": 1, "facility_id": "duplicate"}] * 2
    fixture["detected_hotspots"] = [{"id": 1, "hotspot_id": "fixture",
                                     "pipeline_run_id": 1, "source_hotspot_id": None}]
    fixture["tasking_requests"] = [{"id": 1, "request_id": "fixture",
                                     "pipeline_run_id": 2, "hotspot_id": 1}]
    fixture["inversion_results"] = [{"id": 1, "pipeline_run_id": 2, "attribution_id": 999}]
    issues = Counter(row[0] for row in reconstruct(fixture)["issues"])
    require(issues == {"duplicate": 2, "unlinked": 1, "foreign_run": 1, "orphan": 1},
            "Ledger classification failed")
    print("Synthetic ledger passed duplicate, null, cross-run and orphan checks.")


def check_manifest(path):
    with path.open("rb") as stream:
        raw = stream.read(MANIFEST_BYTES + 1)
    require(len(raw) == MANIFEST_BYTES, "Manifest byte count mismatch")
    require(digest(raw) == PIN, "Manifest digest mismatch")
    return json.loads(raw)


def check_readback(path):
    # Only local files. Never send a request to an archive or follow a URL.
    require(not str(path).startswith(("//", "\\\\")), "Use a local export")
    original = PRIVATE / "manifest.json"
    require(path.is_file(), "Readback is not a file")
    if original.exists():
        require(not path.samefile(original), "Readback must be a separate export")
    check_manifest(path)
    print("Readback bytes match the pinned manifest. Retention policy and origin require owner review.")


def work_counts(tables):
    # Whitelist status labels to prevent arbitrary private values entering logs.
    for table, labels in (
        ("pipeline_runs", {"pending", "running", "completed", "failed"}),
        ("tasking_requests", {"pending", "submitted", "acquired", "failed"}),
    ):
        counts = Counter(row["status"] for row in tables[table])
        require(set(counts) <= labels, "Unrecognized work status, review privately")
        print(table, {label: counts[label] for label in sorted(labels)})


def dispositions(tables):
    """Never infer provenance from an old run mode or a missing synthetic flag."""
    for table in sorted(tables):
        for row in tables[table]:
            yield {"table": table, "pk": row["id"], "hash": digest(json.dumps(row, sort_keys=True).encode()),
                   "status": "ambiguous", "disposition": "quarantine", "reason": "unverified_lineage"}


def verify(compare_local):
    manifest = check_manifest(PRIVATE / "manifest.json")
    original = PRIVATE / "original"
    files = manifest["files"]
    require(len(files) == 146, "File count mismatch")
    for name, sha in files.items():
        require(digest((original / name).read_bytes()) == sha, "Archived bytes changed")
        if name.startswith(("audit/", "reports/", "documentations/", "models/dataset/")):
            require(digest((ROOT / name).read_bytes()) == sha, "Original evidence changed")
    with (original / "audit/inventory.csv").open(encoding="utf8") as stream:
        inventory = list(csv.DictReader(stream))
    require(len(inventory) == 116 and all(files[row["path"]] == row["sha256"] for row in inventory),
            "Original inventory mismatch")
    history = (PRIVATE / "history.json").read_bytes()
    require(digest(history) == manifest["database"]["sha256"], "Snapshot digest mismatch")
    tables = json.loads(history)
    require(set(tables) == set(TABLES), "Table set mismatch")
    require({name: len(rows) for name, rows in tables.items()} == manifest["database"]["counts"],
            "Database count mismatch")
    ledger = reconstruct(tables)
    require(ledger == json.loads((PRIVATE / "ledger.json").read_bytes()), "Ledger differs")
    drafts = {path.relative_to(ROOT).as_posix(): digest(path.read_bytes())
              for path in (ROOT / "reports").glob("*.md")}
    require(len(drafts) == 14, "File draft count changed")
    for row in tables["audit_reports"]:
        drafts[f"audit_reports/{row['id']}"] = digest(row["report_markdown"].encode())
    require(len(drafts) == len(manifest["drafts"]) == 25, "Draft count mismatch")
    require(all(row["disposition"] == "quarantine" for row in manifest["drafts"])
            and {r["source"]: r["sha256"] for r in manifest["drafts"]} == drafts,
            "Missing draft, digest or quarantine disposition")
    print("Snapshot UTC", manifest["utc"])
    print("Verified archived files", len(files), "inventory", len(inventory), "drafts", len(drafts))
    print("Rows", manifest["database"]["counts"])
    mapping = list(dispositions(tables))
    require(len({(r["table"], r["pk"]) for r in mapping}) == sum(manifest["database"]["counts"].values()),
            "Incomplete quarantine ledger")
    print("Quarantined records", len(mapping), "mapping SHA256", digest(json.dumps(mapping).encode()))
    work_counts(tables)
    print("Running at capture", ledger["running_at_snapshot"])
    print("Link exceptions", dict(Counter(row[0] for row in ledger["issues"])))
    if compare_local:
        current = json.dumps(database_copy(), default=str, sort_keys=True).encode()
        require(current == history, "Local database differs from snapshot")
        print("All nine current table exports match the pre-change capture byte for byte.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--compare-local", action="store_true", help="Read local InnoDB tables again")
    modes.add_argument("--fixtures-only", action="store_true", help="No private data needed")
    modes.add_argument("--readback", type=Path, help="Check an exported local manifest against the Git pin")
    args = parser.parse_args()
    if args.readback:
        check_readback(args.readback)
    else:
        check_reconstruction()
        if not args.fixtures_only:
            verify(args.compare_local)
