"""Generate the high-contrast dark-mode Voynich Forensics Evidence Board."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np


def build_forensics_board(results_path: Path, out_path: Path) -> None:
    with open(results_path, "r", encoding="utf-8") as fh:
        res = json.load(fh)

    plt.rcParams.update(
        {
            "figure.facecolor": "#0d1117",
            "axes.facecolor": "#161b22",
            "axes.edgecolor": "#30363d",
            "axes.labelcolor": "#e6edf3",
            "xtick.color": "#c9d1d9",
            "ytick.color": "#c9d1d9",
            "text.color": "#e6edf3",
            "font.family": "DejaVu Sans",
            "grid.color": "#21262d",
        }
    )

    fig = plt.figure(figsize=(18.5, 13.0), dpi=180)
    gs = fig.add_gridspec(2, 2, hspace=0.34, wspace=0.26, left=0.095, right=0.97, top=0.90, bottom=0.06)

    cs = res["corpus_summary"]
    fig.suptitle(
        "VOYNICH MANUSCRIPT (BEINECKE MS 408) — QUANTITATIVE STATISTICAL & CIPHER-FALSIFICATION AUDIT",
        fontsize=16,
        fontweight="bold",
        color="#f0f6fc",
        y=0.965,
    )
    fig.text(
        0.5,
        0.935,
        f"Source: René Zandbergen ZL3b-n.txt (IVTFF 2.0) | {cs['total_folios']} Folios | "
        f"{cs['paragraph_lines']:,} Paragraph Lines | {cs['total_clean_tokens']:,} Clean EVA Tokens | "
        f"{cs['unique_clean_types']:,} Unique Types",
        ha="center",
        fontsize=10.5,
        color="#8b949e",
    )

    # =========================================================================
    # PANEL A: h1 vs h2 Conditional Character Entropy Landscape
    # =========================================================================
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.grid(True, linestyle="--", alpha=0.5, zorder=0)

    # Shaded natural-language band
    nat = res["natural_metrics"]
    nat_h1 = [v["entropy"]["h1"] for v in nat.values()]
    nat_h2 = [v["entropy"]["h2"] for v in nat.values()]
    ax1.axhspan(min(nat_h2) - 0.06, max(nat_h2) + 0.06, color="#38bdf8", alpha=0.10, zorder=1)
    ax1.text(
        3.50,
        3.70,
        "12 Real Natural Languages (h2: 3.04–3.52 bits)",
        fontsize=8.5,
        color="#7dd3fc",
        fontweight="bold",
    )

    # Plot natural languages
    ax1.scatter(nat_h1, nat_h2, s=65, color="#38bdf8", edgecolors="#0d1117", linewidth=0.8, zorder=3, label="Natural Languages (12)")
    label_offsets_nat = {
        "latin": (0.12, -0.26),
        "english": (0.16, -0.14),
        "spanish": (0.04, -0.17),
        "hebrew_abjad": (-0.36, 0.02),
        "polish": (0.06, 0.14),
        "finnish": (-0.26, 0.02),
    }
    for name, (dx, dy) in label_offsets_nat.items():
        if name in nat:
            x, y = nat[name]["entropy"]["h1"], nat[name]["entropy"]["h2"]
            pretty = name.replace("_", " ").title()
            ax1.annotate(
                pretty,
                (x, y),
                xytext=(x + dx, y + dy),
                fontsize=7.8,
                color="#bae6fd",
                arrowprops=dict(arrowstyle="-", color="#38bdf8", alpha=0.45, lw=0.7),
            )

    # Plot synthetic ciphers & hoaxes
    syn = res["synthetic_metrics"]
    syn_styles = {
        "monoalphabetic_latin": ("Monoalphabetic (Latin)", "#f472b6", "^", (0.36, 0.10)),
        "vigenere_k5_latin": ("Vigenère (k=5)", "#fb7185", "s", (-0.36, -0.10)),
        "vigenere_k10_latin": ("Vigenère (k=10)", "#f43f5e", "s", (-0.12, 0.14)),
        "homophonic_latin": ("Homophonic (52-sym)", "#c084fc", "P", (-0.64, -0.06)),
        "abjad_vowelstrip_latin": ("Vowel-Strip Latin", "#a78bfa", "v", (0.04, -0.22)),
        "verbose_naibbe_latin": ("Verbose/Naibbe Cipher", "#34d399", "D", (-0.18, -0.22)),
        "rugg_cardan_grille_hoax": ("Rugg Cardan-Grille", "#fb923c", "X", (0.14, 0.10)),
    }
    for key, (lbl, col, mk, (dx, dy)) in syn_styles.items():
        x, y = syn[key]["entropy"]["h1"], syn[key]["entropy"]["h2"]
        ax1.scatter([x], [y], s=85, color=col, marker=mk, edgecolors="#0d1117", linewidth=0.8, zorder=4)
        ax1.annotate(
            lbl,
            (x, y),
            xytext=(x + dx, y + dy),
            fontsize=8.0,
            color=col,
            fontweight="bold",
            arrowprops=dict(arrowstyle="-", color=col, alpha=0.6, lw=0.8),
        )

    # Plot Voynich variants (Gold stars!)
    voy = res["voynich_metrics"]
    voy_styles = {
        "voynich_all": ("Voynich ALL (2.16)", "#facc15", "*", 240, (0.16, -0.06)),
        "voynich_currier_A": ("Currier A (2.20)", "#fde047", "o", 70, (-0.34, 0.04)),
        "voynich_currier_B": ("Currier B (2.01)", "#eab308", "o", 70, (0.14, -0.18)),
        "voynich_digraph_collapsed": ("EVA-Collapsed (2.36)", "#fef08a", "d", 85, (-0.34, 0.24)),
    }
    for key, (lbl, col, mk, sz, (dx, dy)) in voy_styles.items():
        x, y = voy[key]["entropy"]["h1"], voy[key]["entropy"]["h2"]
        ax1.scatter([x], [y], s=sz, color=col, marker=mk, edgecolors="#0d1117", linewidth=0.9, zorder=6)
        ax1.annotate(
            lbl,
            (x, y),
            xytext=(x + dx, y + dy),
            fontsize=8.3,
            color=col,
            fontweight="bold",
            arrowprops=dict(arrowstyle="-", color=col, alpha=0.75, lw=0.9),
        )

    ax1.set_xlim(3.45, 5.55)
    ax1.set_ylim(1.65, 4.90)
    ax1.set_xlabel("Unigram Character Entropy h1 (bits/char)", fontsize=10, fontweight="bold")
    ax1.set_ylabel("Conditional Bigram Entropy h2 (bits/char)", fontsize=10, fontweight="bold")
    ax1.set_title("A. Character Entropy Landscape (h1 vs h2): Voynich Outlier Zone", fontsize=11.5, fontweight="bold", pad=10, color="#f0f6fc")

    # =========================================================================
    # PANEL B: Section-Topic Vocabulary Separation Matrix (Hoax Killer Test)
    # =========================================================================
    ax2 = fig.add_subplot(gs[0, 1])
    sc5 = res["section_coherence"]["voynich_5_sections"]
    sc4 = res["section_coherence"]["voynich_4_sections"]
    scB = res["section_coherence"]["voynich_currier_B_only"]
    scR = res["section_coherence"]["rugg_cardan_grille_hoax"]

    secs = sc5["sections"]
    mat = np.array(sc5["section_similarity_matrix"])
    im = ax2.imshow(mat, cmap="magma", vmin=0.0, vmax=1.0, aspect="auto")
    cbar = plt.colorbar(im, ax=ax2, fraction=0.046, pad=0.04)
    cbar.set_label("Mean TF-IDF Cosine Similarity", fontsize=9, color="#c9d1d9")

    short_labels = [f"{s}\n(n={sc5['section_folio_counts'][s]})" for s in secs]
    ax2.set_xticks(range(len(secs)))
    ax2.set_xticklabels(short_labels, fontsize=8.8, fontweight="bold")
    ax2.set_yticks(range(len(secs)))
    ax2.set_yticklabels(short_labels, fontsize=8.8, fontweight="bold")

    for i in range(len(secs)):
        for j in range(len(secs)):
            val = mat[i, j]
            txt_col = "#0d1117" if val > 0.65 else "#f0f6fc"
            ax2.text(j, i, f"{val:.2f}", ha="center", va="center", fontsize=10, fontweight="bold", color=txt_col)

    ax2.set_title(
        f"B. Section-Topic Vocabulary Separation (Hoax Killer Test)\n"
        f"4-Sec CV: {sc4['cv_accuracy']*100:.1f}% (NMI={sc4['kmeans_nmi']:.2f}, p=.001) | "
        f"Currier-B Only: {scB['cv_accuracy']*100:.1f}% | "
        f"Rugg Hoax: {scR['cv_accuracy']*100:.1f}% (p=.83, Chance)",
        fontsize=10.2,
        fontweight="bold",
        pad=10,
        color="#f0f6fc",
    )

    # =========================================================================
    # PANEL C: Currier Line-Position Anomaly Profile (10,000 Permutations)
    # =========================================================================
    ax3 = fig.add_subplot(gs[1, 0])
    ax3.grid(True, axis="x", linestyle="--", alpha=0.45, zorder=0)

    cv = res["currier_anomalies"]["voynich"]
    cl = res["currier_anomalies"]["latin_control"]
    ce = res["currier_anomalies"]["english_control"]

    # Pick strongest line-initial and line-final character enrichments
    fc = cv["line_initial_char_profile"]
    lc = cv["line_final_char_profile"]

    items = [
        ("Line-Init: 'p'", fc["p"]["enrichment"], "#facc15"),
        ("Line-Init: 't'", fc["t"]["enrichment"], "#facc15"),
        ("Line-Init: 'y'", fc["y"]["enrichment"], "#facc15"),
        ("Line-Init: 'd'", fc["d"]["enrichment"], "#fde047"),
        ("Line-Init: 'c'", fc["c"]["enrichment"], "#38bdf8"),
        ("Line-Init: 'a'", fc["a"]["enrichment"], "#38bdf8"),
        ("Line-End:  'g'", lc["g"]["enrichment"], "#fb7185"),
        ("Line-End:  'm'", lc["m"]["enrichment"], "#fb7185"),
        ("Line-End:  'd'", lc["d"]["enrichment"], "#fda4af"),
        ("Line-End:  'r'", lc["r"]["enrichment"], "#818cf8"),
        ("Line-End:  'o'", lc["o"]["enrichment"], "#818cf8"),
    ]
    labels_c = [it[0] for it in items][::-1]
    log2_vals = [np.log2(max(0.05, it[1])) for it in items][::-1]
    raw_vals = [it[1] for it in items][::-1]
    colors_c = [it[2] for it in items][::-1]

    y_pos = np.arange(len(labels_c))
    bars = ax3.barh(y_pos, log2_vals, color=colors_c, height=0.68, edgecolor="#0d1117", zorder=3)
    ax3.axvline(0.0, color="#8b949e", linewidth=1.2, linestyle="-", zorder=4)

    for yp, lv, rv in zip(y_pos, log2_vals, raw_vals):
        ha = "left" if lv >= 0 else "right"
        offset = 0.08 if lv >= 0 else -0.08
        ax3.text(lv + offset, yp, f"{rv:.2f}×", va="center", ha=ha, fontsize=8.3, fontweight="bold", color="#f0f6fc")

    ax3.set_yticks(y_pos)
    ax3.set_yticklabels(labels_c, fontsize=8.8, family="DejaVu Sans Mono", fontweight="bold")
    ax3.set_xlim(-4.7, 4.0)
    ax3.set_xlabel("log₂ Enrichment Ratio (Boundary Rate / Overall Rate)", fontsize=9.8, fontweight="bold")
    ax3.set_title("C. Currier Line-Boundary Anomalies (10,000 Permutation Nulls)", fontsize=11.5, fontweight="bold", pad=10, color="#f0f6fc")

    g = cv["paragraph_initial_gallows"]
    mi_box = (
        f"Word-Pos MI (10k perms):\n"
        f"• Voynich: z = {cv['word_position_mi']['z_score']:.1f} (p = 1e-4)\n"
        f"• Latin:   z = {cl['word_position_mi']['z_score']:+.1f} (p = {cl['word_position_mi']['p_value']:.2f})\n"
        f"• English: z = {ce['word_position_mi']['z_score']:+.1f} (p = {ce['word_position_mi']['p_value']:.2f})\n"
        f"Para-Init Gallows (p/t/k/f):\n"
        f"• {g['para_initial_rate']*100:.1f}% vs {g['non_para_initial_rate']*100:.1f}% (OR={g['odds_ratio']:.1f}×)"
    )
    ax3.text(
        0.02,
        0.04,
        mi_box,
        transform=ax3.transAxes,
        fontsize=7.9,
        family="DejaVu Sans Mono",
        color="#e6edf3",
        va="bottom",
        bbox=dict(boxstyle="round,pad=0.4", facecolor="#0d1117", edgecolor="#facc15", lw=1.0),
    )

    # =========================================================================
    # PANEL D: 5-Theory Quantitative Falsification Scorecard
    # =========================================================================
    ax4 = fig.add_subplot(gs[1, 1])
    ax4.axis("off")
    ax4.set_title("D. 5-Theory Quantitative Falsification Scorecard", fontsize=11.5, fontweight="bold", pad=10, color="#f0f6fc")

    theories = res["theory_falsification_scorecard"]
    cols = ["Low h2", "Binom", "Zipf", "Line MI", "Gallows", "Topics", "VERDICT"]
    keys = [
        "h2_match",
        "wordlen_match",
        "zipf_heaps_match",
        "currier_line_match",
        "gallows_match",
        "section_coherence_match",
        "verdict",
    ]
    row_names = [
        "1. Monoalphabetic\n    (Latin/European)",
        "2. Polyalphabetic\n    (Vigenère)",
        "3. Uniform Rugg\n    Cardan Hoax",
        "4. Verbose / Naibbe\n    Syllable Cipher",
        "5. Natural Abjad\n    (Hebrew/No-Vowel)",
    ]

    status_colors = {
        "PASS": ("#065f46", "#6ee7b7"),
        "PARTIAL": ("#78350f", "#fcd34d"),
        "FAIL": ("#7f1d1d", "#fca5a5"),
        "FALSIFIED": ("#991b1b", "#ffffff"),
        "FALSIFIED (BARE ABJAD)": ("#991b1b", "#ffffff"),
        "PARTIALLY VIABLE (INCOMPLETE)": ("#92400e", "#fef08a"),
    }

    n_rows = len(theories)
    n_cols = len(cols)
    x_starts = [0.29, 0.38, 0.47, 0.56, 0.65, 0.74, 0.83]
    col_widths = [0.085, 0.085, 0.085, 0.085, 0.085, 0.085, 0.165]

    # Header row
    y_hdr = 0.88
    ax4.text(0.01, y_hdr, "THEORY", fontsize=8.8, fontweight="bold", color="#8b949e", va="center")
    for cx, cw, cname in zip(x_starts, col_widths, cols):
        ax4.text(cx + cw / 2, y_hdr, cname, fontsize=8.3, fontweight="bold", color="#8b949e", ha="center", va="center")

    row_ys = np.linspace(0.72, 0.14, n_rows)
    row_h = 0.115
    for r_idx, (th, rname, ry) in enumerate(zip(theories, row_names, row_ys)):
        # Row background strip
        bg = mpatches.FancyBboxPatch(
            (0.0, ry - row_h / 2),
            0.995,
            row_h,
            boxstyle="round,pad=0.008",
            facecolor="#161b22",
            edgecolor="#30363d",
            linewidth=0.8,
        )
        ax4.add_patch(bg)
        ax4.text(0.012, ry, rname, fontsize=8.4, fontweight="bold", color="#e6edf3", va="center")

        for cx, cw, k in zip(x_starts, col_widths, keys):
            val = th[k]
            fc_col, tc_col = status_colors.get(val, ("#30363d", "#e6edf3"))
            disp = val
            if val == "PARTIALLY VIABLE (INCOMPLETE)":
                disp = "PARTIALLY\nVIABLE (4/6)"
            elif val == "FALSIFIED (BARE ABJAD)":
                disp = "FALSIFIED\n(BARE ABJAD)"
            elif val == "FALSIFIED":
                disp = f"FALSIFIED\n({th['score']})"

            pill = mpatches.FancyBboxPatch(
                (cx + 0.004, ry - row_h * 0.36),
                cw - 0.008,
                row_h * 0.72,
                boxstyle="round,pad=0.006",
                facecolor=fc_col,
                edgecolor="none",
            )
            ax4.add_patch(pill)
            ax4.text(
                cx + cw / 2,
                ry,
                disp,
                fontsize=7.3 if k == "verdict" else 7.6,
                fontweight="bold",
                color=tc_col,
                ha="center",
                va="center",
            )

    ax4.text(
        0.5,
        0.02,
        "Bottom Line: 4 of 5 major theories are quantitatively FALSIFIED. Only Verbose/Naibbe-class encoding survives\n"
        "entropy + topic tests, yet still lacks an intrinsic mechanism for Currier's line-boundary & gallows laws.",
        ha="center",
        va="center",
        fontsize=8.3,
        color="#c9d1d9",
        style="italic",
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=180, facecolor=fig.get_facecolor())
    plt.close(fig)


if __name__ == "__main__":
    base = Path(__file__).resolve().parent.parent
    build_forensics_board(base / "results.json", base / "plots" / "voynich_forensics_board.png")
    print("Saved plots/voynich_forensics_board.png")
