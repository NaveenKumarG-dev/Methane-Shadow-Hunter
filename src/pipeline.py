"""Disconnected research demonstration during the Phase 1 evidence hold."""

import argparse
import json
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.containment import resolve_policy
from src.run_service import execute, simulate as _simulation


class MethaneHunterPipeline:
    """Keep the CLI callable while suspending operational outputs and effects."""

    def __init__(self, use_demo=True, use_llm=False):
        self.policy = resolve_policy("demo" if use_demo is True else "live", use_llm)
        self.results = {}

    def run(self):
        self.results = execute(self.policy, simulation=_simulation)
        return self.results


def render_evaluation(outcome, estimate, truth):
    """Private simulation comparison for disconnected CLI tests. Never called by live mode."""
    from src.plume.comparison import comparison
    return comparison(outcome, estimate, truth)["display"]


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
