"""Retrieve remediation metadata by public package/version, without project details."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
from urllib.request import Request, urlopen

from advisories import packages


def review(entry):
    label, identifiers = entry
    ecosystem, name, version = label.split()
    payload = {"package": {"name": name, "ecosystem": ecosystem}, "version": version}
    request = Request("https://api.osv.dev/v1/query", json.dumps(payload).encode(),
                      headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=45) as response:
        result = json.load(response)
    records = result.get("vulns", [])
    if result.get("next_page_token") or {v["id"] for v in records} != set(identifiers):
        raise RuntimeError(f"Refresh scan for {label}")
    grouped = {}
    for record in records:
        ids = set(record.get("aliases", [])) | {record["id"]}
        key = min((i for i in ids if i.startswith("CVE-")), default=min(ids))
        issue = grouped.setdefault(key, {"severity": set(), "fixed": set()})
        severity = record.get("database_specific", {}).get("severity")
        if severity:
            issue["severity"].add(severity)
        for package in record.get("affected", []):
            if package["package"]["name"].lower() != name.lower():
                continue
            for interval in package.get("ranges", []):
                for event in interval.get("events", []):
                    if "fixed" in event:
                        issue["fixed"].add(event["fixed"])
    return label, {key: {k: sorted(v) for k, v in data.items()} for key, data in sorted(grouped.items())}


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--public-snapshot", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    snapshot = json.loads(args.public_snapshot.read_bytes())
    if not set(snapshot["matches"]) <= {" ".join(item) for item in packages()}:
        raise SystemExit("Snapshot does not match current dependencies")
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = dict(pool.map(review, snapshot["matches"].items()))
    with args.output.open("x", encoding="utf8") as out:
        json.dump(results, out, indent=2)
        out.write("\n")
    print("Reviewed", len(results), "package versions")
