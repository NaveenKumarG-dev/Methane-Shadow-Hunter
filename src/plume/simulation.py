"""Numerical scenarios only. Never consumed as measurement inputs."""
import numpy as np
import torch
from typing import Optional
from .gaussian_plume import GaussianPlumeModel


class Simulation:
    @staticmethod
    def create_synthetic_observation(
        true_Q_kg_s: float = 0.014,    # ~50 kg/hr
        wind_speed: float = 3.0,
        source_height: float = 5.0,
        stability_class: str = "D",
        n_receptors: int = 200,
        domain_m: float = 3000,
        noise_level: float = 0.05,     # 5% Gaussian noise
        seed: Optional[int] = None,
    ) -> dict:
        """
        Create a synthetic observation for testing the inversion.
        
        Returns dict with receptor positions, observed concentrations,
        and true parameters for validation.
        """
        # Use a seed derived from the input parameters so each emission
        # rate + wind combination gets a unique (but reproducible) receptor layout.
        if seed is None:
            seed = int(abs(true_Q_kg_s * 1e6 + wind_speed * 1e3 + source_height * 10)) % (2**31)
        rng = np.random.RandomState(seed)

        if not np.isfinite(true_Q_kg_s) or true_Q_kg_s < 0:
            raise ValueError("invalid simulation rate")
        # The log-amplitude model has no zero parameter. Scale its unit response
        # by zero explicitly for no-release fixtures.
        # Ground truth model
        true_model = GaussianPlumeModel(
            emission_rate=true_Q_kg_s or 1.,
            source_x=0.0,
            source_y=0.0,
            source_height=source_height,
            stability_class=stability_class,
        )

        # Generate receptor positions (downwind, spread out)
        rx = rng.uniform(100, domain_m, n_receptors)
        ry = rng.uniform(-domain_m / 3, domain_m / 3, n_receptors)
        rz = np.zeros(n_receptors)  # Ground level

        rx_t = torch.tensor(rx, dtype=torch.float64)
        ry_t = torch.tensor(ry, dtype=torch.float64)
        rz_t = torch.tensor(rz, dtype=torch.float64)

        with torch.no_grad():
            true_conc = true_model.forward(rx_t, ry_t, rz_t, wind_speed).numpy()

        if true_Q_kg_s == 0:
            true_conc.fill(0)

        # Add noise
        noise = rng.normal(0, noise_level * np.max(true_conc), size=true_conc.shape)
        observed = np.maximum(true_conc + noise, 0)

        return {
            "receptor_x": rx,
            "receptor_y": ry,
            "receptor_z": rz,
            "observed_concentrations": observed,
            "true_concentrations": true_conc,
            "true_Q_kg_s": true_Q_kg_s,
            "true_Q_kg_hr": true_Q_kg_s * 3600,
            "wind_speed": wind_speed,
            "source_height": source_height,
            "stability_class": stability_class,
        }
