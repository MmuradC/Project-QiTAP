"""Core physics models for QiTAP.

All energies are expressed in GHz. The transmon model is diagonalized in a
truncated charge basis. The resonator dispersive shift is a simple two-level
estimate, ``chi = g^2 / delta``; see the project README for the limitations.
"""

from __future__ import annotations

import numpy as np
import qutip


class CPWAnalyzer:
    """Approximate quasi-static analysis of a coplanar waveguide."""

    def __init__(self, w, s, er=11.9, h=500, t_m=0.1):
        """
        Args:
            w: Center conductor width (um).
            s: Gap width (um).
            er: Substrate relative permittivity (default: 11.9 for silicon).
            h: Substrate thickness (um).
            t_m: Metal thickness (um).
        """
        if w <= 0 or s <= 0:
            raise ValueError("CPW dimensions must be positive")
        self.w = float(w)
        self.s = float(s)
        self.er = float(er)
        self.h = float(h)
        self.t_m = float(t_m)

    def calculate_params(self):
        """Return effective permittivity, impedance, geometry factor and phase velocity."""
        eps_eff = (self.er + 1.0) / 2.0
        k = self.w / (self.w + 2.0 * self.s)

        def k_ratio(value):
            if value <= 0.707:
                root = np.sqrt(np.sqrt(1.0 - value**2))
                return np.pi / np.log(2.0 * (1.0 + root) / (1.0 - root))
            return np.log(2.0 * (1.0 + np.sqrt(value)) / (1.0 - np.sqrt(value))) / np.pi

        z0 = (376.73 / (4.0 * np.sqrt(eps_eff))) * k_ratio(k)
        return {
            "eps_eff": float(eps_eff),
            "z0": float(z0),
            "k": float(k),
            "v_p": float(299792458.0 / np.sqrt(eps_eff)),
        }


class ResonatorAnalyzer:
    """Length calculation for a half-wavelength CPW resonator."""

    def __init__(self, f_r, cpw_params):
        if f_r <= 0:
            raise ValueError("Resonator frequency must be positive")
        self.f_r = float(f_r)
        self.cpw_params = cpw_params

    def calculate_length(self):
        """Return the physical length of a half-wave resonator in millimeters."""
        length_m = self.cpw_params["v_p"] / (2.0 * self.f_r * 1e9)
        return float(length_m * 1e3)


class TransmonAnalyzer:
    """Charge-basis transmon Hamiltonian and energy-spectrum analysis."""

    def __init__(self, Ej=12.0, Ec=0.25, ng=0.0, n_max=15, f_r=None, g=None):
        """
        Args:
            Ej: Josephson energy (GHz).
            Ec: Charging energy (GHz).
            ng: Offset charge, typically between 0 and 0.5.
            n_max: Charge-basis half-width in Cooper-pair units.
            f_r: Optional resonator frequency (GHz).
            g: Optional qubit-resonator coupling strength (GHz).
        """
        if Ec <= 0:
            raise ValueError("Ec must be positive")
        if n_max < 2:
            raise ValueError("n_max must be at least 2")
        self.Ej = float(Ej)
        self.Ec = float(Ec)
        self.ng = float(ng)
        self.n_max = int(n_max)
        self.f_r = None if f_r is None else float(f_r)
        self.g = None if g is None else float(g)
        self.energies = None
        self.eigenstates = None

    def build_hamiltonian(self):
        """Build the transmon Hamiltonian using QuTiP charge-basis operators."""
        dim = 2 * self.n_max + 1
        n_hat = qutip.charge(self.n_max)
        h_charge = 4.0 * self.Ec * (n_hat - self.ng * qutip.qeye(dim)) ** 2
        h_josephson = -self.Ej / 2.0 * qutip.tunneling(dim, 1)
        return h_charge + h_josephson

    def compute_levels(self, num_levels=5):
        """Diagonalize the Hamiltonian and return energies relative to the ground state."""
        if num_levels < 1:
            raise ValueError("num_levels must be positive")
        evals, evecs = self.build_hamiltonian().eigenstates()
        self.energies = evals - evals[0]
        self.eigenstates = evecs
        return self.energies[:num_levels]

    def get_parameters(self):
        """Return f01, anharmonicity, Ej/Ec, self-Kerr and optional resonator parameters."""
        if self.energies is None:
            self.compute_levels()

        f01 = float(self.energies[1])
        f12 = float(self.energies[2] - self.energies[1])
        alpha = float(f12 - f01)
        params = {
            "f01": f01,
            "alpha": alpha,
            "Ej/Ec": float(self.Ej / self.Ec),
            "f12": f12,
            "self_kerr": float(alpha / 2.0),
        }

        if self.f_r is not None and self.g is not None:
            delta = float(f01 - self.f_r)
            if delta != 0.0:
                # Two-level dispersive estimate. This is intentionally reported
                # with the model so callers do not mistake it for a full
                # transmon-resonator diagonalization.
                params["chi"] = float((self.g**2) / delta)
                params["delta"] = delta
                params["f_r"] = float(self.f_r)
                params["g"] = float(self.g)

        return params

    def get_eigenstates(self):
        if self.eigenstates is None:
            raise RuntimeError("compute_levels() must be called first.")
        return self.eigenstates
