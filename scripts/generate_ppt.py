"""Automated PowerPoint generator for the BB84 QKD Internship Presentation.

Generates ``outputs/BB84_QKD_Presentation.pptx`` covering all 12 required
internship sections and embedding all four generated charts from ``outputs/``
with exact aspect-ratio preservation and exact verified simulation metrics.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import List, Optional, Tuple

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

# Widescreen 16:9 layout dimensions
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)

# Clean Quantum Slate & Teal color theme
DARK_NAVY = RGBColor(15, 23, 42)       # #0F172A
SLATE_BLUE = RGBColor(30, 58, 95)      # #1E3A5F
TEAL_ACCENT = RGBColor(16, 185, 129)   # #10B981
CYAN_ACCENT = RGBColor(56, 189, 248)   # #38BDF8
CRIMSON = RGBColor(185, 28, 28)        # #B91C1C
AMBER = RGBColor(217, 119, 6)          # #D97706
BG_LIGHT = RGBColor(248, 250, 252)     # #F8FAFC
CARD_BG = RGBColor(255, 255, 255)      # #FFFFFF
CARD_BORDER = RGBColor(203, 213, 225)  # #CBD5E1
TEXT_DARK = RGBColor(30, 41, 59)       # #1E293B
TEXT_MUTED = RGBColor(100, 116, 139)   # #64748B
CODE_BG = RGBColor(24, 33, 47)         # #18212F
CODE_TEXT = RGBColor(226, 232, 240)    # #E2E8F0

FONT_MAIN = "Calibri"
FONT_CODE = "Consolas"
TOTAL_SLIDES = 13


def _set_bg(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def _add_rect(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    fill_color: RGBColor,
    border_color: Optional[RGBColor] = None,
    border_pt: float = 1.0,
    rounded: bool = False,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if border_color is not None:
        shape.line.color.rgb = border_color
        shape.line.width = Pt(border_pt)
    else:
        shape.line.fill.background()
    if rounded and hasattr(shape, "adjustments") and len(shape.adjustments) > 0:
        shape.adjustments[0] = 0.04
    return shape


def _add_header_and_footer(
    slide,
    section_tag: str,
    title: str,
    slide_num: int,
) -> None:
    _set_bg(slide, BG_LIGHT)
    # Top navy header bar
    _add_rect(slide, 0, 0, 13.333, 0.92, DARK_NAVY)
    _add_rect(slide, 0, 0.92, 13.333, 0.05, TEAL_ACCENT)

    # Section tag pill + Title
    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.12), Inches(12.2), Inches(0.72))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p_tag = tf.paragraphs[0]
    r_tag = p_tag.add_run()
    r_tag.text = section_tag.upper()
    r_tag.font.name = FONT_MAIN
    r_tag.font.size = Pt(10.5)
    r_tag.font.bold = True
    r_tag.font.color.rgb = CYAN_ACCENT

    p_title = tf.add_paragraph()
    r_title = p_title.add_run()
    r_title.text = title
    r_title.font.name = FONT_MAIN
    r_title.font.size = Pt(22)
    r_title.font.bold = True
    r_title.font.color.rgb = RGBColor(255, 255, 255)

    # Subtle footer
    ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.12), Inches(10.0), Inches(0.28))
    ft_tf = ft.text_frame
    ft_p = ft_tf.paragraphs[0]
    ft_r = ft_p.add_run()
    ft_r.text = "BB84 Quantum Key Distribution (QKD) Simulation  |  Python + Qiskit 2.6.3 + AerSimulator"
    ft_r.font.name = FONT_MAIN
    ft_r.font.size = Pt(9.5)
    ft_r.font.color.rgb = TEXT_MUTED

    num_tb = slide.shapes.add_textbox(Inches(11.4), Inches(7.12), Inches(1.4), Inches(0.28))
    num_p = num_tb.text_frame.paragraphs[0]
    num_p.alignment = PP_ALIGN.RIGHT
    num_r = num_p.add_run()
    num_r.text = f"Slide {slide_num} / {TOTAL_SLIDES}"
    num_r.font.name = FONT_MAIN
    num_r.font.size = Pt(9.5)
    num_r.font.bold = True
    num_r.font.color.rgb = TEXT_MUTED


def _add_bullets(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    items: List[Tuple[str, str]],
    font_size: int = 13,
    space_after: int = 8,
) -> None:
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)

    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.15
        if lead:
            r1 = p.add_run()
            r1.text = f"• {lead}: "
            r1.font.name = FONT_MAIN
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = DARK_NAVY
            r2 = p.add_run()
            r2.text = body
            r2.font.name = FONT_MAIN
            r2.font.size = Pt(font_size)
            r2.font.color.rgb = TEXT_DARK
        else:
            r1 = p.add_run()
            r1.text = f"• {body}"
            r1.font.name = FONT_MAIN
            r1.font.size = Pt(font_size)
            r1.font.color.rgb = TEXT_DARK


def _add_card_title(slide, left: float, top: float, width: float, title: str, accent: RGBColor = SLATE_BLUE) -> None:
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(0.35))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = 0
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = title
    r.font.name = FONT_MAIN
    r.font.size = Pt(14.5)
    r.font.bold = True
    r.font.color.rgb = accent


def _add_image_fit(
    slide,
    image_path: Path,
    box_left: float,
    box_top: float,
    box_width: float,
    box_height: float,
) -> None:
    """Place an image centered within a bounding box while preserving aspect ratio."""
    with Image.open(image_path) as img:
        w_px, h_px = img.size
    img_aspect = w_px / h_px
    box_aspect = box_width / box_height

    if img_aspect > box_aspect:
        draw_w = box_width
        draw_h = box_width / img_aspect
    else:
        draw_h = box_height
        draw_w = box_height * img_aspect

    draw_left = box_left + (box_width - draw_w) / 2.0
    draw_top = box_top + (box_height - draw_h) / 2.0
    slide.shapes.add_picture(str(image_path), Inches(draw_left), Inches(draw_top), Inches(draw_w), Inches(draw_h))


def _style_table_cell(cell, text: str, font_size: int = 11, bold: bool = False, color: RGBColor = TEXT_DARK, bg: Optional[RGBColor] = None, align=PP_ALIGN.LEFT) -> None:
    if bg is not None:
        cell.fill.solid()
        cell.fill.fore_color.rgb = bg
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf = cell.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.08)
    tf.margin_right = Inches(0.08)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = FONT_MAIN
    r.font.size = Pt(font_size)
    r.font.bold = bold
    r.font.color.rgb = color


def build_presentation(output_path: Path, outputs_dir: Path) -> None:
    """Build the 13-slide BB84 QKD presentation covering all 12 required sections."""
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank_layout = prs.slide_layouts[6]

    # ------------------------------------------------------------------
    # Slide 1: Section 1 - Project Title
    # ------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank_layout)
    _set_bg(s1, DARK_NAVY)
    _add_rect(s1, 0, 0, 0.22, 7.5, TEAL_ACCENT)
    _add_rect(s1, 0.22, 0, 0.07, 7.5, CYAN_ACCENT)

    badge = _add_rect(s1, 0.9, 1.15, 4.3, 0.44, SLATE_BLUE, CYAN_ACCENT, 1.2, rounded=True)
    badge.text_frame.paragraphs[0].text = "QUANTUM COMPUTING VIRTUAL INTERNSHIP"
    badge.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    badge.text_frame.paragraphs[0].runs[0].font.name = FONT_MAIN
    badge.text_frame.paragraphs[0].runs[0].font.size = Pt(11.5)
    badge.text_frame.paragraphs[0].runs[0].font.bold = True
    badge.text_frame.paragraphs[0].runs[0].font.color.rgb = CYAN_ACCENT

    t_box = s1.shapes.add_textbox(Inches(0.9), Inches(1.85), Inches(11.4), Inches(2.2))
    t_tf = t_box.text_frame
    t_tf.word_wrap = True
    p1 = t_tf.paragraphs[0]
    r1 = p1.add_run()
    r1.text = "BB84 Quantum Key Distribution (QKD)\nProtocol Simulation with Eavesdropper Detection"
    r1.font.name = FONT_MAIN
    r1.font.size = Pt(36)
    r1.font.bold = True
    r1.font.color.rgb = RGBColor(255, 255, 255)

    p2 = t_tf.add_paragraph()
    p2.space_before = Pt(14)
    r2 = p2.add_run()
    r2.text = "End-to-End Quantum Circuit Simulation, Channel Noise Modeling & Statistical Proof of Intrusion Detection"
    r2.font.name = FONT_MAIN
    r2.font.size = Pt(17)
    r2.font.color.rgb = RGBColor(203, 213, 225)

    # Bottom summary pills
    cards_s1 = [
        ("Project Level", "Intermediate / Independent"),
        ("Quantum Framework", "Qiskit 2.6.3 + AerSimulator 0.18.4"),
        ("Verified Detection", "23.67%–28.98% QBER vs 0.00% Secure"),
        ("Statistical Confidence", "99.60% at k=16 Check Bits"),
    ]
    for i, (k_lbl, v_lbl) in enumerate(cards_s1):
        cx = 0.9 + i * 2.95
        _add_rect(s1, cx, 5.1, 2.75, 1.15, RGBColor(30, 41, 59), TEAL_ACCENT, 1.0, rounded=True)
        tb = s1.shapes.add_textbox(Inches(cx + 0.15), Inches(5.24), Inches(2.45), Inches(0.9))
        tf = tb.text_frame
        tf.word_wrap = True
        pa = tf.paragraphs[0]
        ra = pa.add_run()
        ra.text = k_lbl.upper()
        ra.font.name = FONT_MAIN
        ra.font.size = Pt(9.5)
        ra.font.bold = True
        ra.font.color.rgb = CYAN_ACCENT
        pb = tf.add_paragraph()
        pb.space_before = Pt(4)
        rb = pb.add_run()
        rb.text = v_lbl
        rb.font.name = FONT_MAIN
        rb.font.size = Pt(13)
        rb.font.bold = True
        rb.font.color.rgb = RGBColor(255, 255, 255)

    # ------------------------------------------------------------------
    # Slide 2: Section 2 - Project Level
    # ------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank_layout)
    _add_header_and_footer(s2, "Section 2 — Classification & Scope", "Project Level: Intermediate / Independent Project", 2)

    _add_rect(s2, 0.55, 1.22, 5.9, 5.65, CARD_BG, CARD_BORDER, 1.0, rounded=True)
    _add_card_title(s2, 0.8, 1.4, 5.4, "Why Intermediate / Independent Rigor?", SLATE_BLUE)
    _add_bullets(
        s2, 0.78, 1.85, 5.45, 4.8,
        [
            ("Protocol-Scale Simulation", "Simulates full 1,000-qubit BB84 sessions and 4,000-qubit Monte Carlo ensembles rather than isolated single-gate toys."),
            ("Dynamic Mid-Circuit Collapse", "Models Eve's intercept-resend attack inside Qiskit circuits via basis rotation, mid-circuit measurement, and state re-encoding."),
            ("Realistic Quantum Noise", "Integrates Aer NoiseModel (3.0% depolarizing + 1.0% readout) and contrasts hardware noise against active eavesdropping."),
            ("Information-Theoretic Bound", "Applies the 11% Shor-Preskill threshold and random check-bit sacrifice to automate abort vs. key establishment decisions."),
        ],
        font_size=13,
        space_after=10,
    )

    _add_rect(s2, 6.75, 1.22, 6.03, 5.65, CARD_BG, CARD_BORDER, 1.0, rounded=True)
    _add_card_title(s2, 7.0, 1.4, 5.5, "Prerequisites & Independent Deliverables", TEAL_ACCENT)
    _add_bullets(
        s2, 6.98, 1.85, 5.55, 4.8,
        [
            ("Quantum Prerequisites", "Superposition, Hadamard & Pauli-X gates, conjugate Z/X basis measurement, and the No-Cloning Theorem."),
            ("Modular Python Architecture", "Cleanly separated simulation engine (src/bb84_simulation.py) and 300-DPI visualizer (src/visualize.py)."),
            ("Self-Contained Notebook", "Colab-ready Jupyter notebook executed end-to-end with saved cell outputs and inline plots."),
            ("Automated Reporting", "Reproducible results_summary.txt metrics, automated python-pptx presentation, and complete GitHub documentation."),
        ],
        font_size=13,
        space_after=10,
    )

    # ------------------------------------------------------------------
    # Slide 3: Section 3 - Problem Statement
    # ------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank_layout)
    _add_header_and_footer(s3, "Section 3 — Motivation", "Problem Statement: Securing Key Exchange in the Quantum Era", 3)

    cards_s3 = [
        ("1. Threat to Classical Crypto", CRIMSON,
         "RSA, Diffie-Hellman, and ECC rely on integer factorization and discrete logarithms — problems Shor's algorithm solves exponentially faster on future fault-tolerant quantum computers."),
        ("2. Harvest Now, Decrypt Later", AMBER,
         "Adversaries can intercept and archive encrypted classical communications today and decrypt sensitive data retroactively once large-scale QPUs arrive."),
        ("3. Invisible Classical Wiretapping", SLATE_BLUE,
         "Passive tapping on classical networks leaves no physical disturbance at the receiver, making silent surveillance impossible to detect physically."),
    ]
    for idx, (ctitle, ccolor, cdesc) in enumerate(cards_s3):
        cx = 0.55 + idx * 4.15
        _add_rect(s3, cx, 1.25, 3.92, 2.75, CARD_BG, CARD_BORDER, 1.0, rounded=True)
        _add_rect(s3, cx, 1.25, 3.92, 0.08, ccolor)
        _add_card_title(s3, cx + 0.2, 1.45, 3.5, ctitle, ccolor)
        tb = s3.shapes.add_textbox(Inches(cx + 0.2), Inches(1.9), Inches(3.52), Inches(1.95))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.line_spacing = 1.2
        r = p.add_run()
        r.text = cdesc
        r.font.name = FONT_MAIN
        r.font.size = Pt(12.5)
        r.font.color.rgb = TEXT_DARK

    _add_rect(s3, 0.55, 4.28, 12.23, 2.55, CARD_BG, TEAL_ACCENT, 1.4, rounded=True)
    _add_card_title(s3, 0.8, 4.45, 11.7, "Core Project Problem & Research Question", TEAL_ACCENT)
    _add_bullets(
        s3, 0.8, 4.9, 11.7, 1.8,
        [
            ("Problem Goal", "Design and simulate a quantum-mechanical key distribution protocol (BB84) where security relies on physics rather than computational hardness."),
            ("Verification Objective", "Quantify the exact Quantum Bit Error Rate (QBER) under secure, noisy, and Eve-intercepted channels, and statistically prove how few check bits are needed to detect eavesdropping with >99% certainty."),
        ],
        font_size=13.5,
        space_after=8,
    )

    # ------------------------------------------------------------------
    # Slide 4: Section 4 - Project Overview
    # ------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank_layout)
    _add_header_and_footer(s4, "Section 4 — System Architecture", "Project Overview: End-to-End BB84 Simulation Pipeline", 4)

    # 5-stage horizontal pipeline diagram
    stages = [
        ("1. Prepare", "Alice generates N random bits & Z/X bases; encodes |0>,|1>,|+>,|->"),
        ("2. Transmit", "Qubits traverse quantum channel (ideal, noisy, or Eve intercept-resend)"),
        ("3. Measure", "Bob measures in random Z/X bases; collapses quantum states"),
        ("4. Sift Key", "Alice & Bob keep ~50% matched-basis bits (490 / 1,000)"),
        ("5. QBER Check", "Compare k=245 check bits; abort if QBER > threshold (11% noisy)"),
    ]
    for idx, (st_title, st_desc) in enumerate(stages):
        sx = 0.55 + idx * 2.5
        _add_rect(s4, sx, 1.25, 2.28, 1.68, DARK_NAVY if idx in (0, 4) else SLATE_BLUE, CYAN_ACCENT, 1.0, rounded=True)
        tb = s4.shapes.add_textbox(Inches(sx + 0.14), Inches(1.38), Inches(2.0), Inches(1.42))
        tf = tb.text_frame
        tf.word_wrap = True
        p0 = tf.paragraphs[0]
        r0 = p0.add_run()
        r0.text = st_title
        r0.font.name = FONT_MAIN
        r0.font.size = Pt(13.5)
        r0.font.bold = True
        r0.font.color.rgb = TEAL_ACCENT
        p1 = tf.add_paragraph()
        p1.space_before = Pt(6)
        r1 = p1.add_run()
        r1.text = st_desc
        r1.font.name = FONT_MAIN
        r1.font.size = Pt(11)
        r1.font.color.rgb = RGBColor(241, 245, 249)

    _add_rect(s4, 0.55, 3.2, 12.23, 3.65, CARD_BG, CARD_BORDER, 1.0, rounded=True)
    _add_card_title(s4, 0.8, 3.38, 11.7, "Four Benchmarked Experimental Scenarios (N = 1,000 Qubits, Seed = 42)", SLATE_BLUE)
    _add_bullets(
        s4, 0.8, 3.82, 11.7, 2.9,
        [
            ("Scenario 1 — Secure Ideal Channel", "No Eve, no noise -> 0.00% Checked QBER, 0.00% Full Sifted QBER, 245-bit clean secret key established."),
            ("Scenario 2 — Intercepted Ideal Channel", "Eve performs intercept-resend on all qubits -> 23.67% Checked QBER (25.92% Sifted), COMPROMISED - ABORT."),
            ("Scenario 3 — Realistic Noisy Channel", "3.0% depolarizing + 1.0% readout error, no Eve -> 6.12% Checked QBER (4.90% Sifted) < 11.00% limit -> SECURE."),
            ("Scenario 4 — Noisy + Intercepted Channel", "3.0% depolarizing + 1.0% readout + Eve -> 28.98% Checked QBER (27.76% Sifted) >> 11.00% limit -> ABORT."),
            ("Statistical Proof Suite", "4,000-qubit intercepted pool (1,981 sifted bits, 26.10% QBER) sampled 1,000x per k verifies P(detect) = 1 - (3/4)^k."),
        ],
        font_size=12.8,
        space_after=7,
    )

    # ------------------------------------------------------------------
    # Slide 5: Section 5 - Quantum Computing Concepts Used
    # ------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank_layout)
    _add_header_and_footer(s5, "Section 5 — Theoretical Foundations", "Quantum Computing Concepts Powering BB84", 5)

    concepts = [
        ("Qubits & Conjugate Bases", SLATE_BLUE,
         "Bits 0 and 1 are encoded into non-orthogonal states: Computational Z basis {|0>, |1>} and Diagonal X basis {|+>, |->} where <0|+> = 1/sqrt(2)."),
        ("Pauli-X & Hadamard Gates", TEAL_ACCENT,
         "Pauli-X flips |0> <-> |1> to encode bit=1. Hadamard H creates superposition (|+>, |->) and converts between Z and X measurement bases."),
        ("No-Cloning Theorem", CRIMSON,
         "Quantum mechanics forbids creating an exact copy of an unknown non-orthogonal quantum state. Eve cannot clone the photon and forward an untouched copy."),
        ("Measurement Collapse", AMBER,
         "Measuring in the wrong basis collapses superposition randomly (50% 0 / 50% 1), erasing Alice's original state and introducing detectable errors."),
        ("QBER & 25% Attack Signature", SLATE_BLUE,
         "Eve guesses the wrong basis 50% of the time; on those qubits Bob errs 50% of the time -> analytical QBER = 0.5 x 0.5 = 25.0%."),
        ("Noise & Shor-Preskill Bound", TEAL_ACCENT,
         "Channel depolarizing & readout errors raise baseline QBER slightly (~4.9–6.1%), safely below the 11% Shor-Preskill threshold for key distillation."),
    ]
    for idx, (ct, cc, cd) in enumerate(concepts):
        col = idx % 3
        row = idx // 3
        cx = 0.55 + col * 4.15
        cy = 1.25 + row * 2.85
        _add_rect(s5, cx, cy, 3.92, 2.6, CARD_BG, CARD_BORDER, 1.0, rounded=True)
        _add_rect(s5, cx, cy, 3.92, 0.08, cc)
        _add_card_title(s5, cx + 0.2, cy + 0.2, 3.5, ct, cc)
        tb = s5.shapes.add_textbox(Inches(cx + 0.2), Inches(cy + 0.65), Inches(3.52), Inches(1.8))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.line_spacing = 1.18
        r = p.add_run()
        r.text = cd
        r.font.name = FONT_MAIN
        r.font.size = Pt(12)
        r.font.color.rgb = TEXT_DARK

    # ------------------------------------------------------------------
    # Slide 6: Section 6 - Tools and Technologies
    # ------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank_layout)
    _add_header_and_footer(s6, "Section 6 — Software Stack", "Tools and Technologies Used (Pinned Environment)", 6)

    rows_data = [
        ("Tool / Package", "Version", "Purpose & Usage in Project"),
        ("Python", "3.11.18", "Core runtime via uv virtual environment (.venv) and modular src/ package"),
        ("Qiskit", "2.6.3", "QuantumCircuit, QuantumRegister, ClassicalRegister, transpile, mpl circuit drawer"),
        ("Qiskit Aer", "0.18.4", "AerSimulator backend, depolarizing_error, ReadoutError, and NoiseModel"),
        ("NumPy", "2.4.6", "Reproducible Generator PRNG (seed=42/123), vectorized sifting & Monte Carlo trials"),
        ("Matplotlib", "3.11.2", "High-resolution 300-DPI charts for QBER, detection curves, and basis histograms"),
        ("pylatexenc", "2.11", "LaTeX gate label rendering inside Qiskit's matplotlib circuit visualizer"),
        ("Jupyter", "1.1.1", "Self-contained Colab-ready notebook executed in-place with nbconvert"),
        ("python-pptx", "1.0.2", "Automated slide-deck generation embedding real charts and verified metrics"),
    ]
    tbl_shape = s6.shapes.add_table(len(rows_data), 3, Inches(0.55), Inches(1.25), Inches(12.23), Inches(5.55))
    table = tbl_shape.table
    table.columns[0].width = Inches(2.2)
    table.columns[1].width = Inches(1.5)
    table.columns[2].width = Inches(8.53)

    for r_idx, row_vals in enumerate(rows_data):
        is_hdr = r_idx == 0
        bg_c = DARK_NAVY if is_hdr else (CARD_BG if r_idx % 2 == 1 else RGBColor(241, 245, 249))
        fg_c = RGBColor(255, 255, 255) if is_hdr else TEXT_DARK
        for c_idx, val in enumerate(row_vals):
            align = PP_ALIGN.CENTER if c_idx == 1 else PP_ALIGN.LEFT
            _style_table_cell(
                table.cell(r_idx, c_idx),
                val,
                font_size=12 if not is_hdr else 12.5,
                bold=is_hdr or (c_idx == 0),
                color=fg_c,
                bg=bg_c,
                align=align,
            )

    # ------------------------------------------------------------------
    # Slide 7: Section 7 - Methodology / Implementation
    # ------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank_layout)
    _add_header_and_footer(s7, "Section 7 — Protocol Implementation", "Methodology: Quantum Circuit Workflow (Alice → Eve → Bob)", 7)

    _add_rect(s7, 0.55, 1.22, 4.75, 5.65, CARD_BG, CARD_BORDER, 1.0, rounded=True)
    _add_card_title(s7, 0.78, 1.4, 4.3, "Protocol Execution Steps", SLATE_BLUE)
    _add_bullets(
        s7, 0.76, 1.82, 4.35, 4.9,
        [
            ("1. State Encoding", "Alice applies X (bit=1) then H (basis=X) to prepare |0>, |1>, |+>, or |->."),
            ("2. Channel / Eve Attack", "In secure mode, qubits cross an id channel gate. When Eve is active, she rotates (H), measures into c_eve, and re-applies H."),
            ("3. Bob Measurement", "Bob independently picks Z or X basis, rotates via H if X, and records c_bob."),
            ("4. Classical Sifting", "Publicly compare bases only; discard 510 mismatched qubits and retain 490 matched bits."),
            ("5. Sampling & Decision", "Check k=245 bits for QBER. Abort if QBER > 0% (ideal) or > 11% (noisy)."),
        ],
        font_size=12,
        space_after=8,
    )

    _add_rect(s7, 5.5, 1.22, 7.28, 5.65, CARD_BG, CARD_BORDER, 1.0, rounded=True)
    _add_card_title(s7, 5.72, 1.38, 6.8, "Generated Qiskit Circuit (outputs/sample_circuit.png)", TEAL_ACCENT)
    _add_image_fit(s7, outputs_dir / "sample_circuit.png", 5.65, 1.78, 6.98, 4.92)

    # ------------------------------------------------------------------
    # Slide 8: Section 8 - Code (Annotated Snippets)
    # ------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank_layout)
    _add_header_and_footer(s8, "Section 8 — Code Walkthrough", "Annotated Qiskit Implementation (src/bb84_simulation.py)", 8)

    # Left code card: circuit construction
    _add_rect(s8, 0.55, 1.22, 6.0, 5.65, CODE_BG, CYAN_ACCENT, 1.0, rounded=True)
    _add_card_title(s8, 0.78, 1.36, 5.5, "1. Alice Preparation & Eve Intercept-Resend", CYAN_ACCENT)
    code_left = (
        "def build_bb84_qubit_circuit(alice_bit, alice_basis,\n"
        "                             bob_basis, eve_active=False,\n"
        "                             eve_basis=None):\n"
        "    qr = QuantumRegister(1, 'q')\n"
        "    c_bob = ClassicalRegister(1, 'bob')\n"
        "    qc = QuantumCircuit(qr, ClassicalRegister(1, 'eve'), c_bob)\n\n"
        "    # Alice encodes random bit in Z (0) or X (1) basis\n"
        "    if alice_bit == 1: qc.x(qr[0])\n"
        "    if alice_basis == 1: qc.h(qr[0])\n"
        "    qc.barrier(label='Alice')\n\n"
        "    # Eve collapses state via mid-circuit measure & resends\n"
        "    if eve_active:\n"
        "        if eve_basis == 1: qc.h(qr[0])\n"
        "        qc.measure(qr[0], 0)\n"
        "        if eve_basis == 1: qc.h(qr[0])\n"
        "        qc.barrier(label='Eve')\n\n"
        "    # Bob measures in his randomly chosen basis\n"
        "    if bob_basis == 1: qc.h(qr[0])\n"
        "    qc.measure(qr[0], c_bob[0])\n"
        "    return qc"
    )
    tb_cl = s8.shapes.add_textbox(Inches(0.76), Inches(1.8), Inches(5.6), Inches(4.9))
    tf_cl = tb_cl.text_frame
    tf_cl.word_wrap = True
    p_cl = tf_cl.paragraphs[0]
    r_cl = p_cl.add_run()
    r_cl.text = code_left
    r_cl.font.name = FONT_CODE
    r_cl.font.size = Pt(10.5)
    r_cl.font.color.rgb = CODE_TEXT

    # Right code card: AerSimulator + QBER check
    _add_rect(s8, 6.78, 1.22, 6.0, 5.65, CODE_BG, TEAL_ACCENT, 1.0, rounded=True)
    _add_card_title(s8, 7.0, 1.36, 5.5, "2. AerSimulator Execution, Noise & QBER Decision", TEAL_ACCENT)
    code_right = (
        "# Build Aer NoiseModel (depolarizing + readout errors)\n"
        "noise_model = create_channel_noise_model(\n"
        "    depolarizing_prob=0.03, readout_error_prob=0.01\n"
        ")\n"
        "sim = AerSimulator(noise_model=noise_model, seed_simulator=42)\n\n"
        "# optimization_level=0 keeps channel 'id' gates intact\n"
        "transpiled = transpile(circuits, sim, optimization_level=0)\n"
        "result = sim.run(transpiled, shots=1).result()\n\n"
        "# Classical Basis Reconciliation (Key Sifting)\n"
        "sifted_idx = np.flatnonzero(alice_bases == bob_bases)\n"
        "alice_sifted = alice_bits[sifted_idx]\n"
        "bob_sifted = bob_bits[sifted_idx]\n\n"
        "# Sample k check bits for public QBER estimation\n"
        "checked_qber = n_check_errors / n_checked\n"
        "threshold = 0.11 if enable_noise else 0.0\n"
        "eve_detected = checked_qber > threshold"
    )
    tb_cr = s8.shapes.add_textbox(Inches(6.98), Inches(1.8), Inches(5.6), Inches(4.9))
    tf_cr = tb_cr.text_frame
    tf_cr.word_wrap = True
    p_cr = tf_cr.paragraphs[0]
    r_cr = p_cr.add_run()
    r_cr.text = code_right
    r_cr.font.name = FONT_CODE
    r_cr.font.size = Pt(10.5)
    r_cr.font.color.rgb = CODE_TEXT

    # ------------------------------------------------------------------
    # Slide 9: Section 9 - Results and Outputs (Part A: QBER Comparison)
    # ------------------------------------------------------------------
    s9 = prs.slides.add_slide(blank_layout)
    _add_header_and_footer(s9, "Section 9 — Results & Outputs (1/2)", "QBER Comparison: Secure vs. Noisy vs. Intercepted Channels", 9)

    # Top compact results table
    res_rows = [
        ("Scenario (N=1,000, Sifted=490)", "Checked QBER (k=245)", "Full Sifted QBER", "Distilled Key", "Status"),
        ("Secure Channel (Ideal)", "0.00% (0/245)", "0.00% (0/490)", "245 bits (0.00% err)", "SECURE - KEY ESTABLISHED"),
        ("Noisy Channel (3% Depol, 1% RO)", "6.12% (15/245)", "4.90% (24/490)", "245 bits (3.67% err)", "SECURE (< 11% Threshold)"),
        ("Intercepted Channel (Eve)", "23.67% (58/245)", "25.92% (127/490)", "Discarded (Aborted)", "COMPROMISED - ABORT"),
        ("Noisy + Intercepted (Eve)", "28.98% (71/245)", "27.76% (136/490)", "Discarded (Aborted)", "COMPROMISED - ABORT"),
    ]
    rtbl = s9.shapes.add_table(len(res_rows), 5, Inches(0.55), Inches(1.15), Inches(12.23), Inches(1.82)).table
    col_ws = [3.2, 2.15, 2.15, 2.23, 2.5]
    for ci, cw in enumerate(col_ws):
        rtbl.columns[ci].width = Inches(cw)
    for ri, rvals in enumerate(res_rows):
        is_h = ri == 0
        bg_c = DARK_NAVY if is_h else (CARD_BG if ri % 2 == 1 else RGBColor(241, 245, 249))
        for ci, val in enumerate(rvals):
            txt_c = RGBColor(255, 255, 255) if is_h else (
                CRIMSON if (ci == 4 and "ABORT" in val) else (TEAL_ACCENT if (ci == 4 and "SECURE" in val) else TEXT_DARK)
            )
            _style_table_cell(
                rtbl.cell(ri, ci),
                val,
                font_size=10.5,
                bold=is_h or ci in (0, 4),
                color=txt_c,
                bg=bg_c,
                align=PP_ALIGN.CENTER if ci in (1, 2, 3) else PP_ALIGN.LEFT,
            )

    _add_rect(s9, 0.55, 3.12, 12.23, 3.85, CARD_BG, CARD_BORDER, 1.0, rounded=True)
    _add_image_fit(s9, outputs_dir / "qber_comparison.png", 0.7, 3.2, 11.93, 3.7)

    # ------------------------------------------------------------------
    # Slide 10: Section 9 - Results and Outputs (Part B: Detection & Basis)
    # ------------------------------------------------------------------
    s10 = prs.slides.add_slide(blank_layout)
    _add_header_and_footer(s10, "Section 9 — Results & Outputs (2/2)", "Statistical Detection Proof & Basis Matching Distributions", 10)

    _add_rect(s10, 0.55, 1.22, 5.95, 5.68, CARD_BG, CARD_BORDER, 1.0, rounded=True)
    _add_card_title(s10, 0.75, 1.36, 5.55, "Detection Probability vs. Check Bits (4,000-Qubit Pool)", SLATE_BLUE)
    _add_image_fit(s10, outputs_dir / "detection_probability.png", 0.68, 1.76, 5.7, 3.85)
    _add_bullets(
        s10, 0.74, 5.68, 5.55, 1.15,
        [
            ("Monte Carlo Validation", "1,981 sifted bits (26.10% QBER): k=10 gives 96.00% (theory 94.37%), k=16 gives 99.60% (99.00%), and k=24 reaches 100.00%."),
        ],
        font_size=11,
        space_after=4,
    )

    _add_rect(s10, 6.72, 1.22, 6.06, 5.68, CARD_BG, CARD_BORDER, 1.0, rounded=True)
    _add_card_title(s10, 6.92, 1.36, 5.65, "Basis Sifting & Outcome Agreement Breakdown", TEAL_ACCENT)
    _add_image_fit(s10, outputs_dir / "basis_matching_hist.png", 6.84, 1.76, 5.82, 3.85)
    _add_bullets(
        s10, 6.9, 5.68, 5.7, 1.15,
        [
            ("Sifting & Collapse", "490 matched bases kept (Z-Z: 240, X-X: 250); 510 mismatched discarded (50.20% random error). Eve yields 25.92% sifted error."),
        ],
        font_size=11,
        space_after=4,
    )

    # ------------------------------------------------------------------
    # Slide 11: Section 10 - Observations and Learnings
    # ------------------------------------------------------------------
    s11 = prs.slides.add_slide(blank_layout)
    _add_header_and_footer(s11, "Section 10 — Key Insights", "Observations and Learnings from Simulation Runs", 11)

    obs_cards = [
        ("49.00% Sifting Efficiency", TEAL_ACCENT,
         "Out of 1,000 qubits, 490 matched bases (240 Z-Z, 250 X-X) were kept and 510 mismatched pairs (51.00%) were discarded, where Bob observed a 50.20% random error rate."),
        ("Eve's 25% Signature vs. 75.10% Knowledge", CRIMSON,
         "In the ideal intercepted run, Eve matched Alice's basis on only 50.90% of transmissions, capturing 75.10% of sifted bits while creating a fatal 23.67% checked (25.92% sifted) QBER."),
        ("Exponential Detection Scaling", SLATE_BLUE,
         "Detection probability follows P = 1 - (3/4)^k tightly. Checking just 16 sifted bits achieves 99.60% empirical detection, and 24 bits achieves 100.00% across 1,000 trials."),
        ("Separating Noise from Eavesdropping", AMBER,
         "With 3.0% depolarizing + 1.0% readout noise, baseline QBER stays at 6.12% checked (4.90% sifted) — safely below the 11% Shor-Preskill bound — whereas Eve pushes QBER to 28.98%."),
    ]
    for idx, (ot, oc, od) in enumerate(obs_cards):
        col = idx % 2
        row = idx // 2
        cx = 0.55 + col * 6.25
        cy = 1.25 + row * 2.85
        _add_rect(s11, cx, cy, 5.98, 2.6, CARD_BG, CARD_BORDER, 1.0, rounded=True)
        _add_rect(s11, cx, cy, 0.1, 2.6, oc)
        _add_card_title(s11, cx + 0.25, cy + 0.2, 5.5, ot, oc)
        tb = s11.shapes.add_textbox(Inches(cx + 0.25), Inches(cy + 0.65), Inches(5.5), Inches(1.75))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.line_spacing = 1.2
        r = p.add_run()
        r.text = od
        r.font.name = FONT_MAIN
        r.font.size = Pt(12.8)
        r.font.color.rgb = TEXT_DARK

    # ------------------------------------------------------------------
    # Slide 12: Section 11 - Challenges and Limitations
    # ------------------------------------------------------------------
    s12 = prs.slides.add_slide(blank_layout)
    _add_header_and_footer(s12, "Section 11 — Engineering & Protocol Bounds", "Challenges Faced and Current Limitations", 12)

    _add_rect(s12, 0.55, 1.22, 5.95, 5.65, CARD_BG, CARD_BORDER, 1.0, rounded=True)
    _add_card_title(s12, 0.78, 1.4, 5.5, "Technical Challenges Overcome", SLATE_BLUE)
    _add_bullets(
        s12, 0.76, 1.85, 5.5, 4.8,
        [
            ("Transpiler Identity-Gate Removal", "Qiskit's default transpile(optimization_level>=1) stripped explicit channel id gates, causing zero channel noise. Fixed by transpiling with optimization_level=0."),
            ("Qiskit 2.x API & Register Ordering", "Adapted multi-register parsing ('<bob> <eve>' ordering) for Qiskit 2.6.3 and avoided deprecated execute() in favor of AerSimulator.run()."),
            ("Scalable Circuit Execution", "Simulating N=1,000+ independent 1-qubit circuits kept simulation runtime to seconds while preserving exact per-photon measurement statistics."),
        ],
        font_size=12.5,
        space_after=10,
    )

    _add_rect(s12, 6.75, 1.22, 6.03, 5.65, CARD_BG, CARD_BORDER, 1.0, rounded=True)
    _add_card_title(s12, 6.98, 1.4, 5.55, "Protocol & Simulation Limitations", CRIMSON)
    _add_bullets(
        s12, 6.96, 1.85, 5.6, 4.8,
        [
            ("Authenticated Classical Channel Needed", "BB84 prevents passive quantum eavesdropping, but still requires an authenticated classical channel to block classical Man-in-the-Middle attacks."),
            ("Single-Photon Idealization", "Real optical setups using weak coherent laser pulses sometimes emit multi-photon pulses vulnerable to Photon-Number-Splitting (PNS) attacks."),
            ("No Post-Processing Pipeline Yet", "Noisy secure run yields a 3.67% QBER raw key; real deployment needs CASCADE/LDPC error correction and privacy amplification to reach 0% bit error."),
            ("Finite-Size Key Fluctuations", "Small qubit batches exhibit sampling variance around 25% (e.g. 23.67% checked vs 25.92% full sifted at N=1,000)."),
        ],
        font_size=12.2,
        space_after=9,
    )

    # ------------------------------------------------------------------
    # Slide 13: Section 12 - Conclusion and Future Scope
    # ------------------------------------------------------------------
    s13 = prs.slides.add_slide(blank_layout)
    _add_header_and_footer(s13, "Section 12 — Summary & Roadmap", "Conclusion and Future Scope", 13)

    _add_rect(s13, 0.55, 1.22, 12.23, 2.38, DARK_NAVY, TEAL_ACCENT, 1.3, rounded=True)
    _add_card_title(s13, 0.8, 1.38, 11.7, "Project Conclusion", TEAL_ACCENT)
    tb_conc = s13.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.7), Inches(1.65))
    tf_conc = tb_conc.text_frame
    tf_conc.word_wrap = True
    p_c = tf_conc.paragraphs[0]
    p_c.line_spacing = 1.25
    r_c = p_c.add_run()
    r_c.text = (
        "This project successfully demonstrates the BB84 Quantum Key Distribution protocol end-to-end in Qiskit 2.6.3 and AerSimulator 0.18.4. "
        "Simulation outputs verify 0.00% QBER on ideal secure links, 6.12% checked (4.90% sifted) QBER under realistic channel noise (safely below "
        "the 11% Shor-Preskill bound), and 23.67%–28.98% QBER under Eve's intercept-resend attack — triggering immediate abort. Monte Carlo trials "
        "over 4,000 intercepted qubits confirm 99.60% detection with 16 check bits and 100.00% with 24 check bits."
    )
    r_c.font.name = FONT_MAIN
    r_c.font.size = Pt(13)
    r_c.font.color.rgb = RGBColor(241, 245, 249)

    future_items = [
        ("1. Error Correction & Privacy Amplification", SLATE_BLUE,
         "Implement CASCADE / LDPC information reconciliation and Toeplitz-hash privacy amplification so noisy runs distill 0%-error, Eve-free keys."),
        ("2. Decoy-State BB84 & E91 Entanglement", TEAL_ACCENT,
         "Add decoy-pulse intensity modulation to defeat Photon-Number-Splitting attacks and benchmark against Bell-inequality E91 QKD."),
        ("3. IBM Quantum Hardware Execution", AMBER,
         "Port small-scale BB84 circuits to real superconducting QPUs via qiskit-ibm-runtime and compare physical hardware QBER against Aer noise models."),
    ]
    for idx, (ft, fc, fd) in enumerate(future_items):
        fx = 0.55 + idx * 4.15
        _add_rect(s13, fx, 3.85, 3.92, 3.0, CARD_BG, CARD_BORDER, 1.0, rounded=True)
        _add_rect(s13, fx, 3.85, 3.92, 0.08, fc)
        _add_card_title(s13, fx + 0.2, 4.05, 3.5, ft, fc)
        tb = s13.shapes.add_textbox(Inches(fx + 0.2), Inches(4.52), Inches(3.52), Inches(2.1))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.line_spacing = 1.22
        r = p.add_run()
        r.text = fd
        r.font.name = FONT_MAIN
        r.font.size = Pt(12.2)
        r.font.color.rgb = TEXT_DARK

    output_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(output_path))


def main() -> None:
    outputs_dir = _PROJECT_ROOT / "outputs"
    ppt_path = outputs_dir / "BB84_QKD_Presentation.pptx"
    build_presentation(ppt_path, outputs_dir)
    print(f"Generated presentation: {ppt_path} ({ppt_path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
