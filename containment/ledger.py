"""Reconstruct relationships on a disposable in-memory copy. No database writes."""
import json
from collections import Counter
from snapshot import PRIVATE, digest

PARENTS = {
    "detected_hotspots": {"source_hotspot_id": "methane_hotspots"},
    "tasking_requests": {"hotspot_id": "detected_hotspots"},
    "plume_observations": {},
    "attributed_emissions": {"plume_id": "plume_observations", "facility_id": "facilities"},
    "inversion_results": {"attribution_id": "attributed_emissions"},
    "audit_reports": {"facility_id": "facilities", "attribution_id": "attributed_emissions"},
}
KEYS = {"facilities":"facility_id", "methane_hotspots":"system_index", "detected_hotspots":"hotspot_id",
        "tasking_requests":"request_id", "plume_observations":"plume_id", "audit_reports":"report_id"}


def reconstruct(tables):
    index = {name: {row["id"]: row for row in rows} for name, rows in tables.items()}
    counts = {}
    issues = []
    for table, rows in tables.items():
        for key in (["id", KEYS[table]] if table in KEYS else ["id"]):
            duplicates = Counter(r[key] for r in rows)
            for value, n in duplicates.items():
                if n > 1:
                    issues.append(["duplicate", table, key, value, n])
    for name, links in PARENTS.items():
        counts[name] = Counter(row["pipeline_run_id"] for row in tables[name])
        for row in tables[name]:
            run = row["pipeline_run_id"]
            for key, target in dict(links, pipeline_run_id="pipeline_runs").items():
                parent = index[target].get(row[key])
                if parent is None:
                    reason = "unlinked" if row[key] is None else "orphan"
                elif parent.get("pipeline_run_id", run) != run:
                    reason = "foreign_run"
                else:
                    continue
                issues.append([reason, name, row["id"], key, row[key]])
    runs = [{"id": r["id"], "status": r["status"],
             "announced": {k:v for k,v in r.items() if k.endswith("_count") or k=="total_hotspots"},
             "linked": {k:v[r["id"]] for k,v in counts.items()}} for r in tables["pipeline_runs"]]
    return {"runs":runs, "issues":issues, "disposition":"quarantine",
            "running_at_snapshot":sum(r["status"]=="running" for r in runs)}


if __name__ == "__main__":
    manifest = json.loads((PRIVATE / "manifest.json").read_bytes())
    for name, sha in manifest["files"].items():
        assert digest((PRIVATE / "original" / name).read_bytes()) == sha
    data = (PRIVATE / "history.json").read_bytes()
    assert digest(data) == manifest["database"]["sha256"]
    tables = json.loads(data)
    assert {name:len(rows) for name,rows in tables.items()} == manifest["database"]["counts"]
    ledger = reconstruct(tables)
    assert data == (PRIVATE / "history.json").read_bytes()
    output = PRIVATE / "ledger.json"
    if output.exists():
        assert ledger == json.loads(output.read_bytes())
    else:
        with output.open("x", encoding="utf8") as stream:
            json.dump(ledger, stream, indent=2)
    print("Running at snapshot:",ledger["running_at_snapshot"])
    print("Ledger issues:",Counter(issue[0] for issue in ledger["issues"]))
    print("Verified files:",len(manifest["files"]), "drafts:",len(manifest["drafts"]))
