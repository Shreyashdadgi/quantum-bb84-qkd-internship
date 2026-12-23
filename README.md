# BB84 Quantum Key Distribution (QKD) Protocol Simulation with Eavesdropper Detection

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/YOUR_GITHUB_USERNAME/quantum-bb84-qkd-internship/blob/main/notebooks/BB84_QKD_Internship_Project.ipynb)
![Python](https://img.shields.io/badge/Python-3.11.18-blue.svg)
![Qiskit](https://img.shields.io/badge/Qiskit-2.6.3-6929C4.svg)
![Qiskit Aer](https://img.shields.io/badge/Qiskit--Aer-0.18.4-6929C4.svg)

**Project Level:** Intermediate / Independent Virtual Internship Project  
**Goal:** Implement the Bennett–Brassard 1984 (**BB84**) Quantum Key Distribution protocol in Qiskit using `AerSimulator`, simulate both secure and Eve-intercepted quantum channels (with and without channel noise), compute the Quantum Bit Error Rate (**QBER**), and statistically prove eavesdropper detection.

---

## Table of Contents
1. [Project Overview](#1-project-overview)
2. [Repository Architecture](#2-repository-architecture)
3. [Quantum Computing Concepts Demonstrated](#3-quantum-computing-concepts-demonstrated)
4. [Setup & Execution Instructions](#4-setup--execution-instructions)
5. [Google Colab Usage](#5-google-colab-usage)
6. [Exact Simulation Results](#6-exact-simulation-results)
7. [Visualizations](#7-visualizations)
8. [Acknowledgments & Transparency](#8-acknowledgments--transparency)

---

## 1. Project Overview
Classical public-key cryptosystems (RSA, Diffie–Hellman, ECC) depend on mathematical hardness assumptions threatened by Shor's algorithm. The **BB84 protocol** replaces computational assumptions with physical laws of quantum mechanics:

- **Alice** encodes random classical bits `{0, 1}` into non-orthogonal quantum states across two conjugate bases: Computational (`Z`: `|0⟩`, `|1⟩`) and Diagonal (`X`: `|+⟩`, `|-⟩`).
- **Quantum Channel / Eve:** Qubits travel across either an uncompromised channel (ideal or noisy) or an intercepted channel where **Eve** executes an **intercept-resend attack** (measuring each qubit in a random basis and resending the collapsed post-measurement state).
- **Bob** measures each incoming qubit in an independently chosen random basis (`Z` or `X`).
- **Sifting & QBER Check:** Over an authenticated classical channel, Alice and Bob discard mismatched-basis rounds (`~50%`), sacrifice a random sample `k` of sifted bits to compute the **QBER**, and compare it against the **11% Shor–Preskill security bound** (or `0%` in noiseless mode) to accept or abort key establishment.

---

## 2. Repository Architecture

```text
quantum-bb84-qkd-internship/
├── src/
│   ├── __init__.py                   # Package exports
│   ├── bb84_simulation.py            # Core Qiskit BB84 engine, NoiseModel & Monte Carlo trials
│   └── visualize.py                  # Generates 300-DPI charts + results_summary.txt
├── notebooks/
│   └── BB84_QKD_Internship_Project.ipynb  # Self-contained, executed Colab-ready notebook
├── scripts/
│   └── generate_ppt.py               # Automated python-pptx builder for 12-section slide deck
├── docs/
│   └── PPT_CONTENT.md                # Complete slide-by-slide content (12 internship sections)
├── outputs/
│   ├── results_summary.txt           # Exact logged numerical metrics from simulation run
│   ├── sample_circuit.png            # 4-qubit Alice -> (Eve) -> Bob Qiskit circuit diagram
│   ├── qber_comparison.png           # Secure vs. Noisy vs. Intercepted QBER bar chart
│   ├── detection_probability.png     # Analytical vs. Monte Carlo detection curve
│   ├── basis_matching_hist.png       # Basis-sifting & measurement outcome distribution
│   └── BB84_QKD_Presentation.pptx    # Generated 13-slide internship presentation
├── requirements.txt                  # Pinned dependencies (qiskit, qiskit-aer, etc.)
├── .gitignore
└── README.md
```

---

## 3. Quantum Computing Concepts Demonstrated
- **State Preparation & Gates:** Pauli-`X` gate for bit-flip encoding (`|0⟩ → |1⟩`) and Hadamard (`H`) gate for superposition (`|+⟩`, `|-⟩`) and `Z ↔ X` basis transformations.
- **No-Cloning Theorem:** Non-orthogonal states (`⟨0|+⟩ = 1/√2`) cannot be copied by Eve without disturbing them.
- **Wavefunction Collapse:** Eve guesses the wrong basis 50% of the time, collapsing the state and causing Bob to see a 50% bit error on those qubits (`0.5 × 0.5 = 25%` theoretical QBER).
- **Noise Modeling:** Qiskit Aer `NoiseModel` with single-qubit depolarizing noise (`3.0%`) and symmetric readout errors (`1.0%`), preserving channel `id` gates via `transpile(..., optimization_level=0)`.
- **Statistical Detection Law:** Probability of catching Eve across $k$ checked sifted bits scales as $P_{\mathrm{detect}}(k) = 1 - (3/4)^k$.

---

## 4. Setup & Execution Instructions

### Prerequisites
- Python `3.11+` (tested with Python `3.11.18`)
- `pip` or `uv`

### Local Installation
```bash
git clone https://github.com/YOUR_GITHUB_USERNAME/quantum-bb84-qkd-internship.git
cd quantum-bb84-qkd-internship

python -m venv .venv
# On Windows PowerShell:
.venv\Scripts\Activate.ps1
# On macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
```

### Run Simulations, Visualizations, Notebook, and Presentation
```bash
# 1. Run core BB84 protocol benchmarks and save outputs/results_summary.txt
python src/bb84_simulation.py

# 2. Generate all four 300-DPI plots in outputs/
python src/visualize.py

# 3. (Optional) Re-execute the Jupyter Notebook in-place
jupyter nbconvert --to notebook --execute --inplace notebooks/BB84_QKD_Internship_Project.ipynb

# 4. Generate the PowerPoint presentation in outputs/BB84_QKD_Presentation.pptx
python scripts/generate_ppt.py
```

---

## 5. Google Colab Usage
1. Click the **Open In Colab** badge at the top of this README (after pushing to GitHub, replace `YOUR_GITHUB_USERNAME` with your GitHub username in the badge URL).
2. Or upload `notebooks/BB84_QKD_Internship_Project.ipynb` directly to [Google Colab](https://colab.research.google.com/).
3. Run all cells (`Runtime → Run all`). The first setup cell automatically installs `qiskit`, `qiskit-aer`, and `pylatexenc` if they are not already present in the Colab runtime.

---

## 6. Exact Simulation Results
All results below are taken directly from [`outputs/results_summary.txt`](outputs/results_summary.txt) (`N = 1,000` qubits per benchmark scenario, `seed = 42`, `490` sifted bits = `49.00%` basis match rate, `k = 245` checked bits, `245` remaining distilled key bits):

| Scenario | Channel Noise Model | Checked QBER (`k = 245`) | Full Sifted QBER (`490` bits) | Mismatched Error Rate | Protocol Decision |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Secure Channel (Ideal, No Eve)** | None | **0.00%** (`0/245`) | **0.00%** (`0/490`) | `50.20%` | `SECURE - KEY ESTABLISHED` |
| **Noisy Channel (No Eve)** | 3.0% Depol + 1.0% Readout | **6.12%** (`15/245`) | **4.90%** (`24/490`) | `49.61%` | `SECURE - KEY ESTABLISHED` (`< 11.00%`) |
| **Intercepted Channel (Eve Attack)** | None | **23.67%** (`58/245`) | **25.92%** (`127/490`) | `48.82%` | `COMPROMISED - ABORT KEY EXCHANGE` |
| **Noisy + Intercepted (Eve Attack)** | 3.0% Depol + 1.0% Readout | **28.98%** (`71/245`) | **27.76%** (`136/490`) | `48.82%` | `COMPROMISED - ABORT KEY EXCHANGE` |

- **Basis Breakdown (`N = 1,000`):** `Z-Z (Match): 240`, `X-X (Match): 250`, `Z-X (Mismatch): 259`, `X-Z (Mismatch): 251`.
- **Eve Diagnostics (Ideal Intercepted Run):** Eve matched Alice's basis on **50.90%** of qubits and recovered **75.10%** of sifted bits, while betraying her presence with **25.92%** sifted QBER.
- **Statistical Detection Pool (`4,000` intercepted qubits → `1,981` sifted bits, `26.10%` pool QBER, `1,000` trials/point):**
  - `k = 4` check bits → `68.36%` theory | **70.60%** empirical Qiskit
  - `k = 10` check bits → `94.37%` theory | **96.00%** empirical Qiskit
  - `k = 16` check bits → `99.00%` theory | **99.60%** empirical Qiskit
  - `k = 24` check bits → `99.90%` theory | **100.00%** empirical Qiskit

---

## 7. Visualizations

### Sample 4-Qubit Quantum Circuit (Alice → Eve → Bob)
![Sample BB84 Circuit](outputs/sample_circuit.png)

### QBER Comparison: Secure vs. Noisy vs. Intercepted Channels
![QBER Comparison](outputs/qber_comparison.png)

### Eavesdropper Detection Probability Curve
![Detection Probability](outputs/detection_probability.png)

### Basis Matching & Measurement Outcome Distribution
![Basis Matching Histogram](outputs/basis_matching_hist.png)

---

## 8. Acknowledgments & Transparency
- **Quantum Computing Theory & References:**
  - Bennett, C. H., & Brassard, G. (1984). *Quantum cryptography: Public key distribution and coin tossing*. Proceedings of IEEE International Conference on Computers, Systems and Signal Processing.
  - Shor, P. W., & Preskill, J. (2000). *Simple proof of security of the BB84 quantum key distribution protocol*. Physical Review Letters, 85(2), 441.
  - [Qiskit Documentation](https://quantum.cloud.ibm.com/docs) and [Qiskit Aer Documentation](https://qiskit.github.io/qiskit-aer/) for `QuantumCircuit`, `AerSimulator`, and `NoiseModel` APIs.
- **AI Assistance Disclosure:** Code scaffolding, visualization formatting, documentation drafting, and automated PowerPoint generation were developed with AI coding assistance, with all Qiskit circuit logic, noise-preservation transpilation (`optimization_level=0`), and simulation outputs independently executed and verified against exact numerical logs in `outputs/results_summary.txt`.
