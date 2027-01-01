"""Reproduce 170 numerical controls without executing the historical audit writers.

Run with python -B -m checks.phase5_replay OUTPUT.csv. Refuses overwrites.
"""
import csv
from pathlib import Path
import sys

import numpy as np
import torch

from src.plume.gaussian_plume import GaussianPlumeModel
from src.plume.inversion import PlumeInverter
from src.plume.simulation import Simulation

AUDIT = Path(__file__).resolve().parents[1] / "audit"
BUDGET = dict(max_iterations=170, adam_limit=150, min_iterations=150, convergence_tol=1e-6)


def cases():
    with (AUDIT / "fits.csv").open() as f:
        for row in csv.DictReader(f):
            yield (row["design"], float(row["truth_kg_h"]), row["generate_class"],
                   row["fit_class"], float(row["noise"]), float(row["wind_fit"]), None,
                   float(row["oracle_fixed_origin_LS"]))
    with (AUDIT / "replicates.csv").open() as f:
        for row in csv.DictReader(f):
            yield ("paired", 100., row["generate"], row["fit"], .02, 3., int(row["seed"]),
                   float(row["ls_ape"]))


def evaluate(design, truth, generated, fit, noise, wind, seed, oracle):
    data = Simulation.create_synthetic_observation(
        truth / 3600, 3., stability_class=generated, noise_level=noise,
        n_receptors=200 if design == "cli" else 500, seed=seed)
    coords = [data["receptor_" + k] for k in "xyz"]
    field = data["observed_concentrations"]
    with torch.no_grad():
        h = GaussianPlumeModel(1 / 3600, stability_class=fit)(*map(torch.as_tensor, coords), wind).numpy()
    ls = max(0., h @ field / (h @ h))
    # Independent check against the historical fixed-origin comparator at its saved precision.
    if abs((abs(ls - 100) if seed is not None else ls) - oracle) > (.000501 if seed else .0000051):
        raise ValueError("input or fixed-origin comparator drift")
    result = PlumeInverter(stability_class=fit, **BUDGET).invert(field, *coords, wind_speed=wind)
    q = result.estimated_Q_kg_hr
    if result.confidence_interval is not None or result.independent_rate is not None:
        raise ValueError("unvalidated claim")
    if q is not None:
        with torch.no_grad():
            model = GaussianPlumeModel(q / 3600, result.estimated_source_x, result.estimated_source_y,
                                       stability_class=fit)
            prediction = model(*map(torch.as_tensor, coords), wind).numpy()
        if abs(np.mean(((prediction - field) / field.max())**2) - result.final_loss) > 1e-12:
            raise ValueError("returned objective drift")
    return dict(scenario=design, truth_kg_h=truth, seed=seed, generated=generated, fit=fit,
                noise=noise, wind_ms=wind, status=result.status, adam=result.adam_steps,
                refinement=result.refinement_steps, evaluations=result.evaluations,
                loss=result.final_loss, simulation_kg_h=q, fixed_origin_kg_h=ls,
                ape=None if q is None else abs(q / truth - 1) * 100, interval="unavailable")


if __name__ == "__main__":
    torch.set_num_threads(1)
    rows = [evaluate(*case) for case in cases()]
    if len(rows) != 170 or sum(r["scenario"] == "paired" for r in rows) != 90:
        raise ValueError("incomplete replay")
    with Path(sys.argv[1]).open("x", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows), "cases,", sum(r["ape"] is not None for r in rows), "stationary simulation fits")
