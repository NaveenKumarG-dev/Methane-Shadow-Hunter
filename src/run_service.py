"""Deterministic offline stage contract. No Django or shared storage imports."""
from pathlib import Path

from src.containment import unavailable


def simulate(seed=42):
    # No application settings, real inventory, reporting agent or provider client.
    from src.data.sentinel5p import Sentinel5PClient
    from src.fusion.hotspot_detector import HotspotDetector
    from src.plume.inversion import PlumeInverter

    directory = Path(__file__).resolve().parent.parent / "models" / "dataset"
    frame = Sentinel5PClient(directory).load_hotspots_csv()
    detector = HotspotDetector(threshold_sigma=2.0)
    candidates = detector.get_tasking_candidates(detector.detect(frame))

    # A separate, location-free numerical exercise. Never seed it with a provider
    # estimate or associate a fitted value with a point in the fixture.
    solver = PlumeInverter()
    observation = solver.create_synthetic_observation(
        true_Q_kg_s=100 / 3600, wind_speed=3.0, stability_class="D", seed=seed
    )
    result = solver.invert(
        observed_concentrations=observation["observed_concentrations"],
        receptor_x=observation["receptor_x"],
        receptor_y=observation["receptor_y"],
        receptor_z=observation["receptor_z"],
        wind_speed=3.0,
    )
    return {
        "source": "simulation_only",
        "fixture_rows": len(frame),
        "fixture_flags": len(candidates),
        "solver": "unpublished" if result.converged else "unavailable",
    }


def execute(policy, *, simulation=simulate, queued=False):
    if queued:
        return unavailable(policy, "shared_history_paused")
    if policy.mode != "demo":
        return unavailable(policy)
    try:
        diagnostic = simulation()
        if diagnostic["source"] != "simulation_only":
            raise ValueError("unsupported_product")
        result = unavailable(policy, "simulation_only")
        result["simulation"] = {name: diagnostic[name] for name in (
            "source", "fixture_rows", "fixture_flags", "solver"
        ) if name in diagnostic}
        return result
    except Exception:
        return unavailable(policy, "simulation_failed")
