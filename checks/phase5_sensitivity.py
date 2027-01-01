"""Stress a fixed-origin linear response. Scenario spread is not a confidence interval."""
from math import cos, sin, radians

import numpy as np
import torch

from src.plume.gaussian_plume import GaussianPlumeModel


def sensitivity(values, x, y, z, *, units="kg/m3", seed=2027):
    """Prespecified perturbations for 128 fixture draws, with unsupported draws counted.

    Independent retrieval noise plus common strip offsets represent spatial dependence.
    Offset, wind, registration and dispersion scenarios are shared within a scene.
    """
    scale = {"kg/m3": 1., "ug/m3": 1e-9}[units]
    observations = np.asarray(values) * scale
    empty = dict(scope="simulation", unavailable=128, mean_kg_h=None, sd_kg_h=None, interval=None)
    if (observations.ndim != 1 or len(observations) < 4 or
            any(v.shape != observations.shape or not np.isfinite(v).all()
                for v in (observations, x, y, z)) or observations.max() <= 1e-15
            or np.ptp(observations) <= 1e-15 or np.linalg.matrix_rank(
                np.column_stack([x-x.mean(), y-y.mean()])) < 2):
        return empty
    rng = np.random.default_rng(seed)
    _, strips = np.unique(np.floor(x / 250), return_inverse=True)
    peak = observations.max()
    rates = []
    for _ in range(128):
        speed = rng.normal(3, .2)
        angle = radians(rng.normal(0, 3))
        dx, dy = rng.normal(0, 10, 2)
        rx = (x - dx)*cos(angle) + (y - dy)*sin(angle)
        ry = (y - dy)*cos(angle) - (x - dx)*sin(angle)
        stability = rng.choice(["C", "D"])
        background = rng.normal(0, .005)
        noise = rng.normal(0, .01, len(x)) + rng.normal(0, .01, strips.max()+1)[strips]
        field = observations + peak * (noise - background)
        if speed < .5:
            continue
        with torch.no_grad():
            h = GaussianPlumeModel(1/3600, stability_class=stability)(
                *map(torch.as_tensor, (rx, ry, z)), speed).numpy()
        if np.count_nonzero(h > 1e-15) < 4:
            continue
        rate = float((h @ field) / (h @ h))
        if np.isfinite(rate) and rate >= 0:
            rates.append(rate)
    if len(rates) < 2:
        return empty
    return dict(empty, unavailable=128-len(rates), mean_kg_h=float(np.mean(rates)),
                sd_kg_h=float(np.std(rates, ddof=1)))
