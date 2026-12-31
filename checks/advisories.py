"""Opt-in OSV lookup. Only public package coordinates are sent."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]


def packages():
    pins = (ROOT / "requirements-offline.win-amd64-py311.txt").read_text().splitlines()
    for pin in pins:
        if pin and not pin.startswith("#"):
            name, version = pin.split("==")
            yield ("PyPI", name, version.partition("+")[0])
    lock = json.loads((ROOT / "frontend/package-lock.json").read_bytes())
    for key, value in lock["packages"].items():
        if key:
            yield ("npm", value.get("name", key.rsplit("node_modules/", 1)[1]), value["version"])


def lookup(items):
    queries = []
    for ecosystem, name, version in items:
        if not re.fullmatch(r"(?:@[\w.-]+/)?[\w.-]+", name) or not re.fullmatch(r"[\w.+-]+", version):
            raise ValueError("Unexpected dependency coordinate")
        queries.append({"package": {"name": name, "ecosystem": ecosystem}, "version": version})
    request = Request("https://api.osv.dev/v1/querybatch", json.dumps({"queries": queries}).encode(),
                      headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=45) as response:
        results = json.load(response)["results"]
    if len(results) != len(items) or any(r.get("next_page_token") for r in results):
        raise RuntimeError("Incomplete advisory response")
    return results


def scan():
    items = sorted(set(packages()))
    hits = {}
    for start in range(0, len(items), 100):
        group = items[start:start + 100]
        for item, result in zip(group, lookup(group)):
            if result.get("vulns"):
                hits[" ".join(item)] = sorted(v["id"] for v in result["vulns"])
    return {"source": "https://api.osv.dev/v1/querybatch",
            "utc": datetime.now(timezone.utc).isoformat(), "coordinates": len(items),
            "input_sha256": sha256(json.dumps(items).encode()).hexdigest(), "matches": hits}


def verify_snapshot(snapshot):
    items = sorted(set(packages()))
    if (snapshot.get("source") != "https://api.osv.dev/v1/querybatch"
            or snapshot.get("coordinates") != len(items)
            or snapshot.get("input_sha256") != sha256(json.dumps(items).encode()).hexdigest()
            or not isinstance(snapshot.get("matches"), dict)
            or not snapshot.get("utc")):
        raise ValueError("Invalid or stale snapshot. Recheck the exact dependency set.")
    if snapshot["matches"]:
        raise ValueError(f"Advisory review required for {len(snapshot['matches'])} versions")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--query-public-packages", action="store_true")
    mode.add_argument("--verify-offline", type=Path)
    parser.add_argument("--save", type=Path, help="Write a new, dated advisory snapshot")
    args = parser.parse_args()
    if args.verify_offline:
        try:
            verify_snapshot(json.loads(args.verify_offline.read_bytes()))
        except ValueError as exc:
            raise SystemExit(str(exc))
        raise SystemExit(0)
    result = scan()
    if args.save:
        with args.save.open("x", encoding="utf8") as out:
            json.dump(result, out, indent=2)
            out.write("\n")
        print(result["coordinates"], "coordinates checked,", len(result["matches"]), "matched")
    else:
        print(json.dumps(result, indent=2))
    if result["matches"]:
        raise SystemExit("Advisory review required")
