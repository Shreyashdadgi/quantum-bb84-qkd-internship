"""High-resolution visualizations for the BB84 QKD simulation project.

Generates four publication-quality figures in ``outputs/``:
1. ``sample_circuit.png``       - Sample 4-qubit Alice -> (Eve) -> Bob Qiskit circuits
2. ``qber_comparison.png``      - QBER comparison across secure, noisy, and intercepted channels
3. ``detection_probability.png``- Analytical vs. Qiskit empirical detection probability curve
4. ``basis_matching_hist.png``  - Basis-matching sifting breakdown & outcome agreement chart
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict, List, Optional

import matplotlib
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import numpy as np

# Allow running directly (`python src/visualize.py`) or as a module (`python -m src.visualize`)
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from src.bb84_simulation import (  # noqa: E402
    BB84Result,
    SHOR_PRESKILL_QBER_THRESHOLD,
    build_sample_bb84_circuit,
    format_results_summary,
    run_detection_monte_carlo,
    run_standard_benchmarks,
    theoretical_detection_probability,
)

# Colorblind-safe, high-contrast palette
PALETTE = {
    "secure": "#1B9E77",      # Teal green
    "noisy": "#386CB0",       # Steel blue
    "eve": "#D95F02",         # Burnt orange
    "eve_noisy": "#B2182B",   # Crimson red
    "neutral": "#666666",     # Slate gray
    "accent": "#7570B3",      # Indigo purple
    "gold": "#E6AB02",        # Amber
}


def _configure_matplotlib_style() -> None:
    """Apply clean publication styling to matplotlib figures."""
    plt.rcParams.update(
        {
            "font.size": 10.5,
            "axes.titlesize": 12,
            "axes.titleweight": "bold",
            "axes.labelsize": 10.5,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "figure.facecolor": "white",
            "axes.facecolor": "#FAFAFA",
            "axes.grid": True,
            "grid.alpha": 0.3,
            "grid.linestyle": "--",
        }
    )


def plot_sample_circuit(save_path: Optional[Path] = None) -> plt.Figure:
    """Render a 2-panel sample 4-qubit BB84 circuit diagram (Secure vs. Intercepted)."""
    _configure_matplotlib_style()
    qc_secure = build_sample_bb84_circuit(eve_active=False)
    qc_eve = build_sample_bb84_circuit(eve_active=True)

    fig, axes = plt.subplots(
        2,
        1,
        figsize=(14, 8.6),
        gridspec_kw={"height_ratios": [1.0, 1.25]},
    )

    qc_secure.draw(output="mpl", ax=axes[0], fold=-1, plot_barriers=True)
    axes[0].set_title(
        "A. Secure Quantum Channel: Alice -> Bob  "
        "[Qubits encode (0,Z), (1,Z), (0,X), (1,X); Bob measures (Z, Z, X, Z)]",
        pad=10,
        fontsize=11.5,
        fontweight="bold",
        color="#1A365D",
    )

    qc_eve.draw(output="mpl", ax=axes[1], fold=-1, plot_barriers=True)
    axes[1].set_title(
        "B. Intercepted Channel (Eve Attack): Alice -> Eve Intercept-Resend -> Bob  "
        "[Eve measures in (Z, X, Z, X) and re-encodes, disturbing mismatched states]",
        pad=10,
        fontsize=11.5,
        fontweight="bold",
        color="#7B2CBF",
    )

    fig.suptitle(
        "BB84 Quantum Key Distribution — Sample 4-Qubit Qiskit Circuit",
        fontsize=14,
        fontweight="bold",
        y=0.98,
    )
    fig.tight_layout(rect=[0, 0.01, 1, 0.95])

    if save_path is not None:
        save_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(save_path, dpi=300, bbox_inches="tight")
    return fig


def plot_qber_comparison(
    benchmarks: Dict[str, BB84Result],
    save_path: Optional[Path] = None,
) -> plt.Figure:
    """Plot QBER comparison across secure, noisy, and intercepted channels."""
    _configure_matplotlib_style()

    order = ["secure_ideal", "secure_noisy", "intercepted_ideal", "intercepted_noisy"]
    labels = [
        "Secure Channel\n(Ideal, No Eve)",
        "Noisy Channel\n(3% Depol + 1% Readout)",
        "Intercepted Channel\n(Eve, Noiseless)",
        "Noisy + Intercepted\n(Eve + Channel Noise)",
    ]
    checked_qbers = [benchmarks[k].checked_qber * 100.0 for k in order]
    sifted_qbers = [benchmarks[k].sifted_qber * 100.0 for k in order]
    colors_primary = [
        PALETTE["secure"],
        PALETTE["noisy"],
        PALETTE["eve"],
        PALETTE["eve_noisy"],
    ]

    x = np.arange(len(order))
    width = 0.34

    fig, ax = plt.subplots(figsize=(11.5, 6.2))
    bars_checked = ax.bar(
        x - width / 2,
        checked_qbers,
        width=width,
        color=colors_primary,
        edgecolor="#222222",
        linewidth=0.8,
        label="Checked Sample QBER (Public Check Bits)",
        zorder=3,
    )
    bars_sifted = ax.bar(
        x + width / 2,
        sifted_qbers,
        width=width,
        color=colors_primary,
        alpha=0.45,
        edgecolor="#222222",
        linewidth=0.8,
        hatch="//",
        label="Full Sifted Key QBER (All Matched Bases)",
        zorder=3,
    )

    # Reference thresholds
    ax.axhline(
        SHOR_PRESKILL_QBER_THRESHOLD * 100.0,
        color="#C0392B",
        linestyle="--",
        linewidth=1.6,
        zorder=2,
        label=f"Shor-Preskill Abort Threshold ({SHOR_PRESKILL_QBER_THRESHOLD:.0%})",
    )
    ax.axhline(
        25.0,
        color="#7F8C8D",
        linestyle=":",
        linewidth=1.6,
        zorder=2,
        label="Theoretical Intercept-Resend QBER (25.0%)",
    )

    # Annotate bar values and protocol decisions
    for bar, val in zip(bars_checked, checked_qbers):
        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            val + 0.65,
            f"{val:.2f}%",
            ha="center",
            va="bottom",
            fontsize=9.5,
            fontweight="bold",
            color="#111111",
            bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.85),
            zorder=4,
        )
    for bar, val in zip(bars_sifted, sifted_qbers):
        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            val + 0.65,
            f"{val:.2f}%",
            ha="center",
            va="bottom",
            fontsize=9.0,
            color="#333333",
            bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.85),
            zorder=4,
        )

    for idx, key in enumerate(order):
        res = benchmarks[key]
        badge_text = "ABORT" if res.eve_detected else "SECURE"
        badge_color = "#B2182B" if res.eve_detected else "#1B9E77"
        top_y = max(checked_qbers[idx], sifted_qbers[idx]) + 3.6
        ax.text(
            x[idx],
            top_y,
            badge_text,
            ha="center",
            va="bottom",
            fontsize=9.0,
            fontweight="bold",
            color="white",
            bbox=dict(boxstyle="round,pad=0.25", facecolor=badge_color, edgecolor="none"),
            zorder=5,
        )

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=10)
    ax.set_ylabel("Quantum Bit Error Rate — QBER (%)")
    ax.set_ylim(0, max(max(checked_qbers), max(sifted_qbers), 28) + 9.0)
    ax.set_title(
        f"BB84 QBER Comparison: Secure vs. Intercepted Channels (N = {benchmarks['secure_ideal'].config.n_qubits} Qubits)",
        pad=14,
    )
    legend_handles = [
        Line2D([0], [0], color="#C0392B", linestyle="--", lw=1.6, label=f"Shor-Preskill Abort Threshold ({SHOR_PRESKILL_QBER_THRESHOLD:.0%})"),
        Line2D([0], [0], color="#7F8C8D", linestyle=":", lw=1.6, label="Theoretical Intercept-Resend QBER (25.0%)"),
        Patch(facecolor="#555555", edgecolor="#222222", label="Checked Sample QBER (Public Check Bits)"),
        Patch(facecolor="#999999", edgecolor="#222222", hatch="//", alpha=0.6, label="Full Sifted Key QBER (All Matched Bases)"),
    ]
    ax.legend(handles=legend_handles, loc="upper left", frameon=True, facecolor="white", framealpha=0.95)
    fig.tight_layout()

    if save_path is not None:
        save_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(save_path, dpi=300, bbox_inches="tight")
    return fig


def plot_detection_probability(
    monte_carlo: Dict[str, np.ndarray],
    save_path: Optional[Path] = None,
) -> plt.Figure:
    """Plot theoretical P = 1 - (3/4)^k vs. empirical Qiskit detection probabilities."""
    _configure_matplotlib_style()

    k_dense = np.linspace(1, 30, 300)
    p_dense = theoretical_detection_probability(k_dense) * 100.0

    k_pts = monte_carlo["k"]
    p_emp = monte_carlo["empirical"] * 100.0
    pool_qber = float(monte_carlo["pool_sifted_qber"][0]) * 100.0

    fig, ax = plt.subplots(figsize=(10.5, 6.0))
    ax.plot(
        k_dense,
        p_dense,
        color=PALETTE["noisy"],
        linewidth=2.5,
        label=r"Analytical Curve: $P_{\mathrm{detect}}(k) = 1 - (3/4)^k$",
        zorder=3,
    )
    ax.scatter(
        k_pts,
        p_emp,
        color=PALETTE["eve"],
        edgecolor="#111111",
        s=70,
        zorder=4,
        label=f"Qiskit AerSimulator Monte Carlo (1,000 trials/pt, Pool QBER = {pool_qber:.2f}%)",
    )

    ax.axhline(
        99.0,
        color=PALETTE["secure"],
        linestyle="--",
        linewidth=1.5,
        label="99.0% Detection Confidence Target (k >= 16 bits)",
        zorder=2,
    )

    # Annotate key checkpoints
    milestones = [
        (4, "k=4: 68.4%", (12, -18)),
        (10, "k=10: 94.4%", (10, -20)),
        (16, "k=16: 99.0%", (-62, -22)),
        (24, "k=24: 99.9%", (-65, -22)),
    ]
    for k_m, txt, offset in milestones:
        y_m = float(theoretical_detection_probability([k_m])[0]) * 100.0
        ax.annotate(
            txt,
            xy=(k_m, y_m),
            xytext=offset,
            textcoords="offset points",
            fontsize=9.5,
            fontweight="bold",
            color="#222222",
            arrowprops=dict(arrowstyle="->", color="#555555", lw=1.0),
            bbox=dict(boxstyle="round,pad=0.25", facecolor="#FFF8E7", edgecolor="#CCCCCC"),
        )

    ax.set_xlabel("Number of Publicly Checked Sifted Bits (k)")
    ax.set_ylabel("Eavesdropper Detection Probability (%)")
    ax.set_xlim(0.5, 31)
    ax.set_ylim(20, 104)
    ax.set_title("Statistical Eavesdropper Detection Probability vs. Check-Bit Sample Size", pad=14)
    ax.legend(loc="lower right", frameon=True, facecolor="white", framealpha=0.95)
    fig.tight_layout()

    if save_path is not None:
        save_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(save_path, dpi=300, bbox_inches="tight")
    return fig


def plot_basis_matching_hist(
    benchmarks: Dict[str, BB84Result],
    save_path: Optional[Path] = None,
) -> plt.Figure:
    """Plot basis-matching sifting breakdown and measurement outcome agreement."""
    _configure_matplotlib_style()

    secure_res = benchmarks["secure_ideal"]
    noisy_res = benchmarks["secure_noisy"]
    eve_res = benchmarks["intercepted_ideal"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.6))

    # Panel A: Basis pair distribution (from secure run, identical bases RNG)
    pair_labels = list(secure_res.basis_pair_counts.keys())
    pair_counts = list(secure_res.basis_pair_counts.values())
    total_n = secure_res.config.n_qubits
    pair_colors = [
        PALETTE["secure"],
        PALETTE["secure"],
        "#B0B8C1",
        "#B0B8C1",
    ]
    bars1 = ax1.bar(
        pair_labels,
        pair_counts,
        color=pair_colors,
        edgecolor="#222222",
        linewidth=0.8,
        width=0.58,
        zorder=3,
    )
    ax1.axhline(
        total_n * 0.25,
        color="#333333",
        linestyle="--",
        linewidth=1.3,
        label="Expected 25% per Basis Pair",
        zorder=2,
    )
    for bar, cnt in zip(bars1, pair_counts):
        ax1.text(
            bar.get_x() + bar.get_width() / 2.0,
            cnt + total_n * 0.01,
            f"{cnt}\n({cnt / total_n:.1%})",
            ha="center",
            va="bottom",
            fontsize=9.5,
            fontweight="bold",
        )
    ax1.set_ylabel("Number of Transmitted Qubits")
    ax1.set_ylim(0, max(pair_counts) * 1.34)
    ax1.set_title(
        f"A. Basis Matching & Key Sifting (N = {total_n})\n"
        f"Kept = {secure_res.n_sifted} ({secure_res.basis_match_rate:.1%}) | "
        f"Discarded = {total_n - secure_res.n_sifted} ({1.0 - secure_res.basis_match_rate:.1%})",
        pad=10,
    )
    ax1.tick_params(axis="x", labelsize=9.5)
    ax1.legend(loc="upper right", frameon=True, facecolor="white", framealpha=0.95)

    # Panel B: Measurement Outcome Agreement vs Bit Errors
    categories = [
        "Secure\n(Matched)",
        "Noisy\n(Matched)",
        "Eve Attack\n(Matched)",
        "Mismatched\n(Discarded)",
    ]
    error_rates = [
        secure_res.sifted_qber * 100.0,
        noisy_res.sifted_qber * 100.0,
        eve_res.sifted_qber * 100.0,
        secure_res.mismatched_error_rate * 100.0,
    ]
    agree_rates = [100.0 - err for err in error_rates]
    x2 = np.arange(len(categories))

    b_agree = ax2.bar(
        x2,
        agree_rates,
        width=0.55,
        color=PALETTE["secure"],
        edgecolor="#222222",
        linewidth=0.8,
        label="Bit Agreement (%)",
        zorder=3,
    )
    b_err = ax2.bar(
        x2,
        error_rates,
        bottom=agree_rates,
        width=0.55,
        color=PALETTE["eve"],
        edgecolor="#222222",
        linewidth=0.8,
        label="Bit Error / Disturbance (%)",
        zorder=3,
    )

    for idx in range(len(categories)):
        ax2.text(
            x2[idx],
            agree_rates[idx] / 2.0,
            f"{agree_rates[idx]:.1f}%\nMatch",
            ha="center",
            va="center",
            fontsize=9.2,
            fontweight="bold",
            color="white",
        )
        if error_rates[idx] >= 6.0:
            ax2.text(
                x2[idx],
                agree_rates[idx] + error_rates[idx] / 2.0,
                f"{error_rates[idx]:.1f}%\nErr",
                ha="center",
                va="center",
                fontsize=9.0,
                fontweight="bold",
                color="white",
            )
        elif error_rates[idx] > 0.0:
            ax2.text(
                x2[idx],
                102.0,
                f"{error_rates[idx]:.2f}% Err",
                ha="center",
                va="bottom",
                fontsize=8.8,
                fontweight="bold",
                color="#B2182B",
            )
        else:
            ax2.text(
                x2[idx],
                102.0,
                "0.00% Err",
                ha="center",
                va="bottom",
                fontsize=8.8,
                fontweight="bold",
                color="#1B9E77",
            )

    ax2.set_xticks(x2)
    ax2.set_xticklabels(categories, fontsize=9.5)
    ax2.set_ylabel("Measurement Outcome Share (%)")
    ax2.set_ylim(0, 124)
    ax2.set_title("B. Bob vs. Alice Measurement Outcome Distribution", pad=10)
    ax2.legend(loc="upper center", ncol=2, frameon=True, facecolor="white", framealpha=0.95)

    fig.suptitle(
        "BB84 Basis Reconciliation and Quantum Measurement Statistics",
        fontsize=13.5,
        fontweight="bold",
        y=0.99,
    )
    fig.tight_layout(rect=[0, 0.0, 1, 0.94])

    if save_path is not None:
        save_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(save_path, dpi=300, bbox_inches="tight")
    return fig


def generate_all_visualizations(
    output_dir: Optional[Path] = None,
    n_qubits: int = 1000,
    seed: int = 42,
) -> Dict[str, object]:
    """Run simulations and export all four visualizations plus results_summary.txt."""
    out = output_dir or (_PROJECT_ROOT / "outputs")
    out.mkdir(parents=True, exist_ok=True)

    benchmarks = run_standard_benchmarks(n_qubits=n_qubits, seed=seed)
    k_values = [1, 2, 4, 6, 8, 10, 12, 16, 20, 24, 30]
    monte_carlo = run_detection_monte_carlo(
        k_values=k_values,
        n_pool_qubits=4000,
        n_trials=1000,
        seed=123,
    )

    summary_text = format_results_summary(benchmarks, monte_carlo)
    (out / "results_summary.txt").write_text(summary_text, encoding="utf-8")

    fig_circ = plot_sample_circuit(out / "sample_circuit.png")
    fig_qber = plot_qber_comparison(benchmarks, out / "qber_comparison.png")
    fig_det = plot_detection_probability(monte_carlo, out / "detection_probability.png")
    fig_hist = plot_basis_matching_hist(benchmarks, out / "basis_matching_hist.png")

    plt.close(fig_circ)
    plt.close(fig_qber)
    plt.close(fig_det)
    plt.close(fig_hist)

    return {
        "benchmarks": benchmarks,
        "monte_carlo": monte_carlo,
        "summary_text": summary_text,
        "output_dir": out,
    }


if __name__ == "__main__":
    matplotlib.use("Agg")
    artifacts = generate_all_visualizations()
    print(artifacts["summary_text"])
    print("\nGenerated visualization artifacts in:", artifacts["output_dir"])
    for fname in (
        "results_summary.txt",
        "sample_circuit.png",
        "qber_comparison.png",
        "detection_probability.png",
        "basis_matching_hist.png",
    ):
        fpath = Path(artifacts["output_dir"]) / fname
        print(f"  - {fname} ({fpath.stat().st_size:,} bytes)")
