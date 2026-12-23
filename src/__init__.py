"""BB84 Quantum Key Distribution simulation and visualization package."""

from .bb84_simulation import (
    BB84Config,
    BB84Result,
    build_bb84_qubit_circuit,
    build_sample_bb84_circuit,
    create_channel_noise_model,
    format_results_summary,
    run_bb84_protocol,
    run_detection_monte_carlo,
    run_standard_benchmarks,
    theoretical_detection_probability,
)

__all__ = [
    "BB84Config",
    "BB84Result",
    "build_bb84_qubit_circuit",
    "build_sample_bb84_circuit",
    "create_channel_noise_model",
    "format_results_summary",
    "run_bb84_protocol",
    "run_detection_monte_carlo",
    "run_standard_benchmarks",
    "theoretical_detection_probability",
]
