"""Idealized Qiskit circuit demonstrations for transmon parameters.

This module does not perform a first-principles pulse-level transmon
simulation. It runs small two-level circuits and reports the transmon
parameters alongside a heuristic depolarizing noise model derived from the
anharmonicity. The distinction is intentional and documented in the README.
"""

from __future__ import annotations

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Statevector
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error


class QiskitTransmonSimulator:
    """Run idealized Qiskit demonstrations using transmon-derived metadata."""

    def __init__(self, f01, alpha, chi=None):
        self.f01 = float(f01)
        self.alpha = float(alpha)
        self.chi = None if chi is None else float(chi)
        self.noise_model = self._build_noise_model()
        self.simulator = AerSimulator(noise_model=self.noise_model)

    def _build_noise_model(self):
        """Build a heuristic depolarizing noise model from anharmonicity."""
        noise_model = NoiseModel()
        error_rate = min(max(0.05 / abs(self.alpha), 0.001), 0.1) if self.alpha != 0 else 0.1
        error_1q = depolarizing_error(error_rate, 1)
        noise_model.add_all_qubit_quantum_error(
            error_1q, ["u1", "u2", "u3", "h", "rx"]
        )
        return noise_model

    def create_simple_circuit(self):
        """Return a one-qubit Hadamard test circuit."""
        qc = QuantumCircuit(1, 1)
        qc.h(0)
        qc.measure(0, 0)
        return qc

    def _get_transpile_metadata(self, transpiled_circuit):
        ops = transpiled_circuit.count_ops()
        return {
            "depth": int(transpiled_circuit.depth()),
            "gate_count": int(sum(v for k, v in ops.items() if k != "measure")),
            "gate_types": dict(ops),
            "num_qubits": int(transpiled_circuit.num_qubits),
        }

    def get_hamiltonian_model(self):
        """Return the parameter set used by the idealized circuit demonstration."""
        model = {
            "f01": self.f01,
            "alpha": self.alpha,
            "description": "Duffing-oscillator parameter set for a two-level demonstration",
        }
        if self.chi is not None:
            model["chi"] = self.chi
        return model

    def run_simulation(self, shots=1024):
        """Run the noisy Hadamard circuit and return counts and metadata."""
        if shots <= 0:
            raise ValueError("shots must be positive")
        qc = self.create_simple_circuit()
        transpiled_circuit = transpile(qc, self.simulator)
        result = self.simulator.run(transpiled_circuit, shots=shots).result()
        counts = result.get_counts()
        return {
            "mode": "measurement",
            "counts": counts,
            "shots": int(shots),
            "transpile_info": self._get_transpile_metadata(transpiled_circuit),
            "physics_metrics": {
                "qubit_frequency_ghz": self.f01,
                "anharmonicity_ghz": self.alpha,
            },
            "hamiltonian_model": self.get_hamiltonian_model(),
        }

    def run_statevector_simulation(self):
        """Return ideal statevector amplitudes and probabilities for the Hadamard test."""
        qc = QuantumCircuit(1)
        qc.h(0)
        statevector = Statevector.from_instruction(qc)
        probabilities = {
            label: float(value) for label, value in statevector.probabilities_dict().items()
        }
        amplitudes = {}
        for index, amplitude in enumerate(statevector.data):
            label = format(index, f"0{qc.num_qubits}b")
            amplitudes[label] = {
                "real": float(np.real(amplitude)),
                "imag": float(np.imag(amplitude)),
            }
        return {
            "mode": "statevector",
            "statevector": amplitudes,
            "probabilities": probabilities,
            "physics_metrics": {
                "qubit_frequency_ghz": self.f01,
                "anharmonicity_ghz": self.alpha,
            },
            "hamiltonian_model": self.get_hamiltonian_model(),
        }

    def run_rabi_simulation(self, steps=30, shots=1024):
        """Run a noisy RX-angle sweep and return excited-state probabilities."""
        if steps < 2:
            raise ValueError("steps must be at least 2")
        if shots <= 0:
            raise ValueError("shots must be positive")
        thetas = np.linspace(0.0, 2.0 * np.pi, steps)
        probabilities = []
        for theta in thetas:
            qc = QuantumCircuit(1, 1)
            qc.rx(theta, 0)
            qc.measure(0, 0)
            transpiled_circuit = transpile(qc, self.simulator)
            counts = self.simulator.run(transpiled_circuit, shots=shots).result().get_counts()
            probabilities.append(float(counts.get("1", 0) / shots))
        return {
            "thetas": thetas.tolist(),
            "probabilities": probabilities,
            "shots": int(shots),
            "f01": self.f01,
            "alpha": self.alpha,
        }
