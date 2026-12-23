"""BB84 Quantum Key Distribution (QKD) Protocol Simulation with Qiskit.

Implements the Bennett-Brassard 1984 (BB84) quantum key distribution protocol
using Qiskit and Qiskit Aer (AerSimulator). Supports:
- Configurable qubit count and random seed for reproducible runs
- Toggleable Eve intercept-resend eavesdropping attack
- Optional quantum channel depolarizing and readout noise model
- Key sifting, random check-bit sampling, QBER calculation, and abort thresholding
- Statistical Monte Carlo validation of eavesdropper detection probability
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister, transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, ReadoutError, depolarizing_error

BASIS_NAMES: Dict[int, str] = {0: "Z", 1: "X"}
SHOR_PRESKILL_QBER_THRESHOLD: float = 0.11  # ~11% asymptotic bound for 1-way post-processing


@dataclass
class BB84Config:
    """Configuration parameters for a BB84 protocol simulation run."""

    n_qubits: int = 1000
    eve_active: bool = False
    enable_noise: bool = False
    depolarizing_prob: float = 0.03
    readout_error_prob: float = 0.01
    noise_model: Optional[NoiseModel] = None
    check_fraction: float = 0.5
    qber_threshold: float = SHOR_PRESKILL_QBER_THRESHOLD
    seed: int = 42
    label: str = ""

    def __post_init__(self) -> None:
        if self.n_qubits < 2:
            raise ValueError("n_qubits must be at least 2.")
        if not 0.0 < self.check_fraction < 1.0:
            raise ValueError("check_fraction must be strictly between 0 and 1.")
        if not 0.0 <= self.depolarizing_prob <= 1.0:
            raise ValueError("depolarizing_prob must be between 0 and 1.")
        if not 0.0 <= self.readout_error_prob <= 0.5:
            raise ValueError("readout_error_prob must be between 0 and 0.5.")


@dataclass
class BB84Result:
    """Structured output metrics and bit arrays from a BB84 simulation run."""

    config: BB84Config
    alice_bits: np.ndarray
    alice_bases: np.ndarray
    bob_bases: np.ndarray
    bob_bits: np.ndarray
    eve_bases: Optional[np.ndarray]
    eve_bits: Optional[np.ndarray]
    sifted_indices: np.ndarray
    mismatched_indices: np.ndarray
    alice_sifted_key: np.ndarray
    bob_sifted_key: np.ndarray
    check_indices: np.ndarray
    final_alice_key: np.ndarray
    final_bob_key: np.ndarray
    n_sifted: int
    n_checked: int
    n_check_errors: int
    n_sifted_errors: int
    n_mismatched_errors: int
    sifted_qber: float
    checked_qber: float
    mismatched_error_rate: float
    basis_match_rate: float
    final_key_length: int
    final_key_qber: float
    eve_detected: bool
    channel_status: str
    basis_pair_counts: Dict[str, int] = field(default_factory=dict)
    eve_basis_match_rate: Optional[float] = None
    eve_bit_accuracy_on_sifted: Optional[float] = None


def generate_random_bits(n_bits: int, rng: np.random.Generator) -> np.ndarray:
    """Generate an array of n_bits uniformly random bits in {0, 1}."""
    return rng.integers(0, 2, size=n_bits, dtype=np.int8)


def create_channel_noise_model(
    depolarizing_prob: float = 0.03,
    readout_error_prob: float = 0.01,
) -> NoiseModel:
    """Build a Qiskit Aer NoiseModel for noisy quantum channel transmission.

    Applies single-qubit depolarizing noise to channel identity and encoding/decoding
    gates (``id``, ``x``, ``h``) and symmetric readout bit-flip errors during measurement.
    """
    noise_model = NoiseModel()
    if depolarizing_prob > 0.0:
        depol = depolarizing_error(depolarizing_prob, 1)
        noise_model.add_all_qubit_quantum_error(depol, ["id", "x", "h"])
    if readout_error_prob > 0.0:
        p = readout_error_prob
        readout = ReadoutError([[1.0 - p, p], [p, 1.0 - p]])
        noise_model.add_all_qubit_readout_error(readout)
    return noise_model


def build_bb84_qubit_circuit(
    alice_bit: int,
    alice_basis: int,
    bob_basis: int,
    eve_active: bool = False,
    eve_basis: Optional[int] = None,
    include_channel_id: bool = True,
) -> QuantumCircuit:
    """Construct a single-qubit BB84 QuantumCircuit for Alice -> (Eve) -> Bob.

    Basis convention:
        0 -> Computational (Z) basis: |0>, |1>
        1 -> Diagonal (X) basis: |+>, |->

    When ``eve_active`` is True, Eve measures the incoming qubit in ``eve_basis``
    (collapsing the quantum state per the No-Cloning Theorem) and re-encodes
    the measured outcome in ``eve_basis`` before forwarding to Bob.
    """
    qr = QuantumRegister(1, "q")
    c_bob = ClassicalRegister(1, "bob")

    if eve_active:
        if eve_basis is None:
            raise ValueError("eve_basis must be provided when eve_active is True.")
        c_eve = ClassicalRegister(1, "eve")
        qc = QuantumCircuit(qr, c_eve, c_bob)
    else:
        c_eve = None
        qc = QuantumCircuit(qr, c_bob)

    # 1. Alice prepares qubit according to her random bit and basis
    if alice_bit == 1:
        qc.x(qr[0])
    if alice_basis == 1:
        qc.h(qr[0])
    qc.barrier(label="Alice")

    # 2. Quantum Channel (optional Eve intercept-resend attack)
    if eve_active and c_eve is not None:
        if eve_basis == 1:
            qc.h(qr[0])
        qc.measure(qr[0], c_eve[0])
        if eve_basis == 1:
            qc.h(qr[0])
        if include_channel_id:
            qc.id(qr[0])
        qc.barrier(label="Eve")
    else:
        if include_channel_id:
            qc.id(qr[0])
        qc.barrier(label="Channel")

    # 3. Bob measures qubit in his randomly chosen basis
    if bob_basis == 1:
        qc.h(qr[0])
    qc.measure(qr[0], c_bob[0])

    return qc


def build_sample_bb84_circuit(eve_active: bool = True) -> QuantumCircuit:
    """Create a 4-qubit illustrative BB84 circuit covering all basis combinations.

    Qubit assignments:
        q0: Alice bit=0, basis=Z | Eve basis=Z (if active) | Bob basis=Z
        q1: Alice bit=1, basis=Z | Eve basis=X (if active) | Bob basis=Z
        q2: Alice bit=0, basis=X | Eve basis=Z (if active) | Bob basis=X
        q3: Alice bit=1, basis=X | Eve basis=X (if active) | Bob basis=Z
    """
    n = 4
    alice_bits = [0, 1, 0, 1]
    alice_bases = [0, 0, 1, 1]
    eve_bases = [0, 1, 0, 1]
    bob_bases = [0, 0, 1, 0]

    qr = QuantumRegister(n, "q")
    c_bob = ClassicalRegister(n, "bob")

    if eve_active:
        c_eve = ClassicalRegister(n, "eve")
        qc = QuantumCircuit(qr, c_eve, c_bob)
    else:
        c_eve = None
        qc = QuantumCircuit(qr, c_bob)

    # Alice Encoding
    for i in range(n):
        if alice_bits[i] == 1:
            qc.x(qr[i])
        if alice_bases[i] == 1:
            qc.h(qr[i])
    qc.barrier(label="Alice")

    # Channel / Eve Intercept-Resend
    if eve_active and c_eve is not None:
        for i in range(n):
            if eve_bases[i] == 1:
                qc.h(qr[i])
        for i in range(n):
            qc.measure(qr[i], c_eve[i])
        for i in range(n):
            if eve_bases[i] == 1:
                qc.h(qr[i])
        qc.barrier(label="Eve")
    else:
        for i in range(n):
            qc.id(qr[i])
        qc.barrier(label="Channel")

    # Bob Measurement
    for i in range(n):
        if bob_bases[i] == 1:
            qc.h(qr[i])
        qc.measure(qr[i], c_bob[i])

    return qc


def _parse_single_shot_counts(bitstring: str, eve_active: bool) -> Tuple[int, Optional[int]]:
    """Parse a 1-qubit BB84 measurement bitstring from Qiskit Aer counts.

    Qiskit orders multi-register bitstrings with the last-added register first.
    When registers are added as (qr, c_eve, c_bob), the string format is '<bob> <eve>'.
    """
    if eve_active:
        parts = bitstring.strip().split()
        return int(parts[0]), int(parts[1])
    return int(bitstring.strip()), None


def _resolve_simulator(config: BB84Config) -> Tuple[AerSimulator, Optional[NoiseModel]]:
    """Instantiate an AerSimulator configured with optional channel noise."""
    active_noise = config.noise_model
    if active_noise is None and config.enable_noise:
        active_noise = create_channel_noise_model(
            depolarizing_prob=config.depolarizing_prob,
            readout_error_prob=config.readout_error_prob,
        )
    simulator = AerSimulator(noise_model=active_noise, seed_simulator=config.seed)
    return simulator, active_noise


def run_bb84_protocol(config: BB84Config) -> BB84Result:
    """Execute the full BB84 QKD protocol end-to-end on Qiskit AerSimulator."""
    rng = np.random.default_rng(config.seed)

    alice_bits = generate_random_bits(config.n_qubits, rng)
    alice_bases = generate_random_bits(config.n_qubits, rng)
    bob_bases = generate_random_bits(config.n_qubits, rng)
    eve_bases = generate_random_bits(config.n_qubits, rng) if config.eve_active else None

    simulator, active_noise = _resolve_simulator(config)
    include_channel_id = active_noise is not None

    circuits: List[QuantumCircuit] = [
        build_bb84_qubit_circuit(
            alice_bit=int(alice_bits[i]),
            alice_basis=int(alice_bases[i]),
            bob_basis=int(bob_bases[i]),
            eve_active=config.eve_active,
            eve_basis=int(eve_bases[i]) if eve_bases is not None else None,
            include_channel_id=include_channel_id,
        )
        for i in range(config.n_qubits)
    ]

    # optimization_level=0 preserves explicit channel identity gates for noise models
    transpiled = transpile(circuits, simulator, optimization_level=0)
    result = simulator.run(transpiled, shots=1).result()

    bob_bits = np.zeros(config.n_qubits, dtype=np.int8)
    eve_bits = np.zeros(config.n_qubits, dtype=np.int8) if config.eve_active else None

    for idx in range(config.n_qubits):
        counts = result.get_counts(idx)
        measured_str = next(iter(counts.keys()))
        bob_val, eve_val = _parse_single_shot_counts(measured_str, config.eve_active)
        bob_bits[idx] = bob_val
        if eve_bits is not None and eve_val is not None:
            eve_bits[idx] = eve_val

    # Classical basis reconciliation (sifting)
    match_mask = alice_bases == bob_bases
    sifted_indices = np.flatnonzero(match_mask)
    mismatched_indices = np.flatnonzero(~match_mask)

    alice_sifted_key = alice_bits[sifted_indices]
    bob_sifted_key = bob_bits[sifted_indices]
    n_sifted = len(sifted_indices)
    if n_sifted < 2:
        raise RuntimeError("Too few sifted bits to split into check and secret keys.")

    # Public parameter estimation: sample check bits to estimate QBER
    n_checked = max(1, min(n_sifted - 1, int(round(n_sifted * config.check_fraction))))
    perm = rng.permutation(n_sifted)
    check_positions = np.sort(perm[:n_checked])
    key_positions = np.sort(perm[n_checked:])

    check_indices = sifted_indices[check_positions]
    final_alice_key = alice_sifted_key[key_positions]
    final_bob_key = bob_sifted_key[key_positions]

    n_check_errors = int(np.sum(alice_sifted_key[check_positions] != bob_sifted_key[check_positions]))
    n_sifted_errors = int(np.sum(alice_sifted_key != bob_sifted_key))
    n_mismatched_errors = (
        int(np.sum(alice_bits[mismatched_indices] != bob_bits[mismatched_indices]))
        if len(mismatched_indices) > 0
        else 0
    )
    final_key_errors = int(np.sum(final_alice_key != final_bob_key))

    checked_qber = n_check_errors / n_checked
    sifted_qber = n_sifted_errors / n_sifted
    mismatched_error_rate = (
        n_mismatched_errors / len(mismatched_indices) if len(mismatched_indices) > 0 else 0.0
    )
    final_key_qber = final_key_errors / len(final_alice_key) if len(final_alice_key) > 0 else 0.0
    basis_match_rate = n_sifted / config.n_qubits

    # Detection decision: in noiseless mode any error (>0) indicates tampering;
    # in noisy mode compare against the Shor-Preskill security threshold (11%).
    effective_threshold = config.qber_threshold if active_noise is not None else 0.0
    eve_detected = checked_qber > effective_threshold
    channel_status = (
        "COMPROMISED - ABORT KEY EXCHANGE"
        if eve_detected
        else "SECURE - KEY ESTABLISHED"
    )

    basis_pair_counts = {
        "Z-Z (Match)": int(np.sum((alice_bases == 0) & (bob_bases == 0))),
        "X-X (Match)": int(np.sum((alice_bases == 1) & (bob_bases == 1))),
        "Z-X (Mismatch)": int(np.sum((alice_bases == 0) & (bob_bases == 1))),
        "X-Z (Mismatch)": int(np.sum((alice_bases == 1) & (bob_bases == 0))),
    }

    eve_basis_match_rate: Optional[float] = None
    eve_bit_accuracy_on_sifted: Optional[float] = None
    if eve_bases is not None and eve_bits is not None:
        eve_basis_match_rate = float(np.mean(eve_bases == alice_bases))
        eve_bit_accuracy_on_sifted = float(
            np.mean(eve_bits[sifted_indices] == alice_sifted_key)
        )

    return BB84Result(
        config=config,
        alice_bits=alice_bits,
        alice_bases=alice_bases,
        bob_bases=bob_bases,
        bob_bits=bob_bits,
        eve_bases=eve_bases,
        eve_bits=eve_bits,
        sifted_indices=sifted_indices,
        mismatched_indices=mismatched_indices,
        alice_sifted_key=alice_sifted_key,
        bob_sifted_key=bob_sifted_key,
        check_indices=check_indices,
        final_alice_key=final_alice_key,
        final_bob_key=final_bob_key,
        n_sifted=n_sifted,
        n_checked=n_checked,
        n_check_errors=n_check_errors,
        n_sifted_errors=n_sifted_errors,
        n_mismatched_errors=n_mismatched_errors,
        sifted_qber=sifted_qber,
        checked_qber=checked_qber,
        mismatched_error_rate=mismatched_error_rate,
        basis_match_rate=basis_match_rate,
        final_key_length=len(final_alice_key),
        final_key_qber=final_key_qber,
        eve_detected=eve_detected,
        channel_status=channel_status,
        basis_pair_counts=basis_pair_counts,
        eve_basis_match_rate=eve_basis_match_rate,
        eve_bit_accuracy_on_sifted=eve_bit_accuracy_on_sifted,
    )


def theoretical_detection_probability(k_values: np.ndarray | List[int]) -> np.ndarray:
    """Return analytical BB84 eavesdropper detection probability P = 1 - (3/4)^k."""
    k_arr = np.asarray(k_values, dtype=np.float64)
    return 1.0 - (0.75 ** k_arr)


def run_detection_monte_carlo(
    k_values: List[int],
    n_pool_qubits: int = 4000,
    n_trials: int = 1000,
    seed: int = 123,
) -> Dict[str, np.ndarray]:
    """Verify eavesdropper detection probability via Qiskit AerSimulator trials.

    Simulates ``n_pool_qubits`` BB84 transmissions under an active Eve intercept-resend
    attack on Qiskit's AerSimulator, extracts the sifted qubits, and performs ``n_trials``
    independent check-bit draws for each check length ``k`` in ``k_values``.
    """
    pool_res = run_bb84_protocol(
        BB84Config(
            n_qubits=n_pool_qubits,
            eve_active=True,
            enable_noise=False,
            check_fraction=0.5,
            seed=seed,
            label="Monte Carlo Intercepted Pool",
        )
    )
    errors = (pool_res.alice_sifted_key != pool_res.bob_sifted_key).astype(np.int8)
    n_sifted_pool = len(errors)
    rng = np.random.default_rng(seed + 1)

    empirical_probs = []
    for k in k_values:
        if k > n_sifted_pool:
            raise ValueError(f"k={k} exceeds sifted pool size {n_sifted_pool}.")
        detected_count = 0
        for _ in range(n_trials):
            sample_idx = rng.choice(n_sifted_pool, size=k, replace=False)
            if np.any(errors[sample_idx] == 1):
                detected_count += 1
        empirical_probs.append(detected_count / n_trials)

    k_arr = np.asarray(k_values, dtype=np.int32)
    return {
        "k": k_arr,
        "theoretical": theoretical_detection_probability(k_arr),
        "empirical": np.asarray(empirical_probs, dtype=np.float64),
        "pool_sifted_qber": np.array([pool_res.sifted_qber], dtype=np.float64),
        "pool_sifted_bits": np.array([n_sifted_pool], dtype=np.int32),
    }


def run_standard_benchmarks(
    n_qubits: int = 1000,
    seed: int = 42,
) -> Dict[str, BB84Result]:
    """Run the four benchmark BB84 scenarios (ideal/noisy x secure/intercepted)."""
    scenarios = [
        (
            "secure_ideal",
            BB84Config(
                n_qubits=n_qubits,
                eve_active=False,
                enable_noise=False,
                seed=seed,
                label="Secure Channel (Ideal, No Eve)",
            ),
        ),
        (
            "intercepted_ideal",
            BB84Config(
                n_qubits=n_qubits,
                eve_active=True,
                enable_noise=False,
                seed=seed,
                label="Intercepted Channel (Eve Attack)",
            ),
        ),
        (
            "secure_noisy",
            BB84Config(
                n_qubits=n_qubits,
                eve_active=False,
                enable_noise=True,
                depolarizing_prob=0.03,
                readout_error_prob=0.01,
                seed=seed,
                label="Noisy Channel (No Eve)",
            ),
        ),
        (
            "intercepted_noisy",
            BB84Config(
                n_qubits=n_qubits,
                eve_active=True,
                enable_noise=True,
                depolarizing_prob=0.03,
                readout_error_prob=0.01,
                seed=seed,
                label="Noisy + Intercepted Channel (Eve Attack)",
            ),
        ),
    ]
    return {key: run_bb84_protocol(cfg) for key, cfg in scenarios}


def format_results_summary(
    benchmarks: Dict[str, BB84Result],
    monte_carlo: Dict[str, np.ndarray],
) -> str:
    """Format exact simulation metrics into a structured human-readable report."""
    lines: List[str] = [
        "=" * 78,
        "BB84 QUANTUM KEY DISTRIBUTION (QKD) - QISKIT SIMULATION RESULTS SUMMARY",
        "=" * 78,
        "",
    ]

    for key, res in benchmarks.items():
        cfg = res.config
        noise_desc = (
            f"Depolarizing={cfg.depolarizing_prob:.1%}, Readout={cfg.readout_error_prob:.1%}"
            if cfg.enable_noise
            else "None (Ideal)"
        )
        lines.extend(
            [
                f"[{key}] {cfg.label}",
                f"  Qubits Transmitted (N)       : {cfg.n_qubits}",
                f"  Eve Active                   : {cfg.eve_active}",
                f"  Channel Noise Model          : {noise_desc}",
                f"  Basis-Matched (Sifted) Bits  : {res.n_sifted} ({res.basis_match_rate:.2%})",
                f"  Basis Pair Breakdown         : {res.basis_pair_counts}",
                f"  Checked Sample Bits (k)      : {res.n_checked}",
                f"  Checked Sample Errors        : {res.n_check_errors} / {res.n_checked}",
                f"  Checked Sample QBER          : {res.checked_qber:.2%}",
                f"  Full Sifted Key Errors       : {res.n_sifted_errors} / {res.n_sifted}",
                f"  Full Sifted QBER             : {res.sifted_qber:.2%}",
                f"  Mismatched Basis Error Rate  : {res.mismatched_error_rate:.2%}",
                f"  Distilled Secret Key Length  : {res.final_key_length} bits",
                f"  Distilled Key QBER           : {res.final_key_qber:.2%}",
                f"  Detection Threshold          : {(cfg.qber_threshold if cfg.enable_noise else 0.0):.2%}",
                f"  Protocol Status              : {res.channel_status}",
            ]
        )
        if res.eve_basis_match_rate is not None and res.eve_bit_accuracy_on_sifted is not None:
            lines.extend(
                [
                    f"  Eve Basis Match Rate         : {res.eve_basis_match_rate:.2%}",
                    f"  Eve Accuracy on Sifted Bits  : {res.eve_bit_accuracy_on_sifted:.2%}",
                ]
            )
        lines.append("")

    lines.extend(
        [
            "-" * 78,
            "EAVESDROPPER DETECTION PROBABILITY (P = 1 - (3/4)^k)",
            f"Intercepted Qiskit Pool: {int(monte_carlo['pool_sifted_bits'][0])} sifted bits, "
            f"Pool Sifted QBER = {monte_carlo['pool_sifted_qber'][0]:.2%}",
            "-" * 78,
            f"{'Check Bits (k)':>14} | {'Theoretical P(det)':>20} | {'Empirical Qiskit P(det)':>24}",
        ]
    )
    for k_val, th_val, emp_val in zip(
        monte_carlo["k"], monte_carlo["theoretical"], monte_carlo["empirical"]
    ):
        lines.append(f"{int(k_val):>14d} | {th_val:>19.2%} | {emp_val:>23.2%}")
    lines.append("=" * 78)
    return "\n".join(lines)


def main() -> None:
    """Run all BB84 benchmarks and save the summary log to outputs/results_summary.txt."""
    project_root = Path(__file__).resolve().parent.parent
    outputs_dir = project_root / "outputs"
    outputs_dir.mkdir(parents=True, exist_ok=True)

    benchmarks = run_standard_benchmarks(n_qubits=1000, seed=42)
    k_values = [1, 2, 4, 6, 8, 10, 12, 16, 20, 24, 30]
    monte_carlo = run_detection_monte_carlo(
        k_values=k_values,
        n_pool_qubits=4000,
        n_trials=1000,
        seed=123,
    )

    summary_text = format_results_summary(benchmarks, monte_carlo)
    summary_path = outputs_dir / "results_summary.txt"
    summary_path.write_text(summary_text, encoding="utf-8")
    print(summary_text)
    print(f"\nSaved summary log to: {summary_path}")


if __name__ == "__main__":
    main()
