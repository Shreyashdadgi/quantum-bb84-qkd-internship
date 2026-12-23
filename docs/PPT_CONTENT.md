# BB84 Quantum Key Distribution (QKD) — Internship Presentation Content

This document provides complete, slide-by-slide content covering all 12 required internship presentation sections, populated with exact verified outputs from Qiskit `2.6.3` and `qiskit-aer` `0.18.4`.

---

## Slide 1 — Section 1: Project Title
- **Title:** BB84 Quantum Key Distribution (QKD) Protocol Simulation with Eavesdropper Detection
- **Subtitle:** Quantum Cryptography Implementation, Channel Noise Analysis & Statistical Verification in Qiskit
- **Track:** Quantum Computing Virtual Internship Project
- **Stack:** Python `3.11.18` | Qiskit `2.6.3` | Qiskit Aer `0.18.4` (`AerSimulator`)

---

## Slide 2 — Section 2: Project Level
- **Classification:** Intermediate / Independent Project
- **Why Intermediate Level:**
  - Moves beyond single-gate tutorials to an end-to-end cryptographic protocol simulation (`Alice → Channel/Eve → Bob → Sifting → Sampling → Decision`).
  - Models dynamic mid-circuit quantum measurement and state re-preparation for Eve's intercept-resend attack.
  - Incorporates realistic `qiskit_aer.noise.NoiseModel` (depolarizing + readout errors) and contrasts channel noise against active eavesdropping using the **11% Shor–Preskill threshold**.
  - Statistically validates analytical detection probability $P_{\mathrm{detect}}(k) = 1 - (3/4)^k$ via 1,000-trial Qiskit Monte Carlo experiments across 4,000 intercepted qubits.
- **Deliverables:** Modular Python package (`src/`), Colab-ready executed Jupyter notebook (`notebooks/`), 4 high-DPI plots (`outputs/`), automated PPTX deck, and GitHub repository.

---

## Slide 3 — Section 3: Problem Statement
- **Classical Key Exchange Vulnerability:** Public-key schemes (RSA, Diffie–Hellman, ECC) depend on integer factorization and discrete logarithms — both solvable in polynomial time by **Shor's algorithm** on fault-tolerant quantum computers.
- **Harvest-Now, Decrypt-Later Threat:** Adversaries can archive encrypted classical traffic today and decrypt it once large-scale quantum hardware matures.
- **No Native Intrusion Detection in Classical Channels:** Passive wiretapping on classical optical fiber leaves no physical trace at the receiver.
- **Core Objective:** Implement and simulate the **BB84 Quantum Key Distribution** protocol to demonstrate how quantum measurement collapse enables Alice and Bob to generate a shared secret key while **statistically detecting any eavesdropper (Eve)** via an unmistakable spike in the Quantum Bit Error Rate (QBER).

---

## Slide 4 — Section 4: Project Overview
- **Goal:** Simulate a complete BB84 QKD pipeline across four channel conditions (`N = 1,000` qubits per run; `seed = 42`) and prove eavesdropper detectability.
- **Four Simulated Benchmark Scenarios:**
  1. **Secure Channel (Ideal, No Eve):** Baseline noiseless transmission verifying **0.00% QBER** and **245-bit** clean secret key establishment.
  2. **Intercepted Channel (Eve Attack, Ideal):** Eve performs intercept-resend on every qubit, introducing **23.67% checked QBER** (**25.92% full sifted QBER**) and triggering protocol abort.
  3. **Noisy Channel (No Eve):** 3.0% depolarizing + 1.0% readout error yields **6.12% checked QBER** (**4.90% full sifted QBER**), staying safely below the **11.00% Shor–Preskill limit**.
  4. **Noisy + Intercepted Channel (Eve + Noise):** Combined error climbs to **28.98% checked QBER** (**27.76% full sifted QBER**), cleanly separated from benign channel noise.
- **Statistical Proof:** A 4,000-qubit intercepted pool (`1,981` sifted bits, `26.10%` QBER) confirms **99.60% empirical detection** at just $k = 16$ check bits and **100.00%** by $k = 24$.

---

## Slide 5 — Section 5: Quantum Computing Concepts Used
1. **Qubits & State Encoding:** Bit `0` and `1` encoded across two conjugate bases:
   - Computational ($Z$) basis: $|0\rangle$, $|1\rangle = X|0\rangle$
   - Diagonal ($X$) basis: $|+\rangle = H|0\rangle$, $|-\rangle = H X|0\rangle$
2. **Quantum Gates:**
   - **Pauli-$X$ Gate:** Bit flip ($|0\rangle \leftrightarrow |1\rangle$).
   - **Hadamard ($H$) Gate:** Creates equal superposition ($|+\rangle, |-\rangle$) and rotates between $Z$ and $X$ measurement bases.
3. **Non-Orthogonal States & No-Cloning Theorem:** Because $\langle 0 | + \rangle = 1/\sqrt{2} \neq 0$, no unitary operation can copy an unknown BB84 qubit without error.
4. **Measurement Collapse:** If Eve or Bob measures in the wrong basis, the state collapses probabilistically (`50%` `0`, `50%` `1`), destroying original encoding information.
5. **Quantum Bit Error Rate (QBER):** Fraction of mismatched bits among basis-reconciled qubits; analytical intercept-resend QBER $= \frac{1}{2}(0) + \frac{1}{2}(\frac{1}{2}) = 25\%$.
6. **Shor–Preskill Security Threshold (`11%`):** Asymptotic QBER ceiling below which one-way error correction and privacy amplification can distill an unconditionally secure key.

---

## Slide 6 — Section 6: Tools and Technologies
| Tool / Library | Pinned Version | Role in Project |
| :--- | :---: | :--- |
| **Python** | `3.11.18` | Core programming language and CLI/script runtime |
| **Qiskit** | `2.6.3` | Quantum circuit construction (`QuantumCircuit`, `transpile`, `mpl` drawer) |
| **Qiskit Aer** | `0.18.4` | High-speed `AerSimulator` backend and `NoiseModel` (`depolarizing_error`, `ReadoutError`) |
| **NumPy** | `2.4.6` | Reproducible PRNG bit/basis generation (`default_rng`) and vectorized sifting/QBER metrics |
| **Matplotlib** | `3.11.2` | Publication-quality 300 DPI plots (`qber_comparison.png`, `detection_probability.png`, `basis_matching_hist.png`) |
| **pylatexenc** | `2.11` | LaTeX-grade quantum circuit rendering in Qiskit `mpl` circuit diagrams |
| **Jupyter** | `1.1.1` | Interactive, Colab-ready notebook execution (`nbconvert --execute`) |
| **python-pptx** | `1.0.2` | Programmatic generation of `outputs/BB84_QKD_Presentation.pptx` |

---

## Slide 7 — Section 7: Methodology / Implementation
- **Step 1 — Random Bit & Basis Generation:** Alice generates `N = 1,000` random bits and bases (`Z=0`, `X=1`); Bob independently generates `N = 1,000` bases.
- **Step 2 — Quantum State Preparation:** For each qubit, Alice applies `X` (if bit=1) and `H` (if basis=X).
- **Step 3 — Channel Transmission / Eve Intercept-Resend:**
  - *Secure:* Qubit traverses an identity channel gate (`id`, preserving channel noise hooks via `optimization_level=0`).
  - *Intercepted:* Eve applies `H` (if `eve_basis=X`), measures into `c_eve`, and applies `H` again to resend her collapsed eigenstate.
- **Step 4 — Bob Measurement & Classical Sifting:** Bob measures in `bob_basis`; Alice & Bob discard `510` mismatched qubits (`51.00%`) and keep `490` matched qubits (`49.00%`).
- **Step 5 — Parameter Estimation & Abort Decision:** Half (`k = 245`) of the sifted bits are publicly compared to compute `checked_qber`, leaving `245` secret key bits if `checked_qber <= threshold`.
- **Visual Reference:** `outputs/sample_circuit.png`

---

## Slide 8 — Section 8: Code (Annotated Snippets)
- **Snippet 1 — Single-Qubit Alice → (Eve) → Bob Circuit (`src/bb84_simulation.py`):**
  ```python
  # 1. Alice encodes bit in Z (0) or X (1) basis
  if alice_bit == 1:
      qc.x(qr[0])
  if alice_basis == 1:
      qc.h(qr[0])
  qc.barrier(label="Alice")

  # 2. Eve intercept-resend collapses & re-encodes state
  if eve_active:
      if eve_basis == 1:
          qc.h(qr[0])
      qc.measure(qr[0], c_eve[0])
      if eve_basis == 1:
          qc.h(qr[0])
      qc.barrier(label="Eve")
  ```
- **Snippet 2 — Noise-Preserving AerSimulator Execution (`src/bb84_simulation.py`):**
  ```python
  # optimization_level=0 preserves explicit channel 'id' gates for NoiseModel
  transpiled = transpile(circuits, simulator, optimization_level=0)
  result = simulator.run(transpiled, shots=1).result()
  ```
- **Snippet 3 — Classical Sifting & Check-Bit QBER Sampling:**
  ```python
  sifted_indices = np.flatnonzero(alice_bases == bob_bases)
  checked_qber = n_check_errors / n_checked
  eve_detected = checked_qber > (config.qber_threshold if active_noise else 0.0)
  ```

---

## Slide 9 — Section 9: Results and Outputs (Part A — QBER Comparison)
- **Exact Simulation Summary (`N = 1,000` Qubits, `490` Sifted, `245` Checked, `245` Secret Key Bits):**

| Scenario | Channel Noise | Checked QBER | Full Sifted QBER | Mismatched Err | Decision |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Secure Channel (Ideal)** | None | **0.00%** (0/245) | **0.00%** (0/490) | 50.20% | `SECURE - KEY ESTABLISHED` |
| **Noisy Channel (No Eve)** | 3% Depol + 1% RO | **6.12%** (15/245) | **4.90%** (24/490) | 49.61% | `SECURE - KEY ESTABLISHED` |
| **Intercepted (Eve, Ideal)** | None | **23.67%** (58/245) | **25.92%** (127/490) | 48.82% | `COMPROMISED - ABORT` |
| **Noisy + Intercepted** | 3% Depol + 1% RO | **28.98%** (71/245) | **27.76%** (136/490) | 48.82% | `COMPROMISED - ABORT` |

- **Visual Reference:** `outputs/qber_comparison.png`

---

## Slide 10 — Section 9: Results and Outputs (Part B — Detection Proof & Basis Matching)
- **Statistical Detection Results (Pool: `4,000` intercepted qubits → `1,981` sifted bits, Pool QBER = `26.10%`, `1,000` Monte Carlo trials/point):**
  - `k = 1`: Theory `25.00%` | Empirical Qiskit `25.20%`
  - `k = 4`: Theory `68.36%` | Empirical Qiskit `70.60%`
  - `k = 10`: Theory `94.37%` | Empirical Qiskit `96.00%`
  - `k = 16`: Theory `99.00%` | Empirical Qiskit `99.60%`
  - `k = 24`: Theory `99.90%` | Empirical Qiskit `100.00%`
- **Basis Reconciliation Breakdown (`N = 1,000`):**
  - Matched (Kept): `Z-Z = 240 (24.0%)`, `X-X = 250 (25.0%)` → Total `490 (49.00%)`
  - Mismatched (Discarded): `Z-X = 259 (25.9%)`, `X-Z = 251 (25.1%)` → Total `510 (51.00%)`
- **Visual References:** `outputs/detection_probability.png` and `outputs/basis_matching_hist.png`

---

## Slide 11 — Section 10: Observations and Learnings
1. **Conjugate Bases Enforce Information-Theoretic Security:** Whenever Alice and Bob mismatch bases (`51.00%`), measurement outcomes are completely uncorrelated (`50.20%` error in ideal secure channel), confirming quantum uncertainty.
2. **Eve Gains Incomplete Knowledge at Heavy Cost:** Even when sacrificing secrecy, Eve guessed Alice's basis on only `50.90%` of qubits and achieved `75.10%` accuracy on sifted bits — leaving `25.92%` sifted QBER that betrays her presence.
3. **Exponential Statistical Detection:** Detection confidence rises rapidly with check sample size $k$; checking just `16` sifted bits already achieves `99.60%` empirical detection (`99.00%` theoretical).
4. **Threshold Separation Under Noise:** Realistic hardware/channel noise (`3.0%` depolarizing + `1.0%` readout) yields `6.12%` checked QBER (`4.90%` full sifted), remaining cleanly separable from an active intercept-resend attack (`28.98%`) around the `11.00%` Shor–Preskill bound.

---

## Slide 12 — Section 11: Challenges and Limitations
1. **Qiskit Transpiler Identity Gate Optimization (Technical Pitfall Solved):** By default (`optimization_level >= 1`), `transpile()` eliminates `id` gates representing noisy transmission channels, silently dropping depolarizing channel noise to `0%`. Solved by keeping `optimization_level=0` during transpilation.
2. **Classical Channel Authentication Assumption:** BB84 requires an *authenticated* classical channel for basis sifting and QBER checks; otherwise, an adversary could mount a classical Man-in-the-Middle attack.
3. **Ideal Single-Photon Assumption:** Real fiber implementations using attenuated laser pulses face **Photon-Number-Splitting (PNS)** attacks on multi-photon pulses (mitigated in practice by Decoy-State BB84).
4. **Finite-Key & Post-Processing Scope:** Our simulation measures raw QBER and splits check vs. raw secret keys, leaving classical error correction (e.g., CASCADE/LDPC) and privacy amplification (Toeplitz hashing) as modular extensions.

---

## Slide 13 — Section 12: Conclusion and Future Scope
- **Conclusion:**
  - Built and verified a reproducible Qiskit `2.6.3` / `AerSimulator` implementation of the BB84 protocol demonstrating `0.00%` QBER on ideal secure links, `23.67%` checked (`25.92%` sifted) QBER under Eve's intercept-resend attack, `6.12%` checked (`4.90%` sifted) QBER under benign noise, and `99.60%–100.00%` statistical detection with `16–24` check bits.
- **Future Scope:**
  1. **Classical Post-Processing Pipeline:** Integrate CASCADE / LDPC error correction and universal Toeplitz-matrix privacy amplification for noisy secure keys.
  2. **Decoy-State BB84 & E91 Protocols:** Extend simulation to weak coherent pulses (PNS defense) and entanglement-based Ekert-91 Bell-inequality QKD.
  3. **Real QPU Execution:** Run small-scale BB84 circuits on IBM Quantum backends via `qiskit-ibm-runtime` to measure physical hardware QBER vs. `AerSimulator` noise models.
