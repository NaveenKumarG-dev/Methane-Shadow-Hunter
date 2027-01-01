"""Wind-aligned Gaussian simulation diagnostics. No field estimate or interval."""
from dataclasses import dataclass
from math import isfinite

import numpy as np
import torch

from .gaussian_plume import GaussianPlumeModel, PG_COEFFICIENTS
from .simulation import Simulation


@dataclass(frozen=True)
class InversionResult:
    status: str
    reason: str
    adam_steps: int = 0
    refinement_steps: int = 0
    evaluations: int = 0
    final_loss: float | None = None
    estimated_Q_kg_s: float | None = None
    estimated_source_x: float | None = None
    estimated_source_y: float | None = None

    @property
    def n_iterations(self):
        return self.adam_steps + self.refinement_steps

    @property
    def converged(self):
        return self.status == "simulation_fit"

    @property
    def estimated_Q_kg_hr(self):
        return self.estimated_Q_kg_s * 3600 if self.converged else None

    # No validated observation operator or calibration study.
    confidence_interval = None
    independent_rate = None


class PlumeInverter:
    """Numerical control on synthetic enhancements in kg/m³ or µg/m³.

    Coordinates are in metres relative to the nominal source in the flow frame.
    Neither provider rates nor evaluation references are solver arguments.
    """
    create_synthetic_observation = staticmethod(Simulation.create_synthetic_observation)

    def __init__(self, learning_rate=.05, max_iterations=5000, convergence_tol=1e-8,
                 min_iterations=500, stability_class="D", *, adam_limit=3000):
        self.lr = learning_rate
        self.max_iter = max_iterations
        self.tol = convergence_tol
        self.min_iter = min_iterations
        self.stability_class = stability_class
        self.adam_limit = adam_limit

    def invert(self, observed_concentrations, receptor_x, receptor_y, receptor_z,
               wind_speed=3., initial_Q=.01, source_height=5., *, units="kg/m3"):
        if (any(type(n) is not int or n < 0 for n in
                (self.max_iter, self.min_iter, self.adam_limit)) or not 1 <= self.max_iter <= 10000):
            return InversionResult("invalid", "invalid_budget")
        if observed_concentrations is None:
            return InversionResult("unavailable", "missing_field")
        try:
            params = (wind_speed, initial_Q, source_height, self.lr, self.tol)
            if (not all(type(x) in (int, float) and isfinite(x) for x in params)
                    or not .5 <= wind_speed <= 100 or not 0 <= source_height <= 1000
                    or not 0 < initial_Q <= 100 or not 0 < self.lr <= 1
                    or not 0 < self.tol <= .001 or self.stability_class not in PG_COEFFICIENTS):
                return InversionResult("invalid", "unsupported_parameters")
            arrays = [np.asarray(v) for v in (observed_concentrations, receptor_x, receptor_y, receptor_z)]
            if any(a.ndim != 1 or a.shape != arrays[0].shape or a.dtype.kind not in "iuf"
                   or a.size > 100000 or not np.isfinite(a).all() for a in arrays):
                return InversionResult("invalid", "invalid_arrays")
            field, x, y, z = (a.astype(np.float64) for a in arrays)
            field *= {"kg/m3": 1., "ug/m3": 1e-9}[units]
        except (KeyError, TypeError, ValueError, OverflowError):
            return InversionResult("invalid", "invalid_input")
        if np.any(z < 0) or any(np.any(abs(v) > 1e6) for v in (x, y, z, field)):
            return InversionResult("invalid", "out_of_domain")
        if len(field) < 4:
            return InversionResult("insufficient_support", "too_few_receptors")
        scale = field.max()
        if scale <= 1e-15:
            return InversionResult("no_detection", "below_numerical_floor")
        if np.ptp(field) <= 1e-15:
            return InversionResult("insufficient_support", "flat_field")

        # Require independent downwind geometries with non-negligible model response.
        coords = tuple(map(torch.from_numpy, (x, y, z)))
        model = GaussianPlumeModel(initial_Q, source_height=source_height,
                                   stability_class=self.stability_class)
        with torch.no_grad():
            response = model(*coords, wind_speed).numpy() / initial_Q
        valid = (x >= 10) & (response > 1e-15)
        xy = np.stack((x[valid], y[valid]), axis=1)
        if (len(np.unique(xy, axis=0)) < 4 or np.linalg.matrix_rank(xy - xy.mean(axis=0)) < 2
                or np.count_nonzero(field[valid] > 1e-15) < 3):
            return InversionResult("insufficient_support", "weak_geometry_or_signal")
        return self._optimize(model, coords, wind_speed, torch.from_numpy(field / scale), scale)

    def _optimize(self, model, coords, wind, target, scale):
        adam = torch.optim.Adam(model.parameters(), lr=self.lr)
        scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(adam, factor=.3, patience=50)
        warm = min(self.max_iter, self.adam_limit)
        adam_steps = refinement = evaluations = 0

        def objective():
            nonlocal evaluations
            evaluations += 1
            model.zero_grad(set_to_none=True)
            loss = ((model(*coords, wind) / scale - target) ** 2).mean()
            loss.backward()
            if not isfinite(loss.item()) or any(not isfinite(p.grad.item()) for p in model.parameters()):
                raise FloatingPointError
            return loss

        try:
            loss = objective()
            # At a numerically exact start, Adam can amplify geodesic round-off.
            # Preserve the requested minimum-step/budget diagnostics otherwise.
            if self.min_iter == 0 and loss.item() <= 1e-24 and all(
                    abs(p.grad.item()) <= self.tol for p in model.parameters()):
                return InversionResult("simulation_fit", "exact_start", 0, 0, evaluations,
                                       loss.item(), model.Q.item(), 0., 0.)
            while adam_steps + refinement < self.max_iter:
                if adam_steps < warm:
                    adam.step()
                    adam_steps += 1
                else:
                    if not refinement:
                        refine = torch.optim.LBFGS(
                            model.parameters(), max_iter=10, line_search_fn="strong_wolfe",
                            tolerance_grad=min(1e-7, self.tol),
                            tolerance_change=min(1e-14, self.tol**2 / 100))
                    before = tuple(p.item() for p in model.parameters())
                    refine.step(objective)
                    refinement += 1
                # Always evaluate the parameters after the update, including the final step.
                loss = objective()
                if not refinement:
                    scheduler.step(loss.item())
                if (adam_steps + refinement >= self.min_iter and
                        max(abs(p.grad.item()) for p in model.parameters()) <= self.tol):
                    q = model.Q.item()
                    if not 0 < q <= 100 or loss.item() >= target.square().mean().item():
                        return InversionResult("insufficient_support", "uninformative_fit",
                                               adam_steps, refinement, evaluations)
                    return InversionResult("simulation_fit", "stationary", adam_steps, refinement,
                                           evaluations, loss.item(), q, model.src_x.item(), model.src_y.item())
                if (refinement and adam_steps + refinement < self.max_iter and
                        before == tuple(p.item() for p in model.parameters())):
                    return InversionResult("exhausted", "refinement_stalled", adam_steps, refinement,
                                           evaluations, loss.item())
        except (FloatingPointError, OverflowError, ZeroDivisionError):
            return InversionResult("invalid", "numerical_failure", adam_steps, refinement, evaluations)
        return InversionResult("exhausted", "step_limit", adam_steps, refinement, evaluations, loss.item())
