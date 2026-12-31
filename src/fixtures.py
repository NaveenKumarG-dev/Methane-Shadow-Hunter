"""One fixture reader for the disconnected CLI, preview and replay importer."""
from hashlib import sha256
import json
from pathlib import Path

from src.validation import point

DATA = Path(__file__).resolve().parents[1] / "models" / "dataset"
DEMO_FILES = {
    "India_Methane_Hotspots.csv": "2bfb82bbbc1b5d0a494254357ef461977c703af18fc5acfa90b1d296acc9443a",
    "India_Methane_Map.tif": "54d9290b781be16e7049afe9b3df990459e27e885efa4011f0c28e860690ad1d",
    "India_Methane_Hotspot_Map.tif": "c658d493c575e044f66caea52fe6a3a9140759ad64351bbf67995ee227af9a5d",
}


def verify_bundle(directory=DATA, *, purpose="simulation"):
    """The export recipe, QA policy, units and observation times are unavailable."""
    if purpose != "simulation":
        raise ValueError("unqualified_export")
    for name, expected in DEMO_FILES.items():
        raw = (directory / name).read_bytes()
        if name.endswith(".csv"):
            raw = raw.replace(b"\r\n", b"\n")
        if sha256(raw).hexdigest() != expected:
            raise ValueError("fixture_digest_mismatch")


def canonical(value):
    return json.dumps(value, allow_nan=False, sort_keys=True, separators=(",", ":"))


def digest(value):
    return sha256(canonical(value).encode()).hexdigest()


def fixture_frame(directory=DATA):
    from src.data.sentinel5p import Sentinel5PClient
    from src.fusion.hotspot_detector import HotspotDetector

    if Path(directory).resolve() == DATA:
        verify_bundle()
    frame = Sentinel5PClient(directory).load_hotspots_csv()
    if frame.empty or frame["system:index"].isna().any() or not frame["system:index"].is_unique:
        raise ValueError("invalid_fixture_identity")
    frame = frame.sort_values("system:index").reset_index(drop=True)
    detector = HotspotDetector(threshold_sigma=2.0)
    candidates = detector.get_tasking_candidates(detector.detect(frame))
    return frame, candidates


def fixture_rows(directory=DATA):
    frame, candidates = fixture_frame(directory)
    flagged = {item.hotspot_id for item in candidates}
    for i, row in frame.iterrows():
        lat, lon = point(row["latitude"], row["longitude"])
        yield {
            "source": "bundled_csv", "granule": "India_Methane_Hotspots.csv",
            "provider_id": str(row["system:index"]), "latitude": lat, "longitude": lon,
            "count": int(row["count"]), "label": int(row["label"]),
            "severity": row["severity"], "requires_task": f"HS-{i:04d}" in flagged,
            "origin": "simulation", "quality": "unverified", "observed_at": None,
            "transformations": ["point_geometry", "count_quantiles", "sigma_2"],
        }
