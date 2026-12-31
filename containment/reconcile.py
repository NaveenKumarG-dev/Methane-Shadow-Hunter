"""Independent in-memory SQL reconciliation. Only aggregates may leave the process."""
from collections import Counter
from contextlib import closing
from hashlib import sha256
import json
import sqlite3

from snapshot import PRIVATE, ROOT
from verify_evidence import check_manifest, require


# Read the relationships independently from the legacy Django schema, without
# importing ORM models or reusing the ledger's index or traversal code.
SCHEMA = {
    "pipeline_runs": (None, {}),
    "methane_hotspots": ("system_index", {}),
    "facilities": ("facility_id", {}),
    "detected_hotspots": ("hotspot_id", {"source_hotspot_id": "methane_hotspots"}),
    "tasking_requests": ("request_id", {"hotspot_id": "detected_hotspots"}),
    "plume_observations": ("plume_id", {}),
    "attributed_emissions": (None, {"plume_id": "plume_observations", "facility_id": "facilities"}),
    "inversion_results": (None, {"attribution_id": "attributed_emissions"}),
    "audit_reports": ("report_id", {"attribution_id": "attributed_emissions", "facility_id": "facilities"}),
}
GLOBAL = {"pipeline_runs", "methane_hotspots", "facilities"}


def reconcile(db, tables, ledger):
    require(set(tables) == SCHEMA.keys(), "Unexpected table set")
    db.execute("PRAGMA temp_store = MEMORY")
    db.execute("CREATE TABLE legacy(kind TEXT, pk INTEGER, run INTEGER, business TEXT, body TEXT, "
               "PRIMARY KEY(kind,pk), UNIQUE(kind,business))")
    for table, (business, _) in SCHEMA.items():
        db.executemany("INSERT INTO legacy VALUES (?,?,?,?,?)", (
            (table, r["id"], r.get("pipeline_run_id"), r[business] if business else None,
             json.dumps(r, sort_keys=True)) for r in tables[table]))
    db.execute("CREATE TABLE mapping AS SELECT kind,pk,'ambiguous' AS status,"
               "'quarantine' AS disposition,'unverified_lineage' AS reason FROM legacy")
    db.execute("CREATE VIEW eligible AS SELECT * FROM legacy JOIN mapping USING(kind,pk) "
               "WHERE disposition='verified'")
    db.execute("PRAGMA query_only = ON")
    require(db.execute("SELECT count(*) FROM eligible").fetchone()[0] == 0, "Legacy publication")
    mapped = [
        dict(table=t, pk=i, hash=sha256(body.encode()).hexdigest(), status=s, disposition=d, reason=r)
        for t, i, body, s, d, r in db.execute(
            "SELECT kind,pk,body,status,disposition,reason FROM legacy JOIN mapping USING(kind,pk) "
            "ORDER BY kind,pk")
    ]
    recorded = {r["id"]: r for r in ledger["runs"]}
    ids = {row[0] for row in db.execute("SELECT pk FROM legacy WHERE kind='pipeline_runs'")}
    require(set(recorded) == ids and len(recorded) == len(ledger["runs"]), "Run set differs")
    differences = []
    per_table = {}
    for child in sorted(SCHEMA.keys() - GLOBAL):
        counts = dict(db.execute("SELECT run,count(*) FROM legacy WHERE kind=? GROUP BY run", (child,)))
        require(all(counts.get(pk, 0) == recorded[pk]["linked"][child] for pk in ids),
                "Membership count differs")
        relationships = dict(SCHEMA[child][1], pipeline_run_id="pipeline_runs")
        for column, parent in relationships.items():
            # The link name comes only from SCHEMA. Null keys are distinguished
            # from dangling non-null references and mismatched run parents.
            rows = db.execute("""
                SELECT c.pk, json_extract(c.body, ?), p.pk, (p.run IS NOT c.run)
                FROM legacy c LEFT JOIN legacy p ON p.kind=? AND p.pk=json_extract(c.body, ?)
                WHERE c.kind=?""", ("$." + column, parent, "$." + column, child))
            for pk, ref, target, mismatch in rows:
                if ref is None:
                    reason = "unlinked"
                elif target is None:
                    reason = "orphan"
                elif mismatch and parent not in GLOBAL:
                    reason = "foreign_run"
                else:
                    continue
                differences.append((reason, child, pk, column, ref))
        per_table[child] = dict(Counter(issue[0] for issue in differences if issue[1] == child))
    require(Counter(differences) == Counter(map(tuple, ledger["issues"])), "Parent exceptions differ")
    require(ledger["disposition"] == "quarantine", "Unexpected legacy disposition")
    return dict(rows=len(mapped), runs=len(ids), eligible=0, exceptions=per_table,
                mapping_sha256=sha256(json.dumps(mapped).encode()).hexdigest())


def check():
    manifest = check_manifest(PRIVATE / "manifest.json")
    data = (PRIVATE / "history.json").read_bytes()
    require(sha256(data).hexdigest() == manifest["database"]["sha256"], "History changed")
    ledger = json.loads((PRIVATE / "ledger.json").read_bytes())
    with closing(sqlite3.connect(":memory:")) as db:
        result = reconcile(db, json.loads(data), ledger)
    previous = json.loads((ROOT / "checks/phase3-replay-2026-12-31.json").read_bytes())["legacy"]
    require(result["mapping_sha256"] == previous["mapping_sha256"], "Disposition digest differs")
    require(result["rows"] == previous["quarantined_rows"], "Disposition count differs")
    return result


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
