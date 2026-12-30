"""Disconnected research demonstration during the Phase 1 evidence hold."""

import argparse
import json
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.containment import resolve_policy, unavailable


def _simulation():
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
        true_Q_kg_s=100 / 3600, wind_speed=3.0, stability_class="D"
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


class MethaneHunterPipeline:
    """Keep the CLI callable while suspending operational outputs and effects."""

    def __init__(self, use_demo=True, use_llm=False):
        self.policy = resolve_policy("demo" if use_demo is True else "live", use_llm)
        self.results = {}

    def run(self):
        if self.policy.mode != "demo":
            self.results = unavailable(self.policy)
            return self.results
        self.results = unavailable(self.policy, "simulation_only")
        try:
            self.results["simulation"] = _simulation()
        except Exception:
            # A failed fixture must never leave a previous output or an apparent
            # successful stage in the result. Never expose raw provider errors.
            self.results = unavailable(self.policy, "simulation_failed")
        return self.results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--live", action="store_true", help="Unavailable during containment")
    mode.add_argument("--demo", action="store_true", help="Run a disconnected simulation (default)")
    parser.add_argument("--no-llm", action="store_true", help="Compatibility flag. Enrichment is disabled.")
    args = parser.parse_args()
    result = MethaneHunterPipeline(use_demo=not args.live, use_llm=False).run()
    print(json.dumps(result, indent=2))
    return 0 if "simulation" in result else 1


if __name__ == "__main__":
    raise SystemExit(main())
