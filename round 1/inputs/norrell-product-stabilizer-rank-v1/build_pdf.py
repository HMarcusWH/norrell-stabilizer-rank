#!/usr/bin/env python3
"""Build the 4-page academic preprint PDF `norrell-product-stabilizer-rank-2026.pdf`
and its embedded high-DPI figure `gamma_progression.png`.

Requirements: Python 3.9+, reportlab, matplotlib, mpmath (all preinstalled locally).
Uses STIXGeneral (bundled with matplotlib) for publication-grade mathematical
Unicode glyphs without missing glyph boxes.

Usage:
    python3 build_pdf.py
"""

from __future__ import annotations

import hashlib
import math
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mpmath as mp
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    HRFlowable,
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

mp.mp.dps = 50

HERE = os.path.dirname(os.path.abspath(__file__))
PDF_OUT = os.path.join(HERE, "norrell-product-stabilizer-rank-2026.pdf")
FIG_OUT = os.path.join(HERE, "gamma_progression.png")

NAVY = colors.HexColor("#1B365D")
SLATE = colors.HexColor("#4A5568")
ACCENT = colors.HexColor("#8B2635")
RULE_DARK = colors.HexColor("#222222")
RULE_LIGHT = colors.HexColor("#CBD5E0")
TINT_BG = colors.HexColor("#F4F6F9")
HIGHLIGHT_BG = colors.HexColor("#EBF1F8")
CODE_BG = colors.HexColor("#F7F7F7")
TEXT_COLOR = colors.HexColor("#1A1A1A")


def R_bound(t: int, s: int) -> int:
    outer = 3 ** (t + 1)
    corr = 0
    for j in range(t + 1):
        for l in range(s + 1):
            if (t - j) + (s - l) >= 3:
                corr += math.comb(t, j) * math.comb(s, l) * (3 ** j)
    return outer + corr


def gamma3(r: int, m: int) -> float:
    return float(mp.log(r) / (m * mp.log(3)))


def register_fonts() -> None:
    ttf_dir = os.path.join(matplotlib.get_data_path(), "fonts", "ttf")
    pdfmetrics.registerFont(TTFont("STIX", os.path.join(ttf_dir, "STIXGeneral.ttf")))
    pdfmetrics.registerFont(TTFont("STIX-Bold", os.path.join(ttf_dir, "STIXGeneralBol.ttf")))
    pdfmetrics.registerFont(TTFont("STIX-Italic", os.path.join(ttf_dir, "STIXGeneralItalic.ttf")))
    pdfmetrics.registerFont(TTFont("STIX-BoldItalic", os.path.join(ttf_dir, "STIXGeneralBolIta.ttf")))
    pdfmetrics.registerFontFamily(
        "STIX",
        normal="STIX",
        bold="STIX-Bold",
        italic="STIX-Italic",
        boldItalic="STIX-BoldItalic",
    )
    pdfmetrics.registerFont(TTFont("Mono", os.path.join(ttf_dir, "DejaVuSansMono.ttf")))
    pdfmetrics.registerFont(TTFont("Mono-Bold", os.path.join(ttf_dir, "DejaVuSansMono-Bold.ttf")))


def build_figure(out_path: str) -> None:
    plt.rcParams.update({
        "font.family": "STIXGeneral",
        "mathtext.fontset": "stix",
        "axes.edgecolor": "#333333",
        "axes.linewidth": 0.75,
        "font.size": 8.5,
    })

    fig, ax = plt.subplots(figsize=(6.85, 2.38), dpi=360)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    # Best R(t, s) series by s in {0, 1, 2}
    ms_s0, gs_s0 = [], []
    ms_s1, gs_s1 = [], []
    ms_s2, gs_s2 = [], []
    for t in range(1, 11):
        for s, ms, gs in [(0, ms_s0, gs_s0), (1, ms_s1, gs_s1), (2, ms_s2, gs_s2)]:
            m = 3 * t + s
            if 5 <= m <= 27:
                ms.append(m)
                gs.append(gamma3(R_bound(t, s), m))

    # Reference horizontal lines
    g_lr = gamma3(4, 3)       # 0.42061984
    g_sr = gamma3(10, 5)      # 0.41918065
    g_pl = gamma3(36, 8)      # 0.40773244
    g_21 = gamma3(10552, 21)  # 0.40154860

    ax.axhline(g_lr, color="#718096", linestyle=":", linewidth=1.0, zorder=1)
    ax.axhline(g_sr, color="#4A5568", linestyle="--", linewidth=0.95, zorder=1)
    ax.axhline(g_pl, color="#2B6CB0", linestyle="-.", linewidth=1.05, zorder=1)
    ax.axhline(g_21, color="#8B2635", linestyle="-", linewidth=0.75, alpha=0.45, zorder=1)

    lbl_bbox = dict(boxstyle="square,pad=0.12", facecolor="white", edgecolor="none", alpha=0.88)
    ax.text(27.35, g_lr + 0.00055, r"Labib–Russo & $t\to\infty$ limit ($0.42062$)",
            fontsize=6.5, color="#555F6D", ha="right", va="bottom", bbox=lbl_bbox, zorder=5)
    ax.text(27.35, g_sr - 0.00055, r"$\mathrm{stabrank}$ PR #171/#194 ($0.41918$)",
            fontsize=6.5, color="#3A4352", ha="right", va="top", bbox=lbl_bbox, zorder=5)
    ax.text(27.35, g_pl + 0.00055, r"Pullagurla ($0.40773$)",
            fontsize=6.5, color="#2B6CB0", ha="right", va="bottom", bbox=lbl_bbox, zorder=5)

    # Series curves
    ax.plot(ms_s2, gs_s2, color="#A0AEC0", linewidth=0.9, marker="^", markersize=3.8,
            label=r"$s = 2$  ($m = 3t+2$)", zorder=3)
    ax.plot(ms_s1, gs_s1, color="#2B6CB0", linewidth=1.1, marker="s", markersize=3.9,
            label=r"$s = 1$  ($m = 3t+1$)", zorder=3)
    ax.plot(ms_s0, gs_s0, color="#1B365D", linewidth=1.35, marker="o", markersize=4.4,
            label=r"$s = 0$  ($m = 3t$, pure triples)", zorder=4)

    # Prior record point at m = 3 (4)
    ax.scatter([3], [g_lr], color="#718096", s=26, zorder=4)
    ax.annotate("m=3\n(4)", (3, g_lr), textcoords="offset points", xytext=(0, 5),
                ha="center", fontsize=6.4, color="#4A5568")

    # Annotate key record-setting milestones
    ax.scatter([5, 8], [g_sr, g_pl], color="#2B6CB0", s=34, zorder=5, edgecolor="white", linewidth=0.5)
    ax.annotate("m=5 (10)", (5, g_sr), textcoords="offset points", xytext=(3, -11),
                ha="center", fontsize=6.5, color="#2D3748")
    ax.annotate("m=8 (36)", (8, g_pl), textcoords="offset points", xytext=(0, -11),
                ha="center", fontsize=6.5, color="#1A4E8A", fontweight="bold")

    ax.annotate("m=10 (92)", (10, gamma3(92, 10)), textcoords="offset points", xytext=(16, 2),
                ha="left", fontsize=6.2, color="#2B6CB0")
    ax.annotate("m=13 (323)", (13, gamma3(323, 13)), textcoords="offset points", xytext=(0, -11),
                ha="center", fontsize=6.4, color="#1A4E8A")
    ax.annotate("m=16 (1,211)", (16, gamma3(1211, 16)), textcoords="offset points", xytext=(-2, -11),
                ha="center", fontsize=6.4, color="#1A4E8A")
    ax.annotate("m=18 (2,881)", (18, gamma3(2881, 18)), textcoords="offset points", xytext=(-6, -11),
                ha="center", fontsize=6.3, color="#1B365D")
    ax.annotate("m=24 (40,750)", (24, gamma3(40750, 24)), textcoords="offset points", xytext=(2, -11),
                ha="center", fontsize=6.3, color="#1B365D")

    # Highlight unique global optimum (7, 0) at m = 21
    ax.scatter([21], [g_21], color="#8B2635", s=68, zorder=6, edgecolor="white", linewidth=0.9)
    ax.annotate(r"Global min: $m=21$, $R(7,0)=10{,}552$" + "\n" + r"$\gamma_N \leq 0.40154860 < 0.401549$",
                (21, g_21), textcoords="offset points", xytext=(0, -15),
                ha="center", va="top", fontsize=6.6, color="#8B2635", fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.24", facecolor="#FFF5F5", edgecolor="#8B2635", lw=0.6))

    ax.set_xlim(2.2, 27.6)
    ax.set_ylim(0.3932, 0.4258)
    ax.set_xticks([3, 5, 8, 10, 12, 13, 15, 16, 18, 19, 21, 24, 27])
    ax.set_xlabel(r"Number of Norrell copies $m = 3t + s$", fontsize=8.5, labelpad=3)
    ax.set_ylabel(r"Per-copy exponent $\log_3 R(t, s)\, /\, m$", fontsize=8.5, labelpad=4)
    ax.grid(axis="y", color="#E2E8F0", linewidth=0.5, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="lower left", fontsize=6.7, frameon=True, facecolor="white",
              edgecolor="#CBD5E0", framealpha=0.95, borderpad=0.35)

    plt.tight_layout(pad=0.45)
    fig.savefig(out_path, dpi=360)
    plt.close(fig)


def footer_and_header(canvas, doc) -> None:
    canvas.saveState()
    w, h = letter
    page_num = canvas.getPageNumber()
    if page_num > 1:
        canvas.setStrokeColor(RULE_LIGHT)
        canvas.setLineWidth(0.5)
        canvas.line(0.58 * inch, h - 0.44 * inch, w - 0.58 * inch, h - 0.44 * inch)
        canvas.setFont("STIX-Italic", 7.6)
        canvas.setFillColor(SLATE)
        canvas.drawString(0.58 * inch, h - 0.37 * inch,
                          "Product stabilizer-rank family for the qutrit Norrell state (γ_N < 0.401549)")
        canvas.drawRightString(w - 0.58 * inch, h - 0.37 * inch, "C. Hunt · Preprint (2026-12-08)")
    canvas.setStrokeColor(RULE_LIGHT)
    canvas.setLineWidth(0.45)
    canvas.line(0.58 * inch, 0.43 * inch, w - 0.58 * inch, 0.43 * inch)
    canvas.setFont("STIX", 7.7)
    canvas.setFillColor(SLATE)
    canvas.drawString(0.58 * inch, 0.29 * inch, "Preprint, not peer reviewed · DOI: 10.5281/zenodo.24994447")
    canvas.drawRightString(w - 0.58 * inch, 0.29 * inch, f"Page {page_num} of 4")
    canvas.restoreState()


def build_pdf() -> None:
    register_fonts()
    build_figure(FIG_OUT)

    # Pull live Lean hash if file present inside sibling stabrank checkout or lean/
    lean_candidates = [
        os.path.join(HERE, "..", "stabrank", "lean_proofs", "LeanProofs", "NorrellProductFamily.lean"),
        os.path.join(HERE, "lean", "NorrellProductFamily.lean"),
    ]
    lean_sha = "9847007bd1a84a69c2a50d7113a4e5ba9000d38997227c708472d7dede345987"
    lean_lines = 1489
    lean_bytes = 75249
    for cand in lean_candidates:
        if os.path.isfile(cand):
            raw = open(cand, "rb").read()
            lean_sha = hashlib.sha256(raw).hexdigest()
            lean_bytes = len(raw)
            lean_lines = raw.count(b"\n")
            break

    doc = SimpleDocTemplate(
        PDF_OUT,
        pagesize=letter,
        leftMargin=0.56 * inch,
        rightMargin=0.56 * inch,
        topMargin=0.49 * inch,
        bottomMargin=0.48 * inch,
        title="An explicit product stabilizer-rank family for the qutrit Norrell state giving gamma_N < 0.401549",
        author="Chris Hunt",
        subject="Quantum computing, qutrit magic states, stabilizer rank, Lean 4 formalization",
    )

    body_w = letter[0] - 1.12 * inch  # 7.38 in

    # Typography styles (tuned for 4 balanced, airy academic-preprint pages)
    st_kicker = ParagraphStyle(
        "kicker", fontName="STIX", fontSize=7.2, leading=8.6,
        textColor=SLATE, alignment=TA_CENTER, spaceAfter=2.5,
    )
    st_title = ParagraphStyle(
        "title", fontName="STIX-Bold", fontSize=14.0, leading=16.6,
        textColor=NAVY, alignment=TA_CENTER, spaceAfter=3.0,
    )
    st_author = ParagraphStyle(
        "author", fontName="STIX", fontSize=9.5, leading=11.4,
        textColor=TEXT_COLOR, alignment=TA_CENTER, spaceAfter=1.0,
    )
    st_affil = ParagraphStyle(
        "affil", fontName="STIX-Italic", fontSize=7.9, leading=9.6,
        textColor=SLATE, alignment=TA_CENTER, spaceAfter=4.5,
    )
    st_abs_hdr = ParagraphStyle(
        "abs_hdr", fontName="STIX-Bold", fontSize=8.1, leading=10.2,
        textColor=NAVY, spaceAfter=1.0,
    )
    st_abs = ParagraphStyle(
        "abs", fontName="STIX", fontSize=7.75, leading=9.7,
        textColor=TEXT_COLOR, alignment=TA_JUSTIFY,
    )
    st_h1 = ParagraphStyle(
        "h1", fontName="STIX-Bold", fontSize=10.1, leading=12.1,
        textColor=NAVY, spaceBefore=5.2, spaceAfter=2.0, keepWithNext=True,
    )
    st_h2 = ParagraphStyle(
        "h2", fontName="STIX-Bold", fontSize=8.45, leading=10.3,
        textColor=TEXT_COLOR, spaceBefore=3.6, spaceAfter=1.2, keepWithNext=True,
    )
    st_body = ParagraphStyle(
        "body", fontName="STIX", fontSize=8.05, leading=10.15,
        textColor=TEXT_COLOR, alignment=TA_JUSTIFY, spaceAfter=2.3,
    )
    st_eq = ParagraphStyle(
        "eq", fontName="STIX", fontSize=8.45, leading=10.9,
        textColor=TEXT_COLOR, alignment=TA_CENTER, spaceBefore=1.8, spaceAfter=2.2,
    )
    st_thm = ParagraphStyle(
        "thm", fontName="STIX", fontSize=8.1, leading=10.55,
        textColor=TEXT_COLOR, alignment=TA_JUSTIFY, spaceAfter=1.4,
    )
    st_cap = ParagraphStyle(
        "cap", fontName="STIX", fontSize=7.15, leading=8.9,
        textColor=SLATE, alignment=TA_JUSTIFY, spaceBefore=1.6, spaceAfter=2.8,
    )
    st_tbl = ParagraphStyle(
        "tbl", fontName="STIX", fontSize=7.05, leading=8.6, textColor=TEXT_COLOR,
    )
    st_tbl_c = ParagraphStyle("tbl_c", parent=st_tbl, alignment=TA_CENTER)
    st_tbl_r = ParagraphStyle("tbl_r", parent=st_tbl, alignment=TA_RIGHT)
    st_tbl_h = ParagraphStyle(
        "tbl_h", fontName="STIX-Bold", fontSize=7.0, leading=8.5,
        textColor=NAVY, alignment=TA_CENTER,
    )
    st_mono_box = ParagraphStyle(
        "mono_box", fontName="Mono", fontSize=6.15, leading=7.55,
        textColor=TEXT_COLOR,
    )
    st_ref = ParagraphStyle(
        "ref", fontName="STIX", fontSize=6.7, leading=8.05,
        textColor=TEXT_COLOR, alignment=TA_LEFT, leftIndent=20, firstLineIndent=-20,
        spaceAfter=0.55,
    )

    story = []

    # =========================================================================
    # PAGE 1: Title, Abstract, Section 1 (Intro, Prior Work, Search Statement)
    # =========================================================================
    story.append(HRFlowable(width="100%", thickness=1.4, color=NAVY, spaceAfter=5))
    story.append(Paragraph(
        "PREPRINT &nbsp;·&nbsp; NOT PEER REVIEWED &nbsp;·&nbsp; 8 DECEMBER 2026 &nbsp;·&nbsp; DOI: 10.5281/zenodo.24994447",
        st_kicker,
    ))
    story.append(Paragraph(
        "An explicit product stabilizer-rank family for the qutrit Norrell state<br/>"
        "giving <i>γ</i><sub>N</sub> &lt; 0.401549, formalized in Lean 4",
        st_title,
    ))
    story.append(Paragraph("Chris Hunt", st_author))
    story.append(Paragraph(
        "Independent researcher &nbsp;·&nbsp; Code &amp; proof archive: 10.5281/zenodo.24994447 "
        "&nbsp;·&nbsp; Lean 4.29.1 against <i>stabrank</i> commit <font name='Mono' size='7.6'>f8b92ba</font>",
        st_affil,
    ))

    abs_tbl = Table(
        [[Paragraph(
            "<b>Abstract.</b> &nbsp;For the single-qutrit Norrell magic state "
            "|<i>N</i>⟩ = (|0⟩ + |1⟩ − 2|2⟩)/√6, we construct an explicit two-parameter family of "
            "pure single-qutrit <i>product</i> stabilizer decompositions of |<i>N</i>⟩<sup>⊗(3<i>t</i>+<i>s</i>)</sup> "
            "for all non-negative integers <i>t</i>, <i>s</i> ≥ 0. Combining triple-copy <b>F</b><sub>3</sub> phase averaging "
            "with outer <b>F</b><sub>3</sub> phase averaging and inclusion–exclusion deduplication of surviving cross terms yields "
            "<i>χ</i>(|<i>N</i>⟩<sup>⊗(3<i>t</i>+<i>s</i>)</sup>) ≤ <i>χ</i><sub>prod</sub>(|<i>N</i>⟩<sup>⊗(3<i>t</i>+<i>s</i>)</sup>) ≤ "
            "<i>R</i>(<i>t</i>, <i>s</i>) := 3<sup><i>t</i>+1</sup> + ∑<sub><i>j</i>=0</sub><sup><i>t</i></sup> "
            "∑<sub><i>l</i>=0</sub><sup><i>s</i></sup> <b>1</b>[(<i>t</i>−<i>j</i>)+(<i>s</i>−<i>l</i>) ≥ 3] "
            "<i>C</i>(<i>t</i>, <i>j</i>) <i>C</i>(<i>s</i>, <i>l</i>) 3<sup><i>j</i></sup>, "
            "with closed form <i>R</i>(<i>t</i>, 0) = 4<sup><i>t</i></sup> − ½(<i>t</i>+9)(<i>t</i>−4)3<sup><i>t</i>−2</sup> "
            "for <i>t</i> ≥ 3. Small instances recover <i>m</i> = 5 (rank 10, Unitary Foundation <i>stabrank</i> PR #171/#194) "
            "and <i>m</i> = 8, 10 (ranks 36 and 92, Pullagurla, 4 December 2026). Larger instances strictly lower the asymptotic "
            "exponent starting at <i>m</i> = 13 (rank 323, <i>γ</i><sub>N</sub> ≤ 0.404542) and reach the unique family minimum "
            "at (<i>t</i>, <i>s</i>) = (7, 0), decomposing |<i>N</i>⟩<sup>⊗21</sup> into 10,552 distinct tensor products of "
            "single-qutrit stabilizer states. By submultiplicativity over all <i>m</i> ∈ ℕ, "
            "<i>γ</i><sub>N</sub> ≤ <i>γ</i><sub>N</sub><sup>prod</sup> ≤ log<sub>3</sub>(10552)/21 ≈ 0.40154860 &lt; 0.401549 "
            "(per-copy base 10552<sup>1/21</sup> ≈ 1.55448799 &lt; 1.554488; base-2 exponent log<sub>2</sub>(10552)/21 "
            "≈ 0.63643947 &lt; 0.636440), reducing the prior best bound of Pullagurla (0.40773244) by 0.00618384, "
            "<i>stabrank</i> (0.41918065) by 0.01763206, and Labib–Russo (0.42061984) by 0.01907124. "
            "The general <i>R</i>(<i>t</i>, <i>s</i>) theorem, concrete bounds through <i>m</i> = 21, and all-<i>m</i> "
            "<font name='Mono' size='7.4'>Filter.limsup</font> exponent inequalities are machine-checked in Lean 4 "
            "(zero <font name='Mono' size='7.4'>sorry</font>, zero <font name='Mono' size='7.4'>native_decide</font>, "
            "standard axioms only) directly against the unmodified definitions of <i>stabrank</i>, and corroborated by "
            "a standalone zero-float ℤ[<i>ω</i>] Python verifier plus <i>stabrank</i>’s own symbolic verifier at <i>m</i> = 8. "
            "<i>This work was carried out with AI assistance under a human-directed verification workflow; see Section 5. "
            "Preprint, not peer reviewed.</i>",
            st_abs,
        )]],
        colWidths=[body_w - 0.24 * inch],
    )
    abs_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), TINT_BG),
        ("LINEABOVE", (0, 0), (-1, 0), 0.75, NAVY),
        ("LINEBELOW", (0, -1), (-1, -1), 0.75, NAVY),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 4.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
    ]))
    story.append(abs_tbl)
    story.append(Spacer(1, 5))

    story.append(Paragraph("1. &nbsp;Introduction and prior work", st_h1))
    story.append(Paragraph(
        "The exact <i>stabilizer rank</i> <i>χ</i>(|<i>ψ</i>⟩) of an <i>m</i>-qudit pure state |<i>ψ</i>⟩ over prime local "
        "dimension <i>d</i> is the minimum integer <i>r</i> such that |<i>ψ</i>⟩ = ∑<sub><i>j</i>=1</sub><sup><i>r</i></sup> "
        "<i>c</i><sub><i>j</i></sub> |<i>s</i><sub><i>j</i></sub>⟩ for complex scalars <i>c</i><sub><i>j</i></sub> ∈ ℂ and "
        "<i>m</i>-qudit stabilizer states |<i>s</i><sub><i>j</i></sub>⟩ [BSS, HDM, G]. Restricting every "
        "|<i>s</i><sub><i>j</i></sub>⟩ to be a tensor product |<i>ϕ</i><sub><i>j</i>,1</sub>⟩ ⊗ ⋯ ⊗ |<i>ϕ</i><sub><i>j</i>,<i>m</i></sub>⟩ "
        "of <i>single-qudit</i> stabilizer states yields the <i>product stabilizer rank</i> <i>χ</i><sub>prod</sub>(|<i>ψ</i>⟩) ≥ "
        "<i>χ</i>(|<i>ψ</i>⟩). Because both ranks are submultiplicative under tensor product, Fekete’s lemma ensures that "
        "the per-copy base-<i>d</i> asymptotic exponent",
        st_body,
    ))
    story.append(Paragraph(
        "<i>γ</i><sub><i>ψ</i></sub> &nbsp;:=&nbsp; lim sup<sub><i>m</i>→∞</sub> "
        "<font size='9.6'>(</font>log<sub><i>d</i></sub> <i>χ</i>(|<i>ψ</i>⟩<sup>⊗<i>m</i></sup>)<font size='9.6'>)</font> / <i>m</i> "
        "&nbsp;=&nbsp; inf<sub><i>m</i>≥1</sub> "
        "<font size='9.6'>(</font>log<sub><i>d</i></sub> <i>χ</i>(|<i>ψ</i>⟩<sup>⊗<i>m</i></sup>)<font size='9.6'>)</font> / <i>m</i> "
        "&nbsp;≤&nbsp; <i>γ</i><sub><i>ψ</i></sub><sup>prod</sup>",
        st_eq,
    ))
    story.append(Paragraph(
        "is upper-bounded by (log<sub><i>d</i></sub> <i>r</i>)/<i>m</i> for any single finite-copy decomposition of rank <i>r</i>. "
        "We work in <i>d</i> = 3 (qutrits) with primitive cube root of unity <i>ω</i> = <i>e</i><sup>2<i>πi</i>/3</sup> "
        "(satisfying <i>ω</i><sup>2</sup> + <i>ω</i> + 1 = 0) and study the qutrit <i>Norrell state</i> [VMGE, LR]:",
        st_body,
    ))
    story.append(Paragraph(
        "|<i>N</i>⟩ &nbsp;=&nbsp; <font size='9.5'>(</font>|0⟩ + |1⟩ − 2|2⟩<font size='9.5'>)</font> / √6 "
        "&nbsp;=&nbsp; <i>α</i> · <i>A</i>, &nbsp;&nbsp;&nbsp;&nbsp; <i>A</i> := (1, 1, −2)<sup>⊤</sup>, &nbsp;&nbsp; <i>α</i> := 1/√6.",
        st_eq,
    ))
    story.append(Paragraph(
        "This matches <font name='Mono' size='7.8'>StabRank.norrellAmp1</font> in the Unitary Foundation "
        "<i>stabrank</i> repository [SR]. Pullagurla [P26] writes |<i>N</i><sub>P</sub>⟩ = (−|0⟩ + 2|1⟩ − |2⟩)/√6, "
        "which equals −<i>X</i>|<i>N</i>⟩ where <i>X</i>|<i>x</i>⟩ = |<i>x</i> + 1 mod 3⟩ is a single-qutrit Pauli shift; "
        "thus both conventions have identical <i>χ</i> and <i>χ</i><sub>prod</sub> for every <i>m</i> ≥ 1.",
        st_body,
    ))

    story.append(Paragraph("Prior bounds and explicit credit", st_h2))
    story.append(Paragraph(
        "In the single-qutrit magic-state classification of Labib and Russo [LR] (<i>arXiv:2605.28586v1</i>, May 2026), "
        "the four standard orbits are Strange (<i>S</i>), Norrell (<i>N</i>), Hadamard (<i>H</i><sub>3</sub>), and "
        "qutrit <i>T</i> (<i>T</i><sub>3</sub> [HV, KS]); see also [QPG] for linear-code/cat-state decompositions on qubits "
        "and [LZ] for recent exponential lower bounds on exact stabilizer rank. For the Norrell orbit specifically, "
        "three prior milestones establish the baseline before this note:",
        st_body,
    ))
    story.append(Paragraph(
        "<b>1. Labib and Russo (May 2026) [LR]:</b> proved <i>χ</i>(|<i>N</i>⟩) = 2, <i>χ</i>(|<i>N</i>⟩<sup>⊗2</sup>) = 3, "
        "<i>χ</i>(|<i>N</i>⟩<sup>⊗3</sup>) = 4, and <i>χ</i>(|<i>N</i>⟩<sup>⊗4</sup>) ≤ 7 (later matched by a lower bound "
        "<i>χ</i>(|<i>N</i>⟩<sup>⊗4</sup>) ≥ 7 in [SR]), establishing <i>γ</i><sub>N</sub> ≤ log<sub>3</sub>(4)/3 "
        "≈ 0.42061984 (base 4<sup>1/3</sup> ≈ 1.58740105).",
        ParagraphStyle("bul1", parent=st_body, leftIndent=12, spaceAfter=2.6),
    ))
    story.append(Paragraph(
        "<b>2. Unitary Foundation <i>stabrank</i> PR #171 &amp; PR #194 (Oct–Nov 2026) [SR]:</b> "
        "PR #171 (17 October 2026, Vincent Russo; MILP letter lifts) recorded the explicit witness "
        "<font name='Mono' size='7.6'>bounds/N-m5-upper-10.json</font> proving <i>χ</i>(|<i>N</i>⟩<sup>⊗5</sup>) ≤ 10, "
        "and PR #194 (15 November 2026) formalized it in Lean 4 "
        "(<font name='Mono' size='7.5'>NorrellM5StabRank.norrell_m5_stabRankP_le_ten</font>), lowering the exponent to "
        "<i>γ</i><sub>N</sub> ≤ log<sub>3</sub>(10)/5 ≈ 0.41918065 (base 10<sup>1/5</sup> ≈ 1.58489319). "
        "The highest upper-bound cell for <i>N</i> in [SR] at commit <font name='Mono' size='7.5'>f8b92ba</font> "
        "(7 December 2026) is <font name='Mono' size='7.5'>N-m6-upper-16.json</font> (4 × 4). "
        "<i>Clarification on product structure:</i> inspecting all 10 terms of "
        "<font name='Mono' size='7.5'>N-m5-upper-10.json</font> shows that every term’s support matrix <i>W</i> consists "
        "of disjoint weight-1 rows and every quadratic phase matrix <i>Q</i> is strictly diagonal "
        "(verified by Test 6 of our Python script); hence the PR #171/#194 witness already consists of pure "
        "single-qutrit product stabilizer states, contrary to a brief remark on page 2 of [P26].",
        ParagraphStyle("bul2", parent=st_body, leftIndent=12, spaceAfter=2.6),
    ))
    story.append(Paragraph(
        "<b>3. Pullagurla (4 December 2026) [P26]:</b> independently introduced the single-qutrit atoms "
        "|<i>p</i>&#771;<sub><i>k</i></sub>⟩ = |<i>N</i><sub>0</sub>⟩ + <i>ω</i><sup><i>k</i></sup>|+<sub>0</sub>⟩ and triple block "
        "|Ψ<sub>3</sub>(<i>k</i>)⟩ = |<i>N</i><sub>0</sub>⟩<sup>⊗3</sup> + <i>ω</i><sup><i>k</i></sup>|+<sub>0</sub>⟩<sup>⊗3</sup>, "
        "proving by hand (and checking in exact ℚ(<i>ω</i>) Python) that <i>χ</i><sub>prod</sub>(|<i>N</i>⟩<sup>⊗4</sup>) ≤ 7, "
        "<i>χ</i><sub>prod</sub>(|<i>N</i>⟩<sup>⊗5</sup>) ≤ 10, <i>χ</i><sub>prod</sub>(|<i>N</i>⟩<sup>⊗8</sup>) ≤ 36, "
        "and <i>χ</i><sub>prod</sub>(|<i>N</i>⟩<sup>⊗10</sup>) ≤ 92. His <i>m</i> = 8 decomposition set the prior best "
        "exponent <i>γ</i><sub>N</sub> ≤ log<sub>3</sub>(36)/8 = (1 + log<sub>3</sub> 2)/4 ≈ 0.40773244 "
        "(base 36<sup>1/8</sup> ≈ 1.56508458). Pullagurla stopped at <i>t</i> + <i>s</i> = 4 blocks and did not "
        "formalize his theorem in a proof assistant.",
        ParagraphStyle("bul3", parent=st_body, leftIndent=12, spaceAfter=4.0),
    ))
    story.append(Paragraph(
        "<b>Contribution of this note.</b> We observe that allowing <i>arbitrarily many</i> blocks <i>n</i> = <i>t</i> + <i>s</i> "
        "and eliminating all weight-≥ 3 cross terms simultaneously via the single substitution <i>X</i><sub><i>i</i></sub> = "
        "<i>Z</i><sub><i>i</i></sub>(0) − <i>Y</i><sub><i>i</i></sub> causes overlapping terms to coalesce. "
        "Deduplicating shared monomials gives the exact rank formula <i>R</i>(<i>t</i>, <i>s</i>) for all <i>t</i>, <i>s</i> ∈ ℕ. "
        "This reproduces <i>m</i> = 5 (10), <i>m</i> = 8 (36), and <i>m</i> = 10 (92) (while noting that <i>m</i> = 4, rank 7 "
        "is <i>not</i> an instance of <i>R</i>(<i>t</i>, <i>s</i>), since <i>R</i>(0, 4) = 8; it belongs to [LR, P26]), "
        "strictly improves on [P26] for <i>m</i> ∈ {13, 16, 18, 19, 21, 24, 27}, attains its unique global minimum "
        "<i>R</i>(7, 0) = 10,552 at <i>m</i> = 21 (<i>γ</i><sub>N</sub> &lt; 0.401549), and provides the first "
        "machine-checked Lean 4 formalization covering <i>m</i> = 8, 10, all larger (<i>t</i>, <i>s</i>), and the "
        "all-<i>m</i> asymptotic <font name='Mono' size='7.6'>limsup</font>.",
        st_body,
    ))

    story.append(Paragraph("Search statement (not a claim of exhaustive priority)", st_h2))
    story.append(Paragraph(
        "On 8 December 2026 we queried arXiv, OpenAlex (including <font name='Mono' size='7.4'>cites:W7162637534</font>, "
        "which surfaced [P26]), DataCite, Zenodo, Crossref, and live <font name='Mono' size='7.4'>unitaryfoundation/stabrank</font> "
        "(commit <font name='Mono' size='7.4'>f8b92ba</font>, including open pull requests #208, #221, #222, #223, none of which "
        "target Norrell upper bounds), as well as raw TeX sources of [LR] and alternate-name qutrit stabilizer-rank literature. "
        "Two gaps remain in our automated search: (i) the Semantic Scholar API returned HTTP 429 (rate-limited without a key), "
        "and (ii) a ResearchGate record posted 8 December 2026 (<font name='Mono' size='7.3'>doi:10.13140/rg.2.2.17297.47207</font>, "
        "D. T. Foss, <i>“Zero-Choice Formal Certificates in Pure Lean 4 Core: A Unified Compendium Across Quantum Error Correction, Stabilizer Rank, Contextuality, Post-Quantum Cryptography, and Bilinear Complexity”</i>) had no abstract or file in DataCite and was gated by an automated ResearchGate bot check, so its contents could not be inspected. "
        "We found no published bound below Pullagurla’s <i>γ</i><sub>N</sub> ≤ 0.40773244, nor any Lean 4 proof of <i>m</i> ≥ 8, "
        "prior to this note; this records what we searched and is not a claim of exhaustive priority.",
        st_body,
    ))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 2: Section 2 (Main Results, Theorem Box, Table 1, Figure 1)
    # =========================================================================
    story.append(Paragraph("2. &nbsp;Main results", st_h1))

    thm_eq_st = ParagraphStyle(
        "thm_eq", fontName="STIX", fontSize=8.45, leading=11.0,
        textColor=TEXT_COLOR, alignment=TA_CENTER, spaceBefore=1.8, spaceAfter=1.8,
    )
    thm_box = Table(
        [
            [Paragraph(
                "<b>Theorem 1 (Parametric product stabilizer decomposition and all-<i>m</i> exponent bound).</b> "
                "For every pair of non-negative integers <i>t</i>, <i>s</i> ∈ ℕ, let <i>m</i> = 3<i>t</i> + <i>s</i> and define",
                st_thm,
            )],
            [Paragraph(
                "<i>R</i>(<i>t</i>, <i>s</i>) &nbsp;:=&nbsp; 3<sup><i>t</i>+1</sup> &nbsp;+&nbsp; "
                "∑<sub><i>j</i>=0</sub><sup><i>t</i></sup> ∑<sub><i>l</i>=0</sub><sup><i>s</i></sup> "
                "<b>1</b><font size='9.4'>[</font>(<i>t</i> − <i>j</i>) + (<i>s</i> − <i>l</i>) ≥ 3<font size='9.4'>]</font> "
                "<i>C</i>(<i>t</i>, <i>j</i>) <i>C</i>(<i>s</i>, <i>l</i>) 3<sup><i>j</i></sup>.",
                thm_eq_st,
            )],
            [Paragraph(
                "<b>(a) Explicit finite-copy bound.</b> &nbsp;The tensor power |<i>N</i>⟩<sup>⊗<i>m</i></sup> admits an explicit "
                "decomposition into at most <i>R</i>(<i>t</i>, <i>s</i>) pure single-qutrit product stabilizer states "
                "built from four fixed atoms {<i>B</i>, <i>P</i>(0), <i>P</i>(1), <i>P</i>(2)}, with exact coefficients in "
                "6<sup>−<i>m</i>/2</sup> 3<sup>−(<i>t</i>+1)</sup> ℤ[<i>ω</i>]. Hence "
                "<i>χ</i>(|<i>N</i>⟩<sup>⊗<i>m</i></sup>) ≤ <i>χ</i><sub>prod</sub>(|<i>N</i>⟩<sup>⊗<i>m</i></sup>) ≤ <i>R</i>(<i>t</i>, <i>s</i>).<br/>"
                "<b>(b) Pure-triple closed form.</b> &nbsp;For every <i>t</i> ≥ 3, "
                "2 <i>R</i>(<i>t</i>, 0) = 2 · 4<sup><i>t</i></sup> − (<i>t</i> + 9)(<i>t</i> − 4) · 3<sup><i>t</i>−2</sup>.<br/>"
                "<b>(c) Record block at <i>m</i> = 21.</b> &nbsp;At (<i>t</i>, <i>s</i>) = (7, 0), "
                "<i>χ</i>(|<i>N</i>⟩<sup>⊗21</sup>) ≤ <i>χ</i><sub>prod</sub>(|<i>N</i>⟩<sup>⊗21</sup>) ≤ <i>R</i>(7, 0) = 10,552 "
                "(all 10,552 terms pairwise distinct with nonzero coefficients).<br/>"
                "<b>(d) Non-asymptotic all-<i>m</i> bound and asymptotic exponents.</b> &nbsp;For <i>every</i> <i>m</i> ∈ ℕ "
                "(not only multiples of 21), "
                "<i>χ</i>(|<i>N</i>⟩<sup>⊗<i>m</i></sup>) ≤ <i>χ</i><sub>prod</sub>(|<i>N</i>⟩<sup>⊗<i>m</i></sup>) ≤ "
                "10552<sup>⌊<i>m</i>/21⌋</sup> · 2<sup>20</sup>. Consequently, taking "
                "lim sup<sub><i>m</i>→∞</sub> yields",
                st_thm,
            )],
            [Paragraph(
                "<i>γ</i><sub>N</sub> &nbsp;≤&nbsp; <i>γ</i><sub>N</sub><sup>prod</sup> &nbsp;≤&nbsp; "
                "log<sub>3</sub>(10552) / 21 &nbsp;≈&nbsp; 0.40154860 &nbsp;&lt;&nbsp; 0.401549,",
                thm_eq_st,
            )],
            [Paragraph(
                "with per-copy base 3<sup><i>γ</i><sub>N</sub></sup> ≤ 10552<sup>1/21</sup> ≈ 1.55448799 &lt; 1.554488 "
                "and base-2 exponent lim sup<sub><i>m</i>→∞</sub> (log<sub>2</sub> <i>χ</i><sub>prod</sub>(|<i>N</i>⟩<sup>⊗<i>m</i></sup>))/<i>m</i> "
                "≤ log<sub>2</sub>(10552)/21 ≈ 0.63643947 &lt; 0.636440.",
                st_thm,
            )],
        ],
        colWidths=[body_w],
    )
    thm_box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), HIGHLIGHT_BG),
        ("BOX", (0, 0), (-1, -1), 0.9, NAVY),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, 0), 6),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 6),
        ("TOPPADDING", (0, 1), (-1, -1), 0.5),
        ("BOTTOMPADDING", (0, 0), (-1, -2), 0.5),
    ]))
    story.append(thm_box)
    story.append(Spacer(1, 5))

    story.append(Paragraph(
        "<b>Proposition 2 (Global optimality of (7, 0) within the family; verified in exact integer Python).</b> "
        "Over all pairs (<i>t</i>, <i>s</i>) ∈ ℕ<sup>2</sup> with <i>m</i> = 3<i>t</i> + <i>s</i> ≥ 1, the ratio "
        "<i>R</i>(<i>t</i>, <i>s</i>)<sup>1/<i>m</i></sup> attains its unique global minimum at (<i>t</i>, <i>s</i>) = (7, 0). "
        "Indeed, exact cross-multiplication (10552<sup><i>m</i></sup> &lt; <i>R</i>(<i>t</i>, <i>s</i>)<sup>21</sup>) verifies "
        "all 1,749 competing pairs with 1 ≤ <i>m</i> ≤ 100. For <i>m</i> ≥ 101, setting <i>B</i> = 1.554488 "
        "(so 10552 &lt; <i>B</i><sup>21</sup>, <i>B</i><sup>3</sup> &lt; 4, and <i>B</i> &lt; 2), omitting the "
        "<i>u</i> ≤ 2 terms from ∑<sub><i>j</i>,<i>l</i></sub> <i>C</i>(<i>t</i>,<i>j</i>)<i>C</i>(<i>s</i>,<i>l</i>)3<sup><i>j</i></sup> = "
        "4<sup><i>t</i></sup>2<sup><i>s</i></sup> gives <i>R</i>(<i>t</i>, <i>s</i>) &gt; 4<sup><i>t</i></sup>2<sup><i>s</i></sup> "
        "− (<i>t</i> + <i>s</i> + 2)<sup>2</sup> 3<sup><i>t</i></sup> &gt; <i>B</i><sup>3<i>t</i>+<i>s</i></sup> "
        "(checked on all 34 pairs at the boundary <i>m</i> = 101 and monotone in both <i>t</i> and <i>s</i> thereafter).",
        st_body,
    ))

    # Build Table 1 programmatically from exact mpmath!
    g_pl = mp.log(36) / (8 * mp.log(3))
    rows_spec = [
        ("1", "base block", 2, "Lean ✓", "Labib & Russo [LR] (exact: χ = 2)", False),
        ("2", "R(0, 2)", 3, "Lean ✓", "Labib & Russo [LR] (exact: χ = 3)", False),
        ("3", "R(0, 3) / base", 4, "Lean ✓", "Labib & Russo [LR] (exact: χ = 4)", False),
        ("4*", "not R(t, s)", 7, "stabrank", "LR [LR] & Pullagurla [P26]; R(0,4)=8", False),
        ("5", "R(1, 2)", 10, "Lean ✓", "stabrank PR #171/#194 [SR]; [P26]", False),
        ("6", "R(1, 3) / 4×4", 16, "R(t, s)", "Labib–Russo & stabrank [SR]", False),
        ("7", "R(2, 1) / 4×7", 28, "R(t, s)", "matches 4 × 7 tensor bound", False),
        ("8", "R(2, 2)", 36, "Lean ✓", "Pullagurla [P26]; 1st Lean proof", False),
        ("9†", "R(2, 3)", 67, "R(t, s)", "note 4<sup>3</sup> = 64 beats R(2, 3) = 67", False),
        ("10", "R(3, 1)", 92, "Lean <font name='STIX'>✓</font>", "Pullagurla [P26]; 1st Lean proof", False),
        ("11", "R(3, 2)", 139, "R(t, s)", "new R(t, s) finite-copy bound", False),
        ("12", "R(4, 0)", 256, "R(t, s)", "equals 4<sup>4</sup> = 256 (3-copy tensor)", False),
        ("13", "R(4, 1)", 323, "Lean <font name='STIX'>✓</font>", "New — 1st beat over Pullagurla", False),
        ("15", "R(5, 0)", 835, "Lean <font name='STIX'>✓</font>", "New — beats stabrank (0.419181)", False),
        ("16", "R(5, 1)", 1211, "Lean <font name='STIX'>✓</font>", "New — beats Pullagurla", False),
        ("18", "R(6, 0)", 2881, "Lean <font name='STIX'>✓</font>", "New — beats Pullagurla", False),
        ("19", "R(6, 1)", 4790, "R(t, s)", "New — beats Pullagurla", False),
        ("21", "R(7, 0)", 10552, "Lean <font name='STIX'>✓</font>", "New — unique global optimum", True),
        ("24", "R(8, 0)", 40750, "R(t, s)", "New — curve turns back up", False),
    ]

    tbl_data = [[
        Paragraph("<i>m</i>", st_tbl_h),
        Paragraph("Source / (<i>t</i>, <i>s</i>)", st_tbl_h),
        Paragraph("Rank <i>r</i>", st_tbl_h),
        Paragraph("log<sub>3</sub>(<i>r</i>)/<i>m</i>", st_tbl_h),
        Paragraph("Base <i>r</i><sup>1/<i>m</i></sup>", st_tbl_h),
        Paragraph("log<sub>2</sub>(<i>r</i>)/<i>m</i>", st_tbl_h),
        Paragraph("Δ<i>γ</i> vs. [P26]", st_tbl_h),
        Paragraph("Status", st_tbl_h),
        Paragraph("Attribution / notes", ParagraphStyle("thl", parent=st_tbl_h, alignment=TA_LEFT)),
    ]]

    for m_lbl, src, rank, status, note, is_best in rows_spec:
        m_int = int(m_lbl.rstrip("*†"))
        g3_val = mp.log(rank) / (m_int * mp.log(3))
        g2_val = mp.log(rank) / (m_int * mp.log(2))
        b_val = mp.power(rank, mp.mpf(1) / m_int)
        delta = g3_val - g_pl
        d_str = "0.000000" if (m_int == 8 and rank == 36) else (
            f"−{float(-delta):.6f}" if delta < 0 else f"+{float(delta):.6f}"
        )
        wrap = (lambda s: f"<b>{s}</b>") if is_best else (lambda s: s)
        tbl_data.append([
            Paragraph(wrap(m_lbl), st_tbl_c),
            Paragraph(wrap(src), st_tbl_c),
            Paragraph(wrap(f"{rank:,}"), st_tbl_r),
            Paragraph(wrap(f"{float(g3_val):.8f}"), st_tbl_r),
            Paragraph(wrap(f"{float(b_val):.6f}"), st_tbl_r),
            Paragraph(wrap(f"{float(g2_val):.6f}"), st_tbl_r),
            Paragraph(wrap(d_str), st_tbl_r),
            Paragraph(wrap(status), st_tbl_c),
            Paragraph(wrap(note), st_tbl),
        ])

    col_ws = [0.33, 0.78, 0.50, 0.72, 0.62, 0.62, 0.66, 0.56, body_w / inch - 4.79]
    t1 = Table(tbl_data, colWidths=[c * inch for c in col_ws], repeatRows=1)
    t1_style = [
        ("LINEABOVE", (0, 0), (-1, 0), 1.0, RULE_DARK),
        ("LINEBELOW", (0, 0), (-1, 0), 0.65, RULE_DARK),
        ("LINEBELOW", (0, -1), (-1, -1), 1.0, RULE_DARK),
        ("BACKGROUND", (0, 0), (-1, 0), TINT_BG),
        ("TOPPADDING", (0, 0), (-1, -1), 1.65),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.65),
        ("LEFTPADDING", (0, 0), (-1, -1), 3.0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3.0),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]
    # Subtle zebra striping on alternating rows + highlight row for m=21 (index 18)
    for r_idx in range(1, len(tbl_data)):
        if r_idx == 18:
            t1_style.append(("BACKGROUND", (0, r_idx), (-1, r_idx), colors.HexColor("#FDECEC")))
            t1_style.append(("LINEABOVE", (0, r_idx), (-1, r_idx), 0.55, ACCENT))
            t1_style.append(("LINEBELOW", (0, r_idx), (-1, r_idx), 0.55, ACCENT))
        elif r_idx in (5, 8, 13):
            t1_style.append(("LINEABOVE", (0, r_idx), (-1, r_idx), 0.35, RULE_LIGHT))
        elif r_idx % 2 == 0:
            t1_style.append(("BACKGROUND", (0, r_idx), (-1, r_idx), colors.HexColor("#FAFBFD")))
    t1.setStyle(TableStyle(t1_style))

    story.append(Spacer(1, 2))
    story.append(t1)
    story.append(Paragraph(
        "<b>Table 1.</b> Selected product stabilizer-rank upper bounds for |<i>N</i>⟩<sup>⊗<i>m</i></sup> (50-digit precision rounded "
        "to shown decimals). “Lean ✓” denotes a concrete named theorem in <font name='Mono' size='6.9'>LeanProofs.NorrellProductFamily</font>; "
        "“R(t, s)” rows follow immediately by instantiating the universal theorem "
        "<font name='Mono' size='6.9'>norrell_prodStabRank_le t s</font>. "
        "*The entry <i>m</i> = 4, <i>r</i> = 7 is <i>not</i> produced by <i>R</i>(<i>t</i>, <i>s</i>) (it comes from [LR, P26] and is "
        "already Lean-verified in <font name='Mono' size='6.9'>LeanProofs.M4StabRank</font>; checked independently in our Python script). "
        "†At <i>m</i> = 9, cubing the <i>m</i> = 3 bound gives 4<sup>3</sup> = 64 &lt; <i>R</i>(2, 3) = 67. "
        "Note <i>R</i>(7, 0) = 10,552 also beats every submultiplicative tensor product of smaller entries in this table.",
        st_cap,
    ))

    story.append(Spacer(1, 3))
    fig_w = body_w * 0.89
    img = Image(FIG_OUT, width=fig_w, height=fig_w * (2.38 / 6.85))
    img.hAlign = "CENTER"
    story.append(img)
    story.append(Paragraph(
        "<b>Figure 1.</b> Per-copy base-3 stabilizer-rank exponent log<sub>3</sub> <i>R</i>(<i>t</i>, <i>s</i>)/<i>m</i> for "
        "<i>m</i> = 3<i>t</i> + <i>s</i> ≤ 27, separated by single-copy remainder <i>s</i> ∈ {0, 1, 2}. "
        "Deduplicated inclusion–exclusion carves a deep trough below both the <i>stabrank</i> PR #171/#194 baseline (0.41918) "
        "and Pullagurla’s <i>m</i> = 8 bound (0.40773), bottoming out at (<i>t</i>, <i>s</i>) = (7, 0) "
        "(<i>m</i> = 21, rank 10,552, <i>γ</i><sub>N</sub> ≈ 0.40154860) before rising back toward the naive pure-triple "
        "asymptote log<sub>3</sub>(4)/3 ≈ 0.420620 as <i>t</i> → ∞.",
        st_cap,
    ))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 3: Section 3 (Self-contained 3-step proof)
    # =========================================================================
    st_proof_body = ParagraphStyle(
        "proof_body", parent=st_body, fontSize=8.05, leading=12.4, spaceAfter=3.2,
    )
    story.append(Paragraph("3. &nbsp;Proof of Theorem 1 (three elementary steps)", st_h1))
    story.append(Paragraph(
        "Because |<i>N</i>⟩ = 6<sup>−1/2</sup> <i>A</i> with <i>A</i> = (1, 1, −2)<sup>⊤</sup>, it suffices to decompose "
        "the unnormalized vector <i>A</i><sup>⊗<i>m</i></sup> into <i>R</i>(<i>t</i>, <i>s</i>) scalar multiples of tensor "
        "products of single-qutrit stabilizer states, matching the canonical affine-flat quadratic-phase parametrization "
        "used in [SR]: |<i>σ</i>⟩ = ∑<sub><i>y</i> ∈ <b>F</b><sub>3</sub><sup><i>k</i></sup></sub> "
        "<i>ω</i><sup><i>Q</i>(<i>y</i>) + <i>ℓ</i>·<i>y</i></sup> |<i>x</i><sub>0</sub> + <i>Wy</i>⟩ "
        "with injective <i>W</i> : <b>F</b><sub>3</sub><sup><i>k</i></sup> → <b>F</b><sub>3</sub><sup><i>n</i></sup>.",
        st_proof_body,
    ))

    story.append(Paragraph("Step 1. &nbsp;Four single-qutrit stabilizer atoms", st_h2))
    story.append(Paragraph(
        "Set <i>B</i> := (−1, −1, −1)<sup>⊤</sup> and <i>P</i>(<i>k</i>) := <i>A</i> + <i>ω</i><sup><i>k</i></sup> <i>B</i> "
        "for <i>k</i> ∈ <b>F</b><sub>3</sub> = {0, 1, 2}. Using the mod-3 indicator polynomial "
        "[<i>y</i> = 2] ≡ 2<i>y</i><sup>2</sup> + <i>y</i> (mod 3) (which evaluates to 0, 0, 1 at <i>y</i> = 0, 1, 2) "
        "and the cyclotomic identity 1 + <i>ω</i> + <i>ω</i><sup>2</sup> = 0, each of the four vectors "
        "<i>B</i>, <i>P</i>(0), <i>P</i>(1), <i>P</i>(2) is a nonzero scalar multiple of a single-qutrit stabilizer state:",
        st_body,
    ))

    atom_rows = [
        [
            Paragraph("Atom", st_tbl_h),
            Paragraph("Amplitudes (<i>x</i> = 0, 1, 2)", st_tbl_h),
            Paragraph("Factored form", st_tbl_h),
            Paragraph("<i>k</i>", st_tbl_h),
            Paragraph("<i>x</i><sub>0</sub>", st_tbl_h),
            Paragraph("<i>W</i>", st_tbl_h),
            Paragraph("<i>Q</i>(<i>y</i>) + <i>ℓy</i> (mod 3)", st_tbl_h),
            Paragraph("Scalar ∈ ℤ[<i>ω</i>] \\ {0}", st_tbl_h),
        ],
        [
            Paragraph("<i>B</i>", st_tbl_c),
            Paragraph("(−1, −1, −1)", st_tbl_c),
            Paragraph("(−1) · (1, 1, 1)", st_tbl_c),
            Paragraph("1", st_tbl_c),
            Paragraph("[0]", st_tbl_c),
            Paragraph("[[1]]", st_tbl_c),
            Paragraph("0", st_tbl_c),
            Paragraph("−1", st_tbl_c),
        ],
        [
            Paragraph("<i>P</i>(0)", st_tbl_c),
            Paragraph("(0, 0, −3)", st_tbl_c),
            Paragraph("(−3) · |2⟩", st_tbl_c),
            Paragraph("0", st_tbl_c),
            Paragraph("[2]", st_tbl_c),
            Paragraph("[]", st_tbl_c),
            Paragraph("— (point flat)", st_tbl_c),
            Paragraph("−3", st_tbl_c),
        ],
        [
            Paragraph("<i>P</i>(1)", st_tbl_c),
            Paragraph("(1−<i>ω</i>, 1−<i>ω</i>, −2−<i>ω</i>)", st_tbl_c),
            Paragraph("(1−<i>ω</i>) · (1, 1, <i>ω</i><sup>2</sup>)", st_tbl_c),
            Paragraph("1", st_tbl_c),
            Paragraph("[0]", st_tbl_c),
            Paragraph("[[1]]", st_tbl_c),
            Paragraph("<i>y</i><sup>2</sup> + 2<i>y</i> ≡ 2[<i>y</i>=2]", st_tbl_c),
            Paragraph("1 − <i>ω</i>", st_tbl_c),
        ],
        [
            Paragraph("<i>P</i>(2)", st_tbl_c),
            Paragraph("(1−<i>ω</i><sup>2</sup>, 1−<i>ω</i><sup>2</sup>, −2−<i>ω</i><sup>2</sup>)", st_tbl_c),
            Paragraph("(1−<i>ω</i><sup>2</sup>) · (1, 1, <i>ω</i>)", st_tbl_c),
            Paragraph("1", st_tbl_c),
            Paragraph("[0]", st_tbl_c),
            Paragraph("[[1]]", st_tbl_c),
            Paragraph("2<i>y</i><sup>2</sup> + <i>y</i> ≡ [<i>y</i>=2]", st_tbl_c),
            Paragraph("1 − <i>ω</i><sup>2</sup> = 2 + <i>ω</i>", st_tbl_c),
        ],
    ]
    at_tbl = Table(
        atom_rows,
        colWidths=[0.50*inch, 1.50*inch, 1.18*inch, 0.28*inch, 0.36*inch, 0.44*inch, 1.48*inch, body_w - 5.74*inch],
    )
    at_tbl.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (-1, 0), 0.9, RULE_DARK),
        ("LINEBELOW", (0, 0), (-1, 0), 0.6, RULE_DARK),
        ("LINEBELOW", (0, -1), (-1, -1), 0.9, RULE_DARK),
        ("BACKGROUND", (0, 0), (-1, 0), TINT_BG),
        ("TOPPADDING", (0, 0), (-1, -1), 2.8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.8),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(at_tbl)
    story.append(Spacer(1, 3))
    story.append(Paragraph(
        "The two arithmetic checks at <i>x</i> = 2 are immediate: "
        "(1 − <i>ω</i>)<i>ω</i><sup>2</sup> = <i>ω</i><sup>2</sup> − 1 = (−1 − <i>ω</i>) − 1 = −2 − <i>ω</i>, and "
        "(1 − <i>ω</i><sup>2</sup>)<i>ω</i> = <i>ω</i> − 1 = −2 − <i>ω</i><sup>2</sup>. "
        "In particular, <i>A</i> = <i>P</i>(0) − <i>B</i> immediately proves <i>χ</i><sub>prod</sub>(|<i>N</i>⟩) ≤ 2.",
        st_body,
    ))

    story.append(Paragraph("Step 2. &nbsp;Triple-copy phase averaging", st_h2))
    story.append(Paragraph(
        "For each <i>k</i> ∈ <b>F</b><sub>3</sub>, define the three-qutrit twisted superposition "
        "Ψ<sub>3</sub>(<i>k</i>) := <i>A</i><sup>⊗3</sup> + <i>ω</i><sup><i>k</i></sup> <i>B</i><sup>⊗3</sup>. "
        "Averaging <i>P</i>(<i>u</i>) ⊗ <i>P</i>(<i>u</i>) ⊗ <i>P</i>(<i>u</i> + <i>k</i>) over <i>u</i> ∈ <b>F</b><sub>3</sub> "
        "cancels all terms of degree 1 or 2 in <i>ω</i><sup><i>u</i></sup> (because "
        "1 + <i>ω</i> + <i>ω</i><sup>2</sup> = 1 + <i>ω</i><sup>2</sup> + <i>ω</i> = 0), leaving only degrees 0 and 3:",
        st_body,
    ))
    story.append(Paragraph(
        "Ψ<sub>3</sub>(<i>k</i>) &nbsp;=&nbsp; <i>A</i><sup>⊗3</sup> + <i>ω</i><sup><i>k</i></sup> <i>B</i><sup>⊗3</sup> "
        "&nbsp;=&nbsp; <font size='9.5'>(1/3)</font> ∑<sub><i>u</i> ∈ <b>F</b><sub>3</sub></sub> "
        "<i>P</i>(<i>u</i>) ⊗ <i>P</i>(<i>u</i>) ⊗ <i>P</i>(<i>u</i> + <i>k</i>).",
        st_eq,
    ))
    story.append(Paragraph(
        "Thus every Ψ<sub>3</sub>(<i>k</i>) expands into exactly <b>3</b> pure product stabilizer states (with uniform "
        "coefficient 1/3). Taking <i>k</i> = 0 immediately gives "
        "<i>A</i><sup>⊗3</sup> = Ψ<sub>3</sub>(0) − <i>B</i><sup>⊗3</sup>, recovering <i>χ</i><sub>prod</sub>(|<i>N</i>⟩<sup>⊗3</sup>) ≤ 4 [LR].",
        st_body,
    ))

    story.append(Paragraph("Step 3. &nbsp;Outer phase average, inclusion–exclusion deduplication, and term count", st_h2))
    story.append(Paragraph(
        "Given <i>t</i>, <i>s</i> ∈ ℕ with <i>m</i> = 3<i>t</i> + <i>s</i>, partition the <i>m</i> qutrits into "
        "<i>n</i> := <i>t</i> + <i>s</i> blocks: <i>t</i> triples (for <i>i</i> &lt; <i>t</i>) with "
        "(<i>X</i><sub><i>i</i></sub>, <i>Y</i><sub><i>i</i></sub>) := (<i>A</i><sup>⊗3</sup>, <i>B</i><sup>⊗3</sup>) "
        "and <i>s</i> singles (for <i>t</i> ≤ <i>i</i> &lt; <i>n</i>) with "
        "(<i>X</i><sub><i>i</i></sub>, <i>Y</i><sub><i>i</i></sub>) := (<i>A</i>, <i>B</i>). "
        "Write <i>Z</i><sub><i>i</i></sub>(<i>k</i>) := <i>X</i><sub><i>i</i></sub> + <i>ω</i><sup><i>k</i></sup> <i>Y</i><sub><i>i</i></sub> "
        "(so <i>Z</i><sub><i>i</i></sub>(<i>k</i>) = Ψ<sub>3</sub>(<i>k</i>) on triple blocks and <i>P</i>(<i>k</i>) on single blocks). "
        "Applying the discrete Fourier orthogonality (1/3) ∑<sub><i>k</i>∈<b>F</b><sub>3</sub></sub> <i>ω</i><sup><i>k</i>|<i>S</i>|</sup> = "
        "<b>1</b>[3 | |<i>S</i>|] to the expansion of ⨂<sub><i>i</i>=0</sub><sup><i>n</i>−1</sup> (<i>X</i><sub><i>i</i></sub> + "
        "<i>ω</i><sup><i>k</i></sup> <i>Y</i><sub><i>i</i></sub>) isolates all subsets <i>S</i> ⊆ [<i>n</i>] of size divisible by 3:",
        st_body,
    ))
    story.append(Paragraph(
        "<i>A</i><sup>⊗<i>m</i></sup> &nbsp;=&nbsp; ⨂<sub><i>i</i>∈[<i>n</i>]</sub> <i>X</i><sub><i>i</i></sub> "
        "&nbsp;=&nbsp; <font size='9.5'>(1/3)</font> ∑<sub><i>k</i>∈<b>F</b><sub>3</sub></sub> "
        "⨂<sub><i>i</i>∈[<i>n</i>]</sub> <i>Z</i><sub><i>i</i></sub>(<i>k</i>) "
        "&nbsp;−&nbsp; ∑<sub><i>S</i>⊆[<i>n</i>],&nbsp; |<i>S</i>|≥3,&nbsp; 3 | |<i>S</i>|</sub> "
        "<font size='9.8'>(</font>⨂<sub><i>i</i>∉<i>S</i></sub> <i>X</i><sub><i>i</i></sub><font size='9.8'>)</font> "
        "<font size='9.8'>(</font>⨂<sub><i>i</i>∈<i>S</i></sub> <i>Y</i><sub><i>i</i></sub><font size='9.8'>)</font>.",
        st_eq,
    ))
    story.append(Paragraph(
        "For <i>n</i> ≤ 2 (e.g. <i>m</i> = 2, (<i>t</i>, <i>s</i>) = (0, 2)), the correction sum is empty and we obtain 3 terms. "
        "For <i>n</i> ≥ 3, substitute <i>X</i><sub><i>i</i></sub> = <i>Z</i><sub><i>i</i></sub>(0) − <i>Y</i><sub><i>i</i></sub> "
        "in every factor <i>i</i> ∉ <i>S</i> of the correction sum and expand over <i>U</i> ⊆ [<i>n</i>] \\ <i>S</i>. "
        "Setting <i>T</i> := <i>S</i> ∪ <i>U</i> (so <i>S</i> ⊆ <i>T</i> and |<i>U</i>| = |<i>T</i>| − |<i>S</i>|) and "
        "interchanging summation gathers all contributions with the same block pattern <i>T</i> into a single monomial:",
        st_body,
    ))
    story.append(Paragraph(
        "− ∑<sub><i>S</i>⊆[<i>n</i>], |<i>S</i>|≥3, 3 | |<i>S</i>|</sub> "
        "⨂<sub><i>i</i>∉<i>S</i></sub> (<i>Z</i><sub><i>i</i></sub>(0) − <i>Y</i><sub><i>i</i></sub>) "
        "⨂<sub><i>i</i>∈<i>S</i></sub> <i>Y</i><sub><i>i</i></sub> "
        "&nbsp;=&nbsp; ∑<sub><i>T</i>⊆[<i>n</i>], |<i>T</i>|≥3</sub> <i>c</i>(|<i>T</i>|) "
        "<font size='9.8'>(</font>⨂<sub><i>i</i>∉<i>T</i></sub> <i>Z</i><sub><i>i</i></sub>(0)<font size='9.8'>)</font> "
        "<font size='9.8'>(</font>⨂<sub><i>i</i>∈<i>T</i></sub> <i>Y</i><sub><i>i</i></sub><font size='9.8'>)</font>,",
        st_eq,
    ))
    story.append(Paragraph(
        "where the integer inclusion–exclusion coefficient depends only on <i>u</i> = |<i>T</i>|:",
        st_body,
    ))
    story.append(Paragraph(
        "<i>c</i>(<i>u</i>) &nbsp;:=&nbsp; − ∑<sub>3 ≤ <i>k</i> ≤ <i>u</i>,&nbsp; 3 | <i>k</i></sub> "
        "<i>C</i>(<i>u</i>, <i>k</i>) (−1)<sup><i>u</i>−<i>k</i></sup>, "
        "&nbsp;&nbsp;&nbsp;&nbsp; <i>c</i>(0..10) = (0, 0, 0, −1, 4, −10, 19, −28, 28, −1, −80).",
        st_eq,
    ))
    story.append(Paragraph(
        "<i>Crucial note on why deduplication matters:</i> expanding each weight-3 cross term separately without merging "
        "shared subsets <i>T</i> repeats higher-weight patterns (such as <i>B</i><sup>⊗<i>m</i></sup>) exponentially many times. "
        "Pullagurla [P26] hand-canceled the <i>n</i> = 4 case (|<i>S</i>| = 3 plus one <i>B</i><sup>⊗<i>m</i></sup> remainder, "
        "giving 27 + 8 + 1 = 36 at <i>m</i> = 8 and 81 + 10 + 1 = 92 at <i>m</i> = 10). Merging over all <i>T</i> ⊆ [<i>n</i>] "
        "with |<i>T</i>| ≥ 3 works uniformly for every <i>n</i>.",
        st_body,
    ))
    story.append(Paragraph(
        "<b>Counting terms.</b> Now expand every remaining triple block Ψ<sub>3</sub>(<i>k</i>) into 3 pure product stabilizer "
        "states via Step 2 (while single blocks <i>P</i>(<i>k</i>) and dropped blocks <i>B</i><sup>⊗3</sup>, <i>B</i> are already "
        "single pure product states). Every term in the outer sum carries <i>t</i> triple blocks and thus expands into "
        "3<sup><i>t</i></sup> terms; summing over <i>k</i> ∈ <b>F</b><sub>3</sub> yields <b>3<sup><i>t</i>+1</sup></b> terms "
        "(each with coefficient 3<sup>−(<i>t</i>+1)</sup>). In the correction sum, indexing <i>T</i> by the numbers "
        "<i>j</i> = |{<i>i</i> &lt; <i>t</i> : <i>i</i> ∉ <i>T</i>}| of surviving triples and "
        "<i>l</i> = |{<i>r</i> &lt; <i>s</i> : <i>t</i> + <i>r</i> ∉ <i>T</i>}| of surviving singles gives "
        "|<i>T</i>| = (<i>t</i> − <i>j</i>) + (<i>s</i> − <i>l</i>) ≥ 3, <i>C</i>(<i>t</i>, <i>j</i>) <i>C</i>(<i>s</i>, <i>l</i>) "
        "choices of <i>T</i>, and 3<sup><i>j</i></sup> pure product terms per <i>T</i> (each with coefficient "
        "<i>c</i>(|<i>T</i>|) · 3<sup>−<i>j</i></sup>). Clearing the common denominator 3<sup><i>t</i>+1</sup> makes "
        "every coefficient an exact integer in ℤ multiplying a product of the four atoms. Summing gives <i>R</i>(<i>t</i>, <i>s</i>), "
        "proving <b>(a)</b>. (Since every outer term uses only <i>P</i>(·) atoms while every correction term places <i>B</i> "
        "on <i>T</i> ≠ ∅, the outer and correction blocks never overlap.)",
        st_body,
    ))
    story.append(Paragraph(
        "<b>Pure-triple closed form (b).</b> When <i>s</i> = 0 and <i>t</i> ≥ 3, summing <i>C</i>(<i>t</i>, <i>j</i>) 3<sup><i>j</i></sup> "
        "over 0 ≤ <i>j</i> ≤ <i>t</i> − 3 equals (3 + 1)<sup><i>t</i></sup> minus the three omitted terms "
        "<i>j</i> = <i>t</i>, <i>t</i> − 1, <i>t</i> − 2: "
        "<i>R</i>(<i>t</i>, 0) = 3<sup><i>t</i>+1</sup> + 4<sup><i>t</i></sup> − [3<sup><i>t</i></sup> + "
        "<i>t</i> · 3<sup><i>t</i>−1</sup> + ½<i>t</i>(<i>t</i> − 1) · 3<sup><i>t</i>−2</sup>]. "
        "Multiplying by 2 and factoring out 3<sup><i>t</i>−2</sup> yields "
        "(54 − 18 − 6<i>t</i> − <i>t</i>(<i>t</i> − 1)) · 3<sup><i>t</i>−2</sup> = "
        "(36 − 5<i>t</i> − <i>t</i><sup>2</sup>) · 3<sup><i>t</i>−2</sup> = "
        "−(<i>t</i> + 9)(<i>t</i> − 4) · 3<sup><i>t</i>−2</sup>, so "
        "2<i>R</i>(<i>t</i>, 0) = 2 · 4<sup><i>t</i></sup> − (<i>t</i> + 9)(<i>t</i> − 4)3<sup><i>t</i>−2</sup>. "
        "At <i>t</i> = 7 (<i>m</i> = 21): <i>R</i>(7, 0) = 4<sup>7</sup> − ½(16)(3)(3<sup>5</sup>) = 16,384 − 5,832 = <b>10,552</b>, "
        "saving 35.6% of the naive 4<sup>7</sup> terms. For large <i>t</i>, the ratio "
        "(<i>t</i> + 9)(<i>t</i> − 4) (3/4)<sup><i>t</i></sup> decays exponentially, explaining why "
        "log<sub>3</sub> <i>R</i>(<i>t</i>, 0)/(3<i>t</i>) dips below log<sub>3</sub>(4)/3 ≈ 0.420620 for <i>t</i> ≥ 5, "
        "reaches its minimum at <i>t</i> = 7, and climbs back toward log<sub>3</sub>(4)/3 as <i>t</i> → ∞.",
        st_body,
    ))
    story.append(Paragraph(
        "<b>All-<i>m</i> bound and exact integer certificates (d).</b> For any <i>m</i> ∈ ℕ, write "
        "<i>m</i> = 21<i>q</i> + <i>r</i> with <i>q</i> = ⌊<i>m</i>/21⌋ and 0 ≤ <i>r</i> ≤ 20. By submultiplicativity "
        "of <i>χ</i><sub>prod</sub>, <i>χ</i><sub>prod</sub>(|<i>N</i>⟩<sup>⊗21</sup>) ≤ 10,552, and "
        "<i>χ</i><sub>prod</sub>(|<i>N</i>⟩) ≤ 2, we get "
        "<i>χ</i>(|<i>N</i>⟩<sup>⊗<i>m</i></sup>) ≤ <i>χ</i><sub>prod</sub>(|<i>N</i>⟩<sup>⊗<i>m</i></sup>) ≤ "
        "10552<sup><i>q</i></sup> · 2<sup><i>r</i></sup> ≤ 10552<sup><i>q</i></sup> · 2<sup>20</sup>. "
        "For every <i>m</i> ≥ 1 and base <i>b</i> ∈ {2, 3}, taking log<sub><i>b</i></sub> and using 21<i>q</i> ≤ <i>m</i> gives "
        "(log<sub><i>b</i></sub> <i>χ</i><sub>prod</sub>(|<i>N</i>⟩<sup>⊗<i>m</i></sup>))/<i>m</i> ≤ "
        "log<sub><i>b</i></sub>(10552)/21 + (20 log<sub><i>b</i></sub> 2)/<i>m</i>. "
        "For any <i>ε</i> &gt; 0, choosing <i>m</i> ≥ max(⌈(20 log<sub><i>b</i></sub> 2)/<i>ε</i>⌉, 1) proves "
        "lim sup<sub><i>m</i>→∞</sub> ≤ log<sub><i>b</i></sub>(10552)/21. "
        "Finally, numerical bounds follow without floating-point arithmetic from five exact integer inequalities "
        "checked by Lean’s kernel (plus 3<sup>2749</sup> &lt; 10552<sup>326</sup> for the lower bracket 0.401548):",
        st_proof_body,
    ))
    story.append(Paragraph(
        "2<sup>1054</sup> &lt; 3<sup>665</sup> &nbsp;(⇒ <i>γ</i><sub>8</sub> &lt; 0.407733), &nbsp;&nbsp;&nbsp; "
        "10552<sup>289</sup> &lt; 3<sup>2437</sup> &nbsp;(⇒ <i>γ</i><sub>21</sub> &lt; 0.401549), &nbsp;&nbsp;&nbsp; "
        "10552<sup>397</sup> &lt; 2<sup>5306</sup> &nbsp;(⇒ log<sub>2</sub>/21 &lt; 0.636440),<br/>"
        "10552 · 10<sup>126</sup> &lt; 1554488<sup>21</sup> &nbsp;(⇒ base &lt; 1.554488), &nbsp;&nbsp;&nbsp; "
        "36<sup>5</sup> &lt; 10<sup>8</sup>, &nbsp; 323<sup>8</sup> &lt; 36<sup>13</sup>, &nbsp; "
        "10552<sup>13</sup> &lt; 323<sup>21</sup>, &nbsp; 10552<sup>8</sup> &lt; 36<sup>21</sup>. &nbsp;&nbsp; □",
        st_eq,
    ))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 4: Section 4 (Verification), Section 5 (Scope & AI), References
    # =========================================================================
    story.append(Paragraph("4. &nbsp;Machine-checked Lean 4 and independent Python verification", st_h1))
    story.append(Paragraph(
        "The proof of Theorem 1 is formalized in a single self-contained Lean 4 module, "
        "<font name='Mono' size='7.6'>LeanProofs/NorrellProductFamily.lean</font> "
        f"({lean_lines:,} lines, {lean_bytes:,} bytes), dropped into an unmodified checkout of "
        "<font name='Mono' size='7.6'>unitaryfoundation/stabrank</font> at commit "
        "<font name='Mono' size='7.6'>f8b92ba73075de7b5b7e0ef1a1719ea0efb205a7</font> "
        "(7 December 2026) under its pinned toolchain <font name='Mono' size='7.6'>leanprover/lean4:v4.29.1</font> "
        "and Mathlib <font name='Mono' size='7.6'>v4.29.1</font>. Zero upstream files were edited. "
        "Every theorem links directly to <i>stabrank</i>’s own <font name='Mono' size='7.6'>norrellVec</font>, "
        "<font name='Mono' size='7.6'>stabRankP 3</font>, and concrete <font name='Mono' size='7.6'>IsStab</font> "
        "predicates, and strengthens them to a concrete pure-product predicate "
        "<font name='Mono' size='7.6'>IsProdStab3</font> together with a proof "
        "<font name='Mono' size='7.6'>IsProdStab3.toIsStabP</font> that every product of single-qutrit stabilizer states "
        "is a valid multi-qutrit stabilizer state.",
        st_body,
    ))

    # Table 2: Key Lean 4 declarations
    lean_rows = [
        [
            Paragraph("Lean declaration (<font name='Mono' size='6.9'>StabRank.*</font>)", ParagraphStyle("lh", parent=st_tbl_h, alignment=TA_LEFT)),
            Paragraph("Statement checked by Lean 4.29.1 kernel", ParagraphStyle("lh2", parent=st_tbl_h, alignment=TA_LEFT)),
            Paragraph("Axioms", st_tbl_h),
        ],
        ["IsProdStab3.toIsStabP", "Every tensor product of single-qutrit <font name='Mono' size='6.2'>IsStabP 3</font> states satisfies <font name='Mono' size='6.2'>IsStabP 3</font>", "std only"],
        ["NorrellProduct.norB_isStabP / norP_isStabP", "<i>B</i>, <i>P</i>(0), <i>P</i>(1), <i>P</i>(2) satisfy <font name='Mono' size='6.2'>IsStabP 3</font> via explicit (<i>k</i>, <i>x</i><sub>0</sub>, <i>W</i>, <i>Q</i>, <i>ℓ</i>)", "std only"],
        ["NorrellProduct.triple_phase_avg", "3·(<i>A</i><sup>⊗3</sup> + <i>ω</i><sup><i>k</i></sup><i>B</i><sup>⊗3</sup>) = ∑<sub><i>u</i></sub> <i>P</i>(<i>u</i>) ⊗ <i>P</i>(<i>u</i>) ⊗ <i>P</i>(<i>u</i>+<i>k</i>) for all <i>k</i>, <i>x</i>", "std only"],
        ["NorrellProduct.norrellVec_eq_sum", "|<i>N</i>⟩<sup>⊗(3<i>t</i>+<i>s</i>)</sup> equals the explicit <i>R</i>(<i>t</i>, <i>s</i>)-term product stabilizer sum", "std only"],
        ["NorrellProduct.norrellProdBound_pure_triple", "∀ <i>t</i> ≥ 3, &nbsp;2·<i>R</i>(<i>t</i>, 0) = 2·4<sup><i>t</i></sup> − (<i>t</i>+9)(<i>t</i>−4)·3<sup><i>t</i>−2</sup>", "std only"],
        ["norrell_prodStabRank_le / _stabRankP_le / _stabRank_le", "∀ <i>t</i>, <i>s</i>, &nbsp;<i>χ</i><sub>prod</sub>, <font name='Mono' size='6.2'>stabRankP 3</font>, and <font name='Mono' size='6.2'>IsStab</font> rank of |<i>N</i>⟩<sup>⊗(3<i>t</i>+<i>s</i>)</sup> ≤ <i>R</i>(<i>t</i>, <i>s</i>)", "std only"],
        ["norrell_m1 / m2 / m3 / m5 / m8 / m10 / m13..m21_*", "Concrete bounds: 2, 3, 4, 10, 36, 92, 323, 835, 1211, 2881, 10552", "std only"],
        ["norrell_prodStabRank_le_all / _stabRankP_le_all", "∀ <i>m</i> ∈ ℕ, &nbsp;<i>χ</i>(|<i>N</i>⟩<sup>⊗<i>m</i></sup>) ≤ <i>χ</i><sub>prod</sub>(|<i>N</i>⟩<sup>⊗<i>m</i></sup>) ≤ 10552<sup>⌊<i>m</i>/21⌋</sup> · 2<sup>20</sup>", "std only"],
        ["gammaNorrell_lt / gammaNorrellProd_lt", "<font name='Mono' size='6.2'>Filter.limsup</font> (log<sub>3</sub> <i>χ</i> / <i>m</i>) &lt; 401549 / 1000000 (all <i>m</i>)", "std only"],
        ["gammaNorrell_le_gammaNorrellProd", "Ordering <i>γ</i><sub>N</sub> ≤ <i>γ</i><sub>N</sub><sup>prod</sup> across all <i>m</i> ∈ ℕ", "std only"],
        ["gammaNorrellProd_base2_lt / base_m21_lt", "Base-2 lim sup &lt; 636440/10<sup>6</sup>; &nbsp;10552 &lt; (1554488/10<sup>6</sup>)<sup>21</sup>", "std only"],
    ]
    t2_data = [lean_rows[0]] + [
        [
            Paragraph(f"<font name='Mono' size='6.35'>{r[0]}</font>", st_tbl),
            Paragraph(r[1], ParagraphStyle("ts", parent=st_tbl, fontSize=6.85, leading=8.15)),
            Paragraph(r[2], ParagraphStyle("tc", parent=st_tbl_c, fontSize=6.75)),
        ]
        for r in lean_rows[1:]
    ]
    t2 = Table(t2_data, colWidths=[2.58 * inch, body_w - 3.18 * inch, 0.60 * inch])
    t2.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (-1, 0), 0.9, RULE_DARK),
        ("LINEBELOW", (0, 0), (-1, 0), 0.6, RULE_DARK),
        ("LINEBELOW", (0, -1), (-1, -1), 0.9, RULE_DARK),
        ("BACKGROUND", (0, 0), (-1, 0), TINT_BG),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#FAFBFD")]),
        ("TOPPADDING", (0, 0), (-1, -1), 0.9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0.9),
        ("LEFTPADDING", (0, 0), (-1, -1), 3.0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3.0),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(t2)
    story.append(Paragraph(
        "<b>Table 2.</b> Selected theorems in <font name='Mono' size='6.8'>LeanProofs.NorrellProductFamily</font>. "
        "“std only” means <font name='Mono' size='6.8'>#print axioms</font> prints only subsets of "
        "<font name='Mono' size='6.8'>[propext, Classical.choice, Quot.sound]</font> — zero "
        "<font name='Mono' size='6.8'>sorryAx</font>, zero <font name='Mono' size='6.8'>Lean.ofReduceBool</font>, "
        "and zero <font name='Mono' size='6.8'>Lean.trustCompiler</font> across all 46 audited declarations.",
        st_cap,
    ))

    receipt_txt = (
        f"File: LeanProofs/NorrellProductFamily.lean  ({lean_lines} lines, {lean_bytes} bytes)\n"
        f"SHA-256: {lean_sha}\n"
        "Upstream: github.com/unitaryfoundation/stabrank @ f8b92ba73075de7b5b7e0ef1a1719ea0efb205a7\n"
        "Command:  lake build LeanProofs.NorrellProductFamily\n"
        "Result:   Built LeanProofs.NorrellProductFamily (4.4s; 5.922s wall) | 3318 jobs | exit 0 | 0 module warnings\n"
        "Axioms:   46/46 declarations depend only on [propext, Classical.choice, Quot.sound]\n"
        "Scan:     grep -nE '\\b(sorry|admit|axiom|native_decide)\\b' -> 0 code hits (doc comment line 20 only)"
    )
    rec_tbl = Table([[Paragraph(receipt_txt.replace("\n", "<br/>"), st_mono_box)]], colWidths=[body_w])
    rec_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CODE_BG),
        ("BOX", (0, 0), (-1, -1), 0.6, RULE_LIGHT),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 3.2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.2),
    ]))
    story.append(rec_tbl)
    story.append(Spacer(1, 2.5))

    story.append(Paragraph("Independent zero-float Python verification", st_h2))
    story.append(Paragraph(
        "To eliminate any risk of a specification typo in our reading of the Lean definitions, we ran two independent checks: "
        "<b>(1) Standalone <font name='Mono' size='7.5'>verify_norrell_product_family.py</font></b> (Python 3.9 standard library "
        "only, zero external dependencies, zero floating-point operations; passes in 1.82 s): verifies the four single-qutrit "
        "stabilizer parametrisations; checks all 81 entries of the triple average and the universal binomial inversion for "
        "<i>u</i> = 0..16; verifies <i>all</i> 3<sup><i>m</i></sup> amplitudes exhaustively in exact ℤ[<i>ω</i>] for "
        "<i>m</i> = 1 (3), 2 (9), 3 (27), 4 (81, Labib–Russo 7-term formula), 5 (243), 8 (6,561), and 10 (59,049); "
        "verifies all 3<sup><i>m</i></sup> amplitudes via lossless exact symmetry-orbit partitioning for "
        "<i>m</i> = 11, 12, 13, 15, 16, 18, 19, 21 (120 orbits = 10,460,353,203 states), and 24 (165 orbits = 282,429,536,481 states); "
        "materializes all 10,552 explicit 21-qutrit product terms, confirming pairwise distinctness, nonzero integer coefficients, "
        "and exact agreement on 64 deterministic seeded raw <b>F</b><sub>3</sub><sup>21</sup> probes (covering every 2-digit weight 0..21); "
        "checks Proposition 2 (all 1,750 pairs with <i>m</i> ≤ 100 plus <i>m</i> = 101 tail); audits "
        "<font name='Mono' size='7.5'>N-m5-upper-10.json</font>; and asserts that 6 corrupted-witness negative controls are all rejected. "
        "<b>(2) Upstream <i>stabrank</i> pipeline:</b> draft submission files "
        "<font name='Mono' size='7.5'>N-m8-upper-36.json</font> (67 KiB, explicit 36-term witness + Lean link) and "
        "<font name='Mono' size='7.5'>N-m10-upper-92.json</font> (1.1 KiB, Lean-backed) both pass "
        "<font name='Mono' size='7.5'>validate_bounds.py</font> (<font name='Mono' size='7.4'>2 of 2 valid</font>), and "
        "<font name='Mono' size='7.5'>stabrank_verify.py</font> passes <font name='Mono' size='7.5'>N-m8-upper-36.json</font> at "
        "<font name='Mono' size='7.4'>tier=verified</font> (“36 stabilizer terms reproduce |N&gt;^{ot 8}, checked symbolically”, 8.36 s). "
        "Full receipt logs are included in the companion Zenodo archive.",
        st_body,
    ))

    story.append(Paragraph("5. &nbsp;Scope, limitations, and AI disclosure", st_h1))
    story.append(Paragraph(
        "<b>What is and is not formalized in Lean.</b> Theorem 1 (parts a–d, including all-<i>m</i> "
        "<font name='Mono' size='7.5'>gammaNorrell_lt</font>) is completely verified by Lean 4.29.1. "
        "Two secondary claims are verified only in exact-integer Python, not Lean: Proposition 2 (global optimality of (7, 0) "
        "among all (<i>t</i>, <i>s</i>) pairs) and the pure-product structural check on "
        "<font name='Mono' size='7.5'>N-m5-upper-10.json</font>. In addition, the companion classical simulation consequences "
        "of improved qutrit stabilizer rank follow from standard stabilizer-rank algorithms [BSS, QPG] and are not re-proved here "
        "so that every headline theorem in this note remains 100% machine-checked. Whether entangled multi-qutrit stabilizer "
        "factors or higher-order phase averaging over larger finite fields can lower <i>γ</i><sub>N</sub> below 0.40154860 "
        "remains open. Similarly, the gap to the best known lower bounds (<i>χ</i>(|<i>N</i>⟩<sup>⊗10</sup>) ≥ 9 in [SR]) "
        "remains wide.",
        st_body,
    ))
    story.append(Paragraph(
        "<b>AI-harness disclosure.</b> The generalized deduplicated inclusion–exclusion formula <i>R</i>(<i>t</i>, <i>s</i>) "
        "was originally surfaced inside an isolated local CPU research workflow run by the author, and substantial portions of "
        "the text, Lean 4 formalization, and verification scripts were drafted with AI assistance under the author’s direction. "
        "No AI claim was accepted without independent verification by the Lean 4.29.1 kernel and exact zero-float arithmetic. "
        "All source code, witness files, and verification receipts are released in the companion Zenodo archive so that any "
        "reader can re-check every claim from scratch. This preprint has not been peer reviewed.",
        st_body,
    ))

    story.append(Paragraph("References", st_h1))
    refs = [
        ("[BSS]", "S. Bravyi, G. Smith, and J. A. Smolin, <i>Trading classical and quantum computational resources</i>, Phys. Rev. X <b>6</b> (2016), 021043. doi:10.1103/PhysRevX.6.021043."),
        ("[G]", "D. Gross, <i>Hudson’s theorem for finite-dimensional quantum systems</i>, J. Math. Phys. <b>47</b> (2006), 122107. doi:10.1063/1.2393152."),
        ("[HDM]", "E. Hostens, J. Dehaene, and B. De Moor, <i>Stabilizer states and Clifford operations for systems of arbitrary dimensions and modular arithmetic</i>, Phys. Rev. A <b>71</b> (2005), 042315. doi:10.1103/PhysRevA.71.042315."),
        ("[HV]", "M. Howard and J. Vala, <i>Qudit versions of the qubit π/8 gate</i>, Phys. Rev. A <b>86</b> (2012), 022316. doi:10.1103/PhysRevA.86.022316."),
        ("[KS]", "L. Kocia and M. Sarovar, <i>Classical simulation of quantum circuits using fewer Gaussian eliminations</i>, Phys. Rev. A <b>103</b> (2021), 022603. doi:10.1103/PhysRevA.103.022603."),
        ("[LR]", "F. Labib and V. Russo, <i>Stabilizer rank bounds for magic-state orbits</i>, arXiv:2605.28586v1 (May 2026)."),
        ("[LZ]", "Y. Liu and H. Zhou, <i>Exponential lower bounds on exact stabilizer rank of magic states</i>, arXiv:2612.02236v1 (2026)."),
        ("[P26]", "A. R. Pullagurla, <i>A 36-term product stabilizer decomposition of eight copies of the qutrit Norrell state, and γ</i><sub>N</sub> ≤ (1 + log<sub>3</sub> 2)/4, Zenodo preprint, 4 December 2026. doi:10.5281/zenodo.24829791 (concept doi:10.5281/zenodo.24829790)."),
        ("[QPG]", "H. Qassim, H. Pashayan, and D. Gosset, <i>Improved upper bounds on the stabilizer rank of magic states</i>, Quantum <b>5</b> (2021), 606. doi:10.22331/q-2021-12-20-606 (arXiv:2106.07740)."),
        ("[SR]", "Unitary Foundation, <i>stabrank: tools for stabilizer-rank bounds on quantum magic states</i>, https://github.com/unitaryfoundation/stabrank, commit <font name='Mono' size='6.8'>f8b92ba</font> (accessed 8 December 2026); includes PR #171 (17 Oct 2026) and PR #194 (15 Nov 2026)."),
        ("[VMGE]", "V. Veitch, S. A. H. Mousavian, D. Gottesman, and J. Emerson, <i>The resource theory of stabilizer quantum computation</i>, New J. Phys. <b>16</b> (2014), 013009. doi:10.1088/1367-2630/16/1/013009."),
    ]
    for tag, citation in refs:
        story.append(Paragraph(f"<b>{tag}</b> &nbsp;{citation}", st_ref))

    doc.build(story, onFirstPage=footer_and_header, onLaterPages=footer_and_header)
    print(f"Built {PDF_OUT} ({os.path.getsize(PDF_OUT):,} bytes)")
    print(f"Built {FIG_OUT} ({os.path.getsize(FIG_OUT):,} bytes)")


if __name__ == "__main__":
    build_pdf()
