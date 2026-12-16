#!/usr/bin/env python3
"""Generate crisp dark-mode Visual Forensics Board for Dorabella & Beale Audits."""

import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse

ROOT = Path(__file__).resolve().parent.parent
PLOTS_DIR = ROOT / "plots"
PLOTS_DIR.mkdir(parents=True, exist_ok=True)


def make_board():
    res = json.loads((ROOT / "results.json").read_text(encoding="utf-8"))
    cache = json.loads((ROOT / "data" / "plot_cache.json").read_text(encoding="utf-8"))
    beale_raw = json.loads((ROOT / "data" / "beale.json").read_text(encoding="utf-8"))

    # Dark theme palette
    BG = "#0B0F17"
    PANEL = "#121826"
    GRID = "#232D42"
    FG = "#E8EEF7"
    MUTED = "#94A3B8"
    CYAN = "#22D3EE"
    AMBER = "#F59E0B"
    ROSE = "#F43F5E"
    EMERALD = "#10B981"
    VIOLET = "#A78BFA"
    GOLD = "#FACC15"

    plt.rcParams.update({
        "figure.facecolor": BG,
        "axes.facecolor": PANEL,
        "axes.edgecolor": "#334155",
        "axes.labelcolor": FG,
        "text.color": FG,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "grid.color": GRID,
        "grid.linestyle": "--",
        "grid.alpha": 0.55,
        "font.family": "DejaVu Sans",
        "font.size": 10.5,
    })

    fig, axes = plt.subplots(2, 2, figsize=(18.5, 11.8), dpi=220)
    fig.subplots_adjust(left=0.055, right=0.975, top=0.885, bottom=0.075, wspace=0.22, hspace=0.30)

    fig.suptitle(
        "FORENSIC CIPHER AUDIT: DORABELLA (1897) & BEALE CIPHERS (1885)",
        fontsize=19, fontweight="bold", color=FG, y=0.962
    )
    fig.text(
        0.5, 0.922,
        "400,000 Dorabella Monte Carlo Controls  •  3,000 C-SA Quadgram Calibrations  •  1,000,000 Beale Gillogly Permutations  •  61-Text Book-Cipher Sweep",
        ha="center", fontsize=11.5, color=CYAN
    )

    # ------------------------------------------------------------------
    # PANEL A: Dorabella SA Quadgram Null & Positive Control Calibration
    # ------------------------------------------------------------------
    ax = axes[0, 0]
    dora_sa = res["part_a_dorabella"]["sa_quadgram_audit"]
    s_eng = np.array(cache["dorabella_sa_english"])
    s_noi = np.array(cache["dorabella_sa_noise"])
    s_shf = np.array(cache["dorabella_sa_shuffle"])
    obs_sa = dora_sa["dorabella_calibrated_score"]

    bins = np.linspace(-525, -305, 55)
    ax.hist(s_noi, bins=bins, density=True, alpha=0.45, color=MUTED, edgecolor=MUTED, lw=0.6,
            label=f"Uniform 24-Sym Noise (n=1,000 | μ={s_noi.mean():.1f})")
    ax.hist(s_shf, bins=bins, density=True, alpha=0.50, color=VIOLET, edgecolor=VIOLET, lw=0.7,
            label=f"Dorabella Freq-Matched Shuffles (n=1,000 | μ={s_shf.mean():.1f})")
    ax.hist(s_eng, bins=bins, density=True, alpha=0.50, color=EMERALD, edgecolor=EMERALD, lw=0.7,
            label=f"Held-Out 87-Char English Mono (n=1,000 | μ={s_eng.mean():.1f})")

    ax.axvline(obs_sa, color=AMBER, lw=2.8, ls="-", zorder=10)
    ymax = ax.get_ylim()[1]
    ax.annotate(
        f"DORABELLA\nScore = {obs_sa:.1f}\n(Deep: {dora_sa['deep_search']['best_score']:.1f})\n"
        f"vs English: p = {dora_sa['english_controls']['p_english_le_dorabella']:.3f}\n"
        f"vs Shuffle: p = {dora_sa['dorabella_shuffle_controls']['p_shuffle_ge_dorabella']:.3f}\n"
        f"vs Noise:   p < 0.001",
        xy=(obs_sa, ymax * 0.62), xytext=(obs_sa - 78, ymax * 0.56),
        fontsize=9.2, fontweight="bold", color=GOLD,
        bbox=dict(boxstyle="round,pad=0.45", facecolor="#1E293B", edgecolor=AMBER, lw=1.4),
        arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.8),
        zorder=12,
    )
    ax.set_title("A. Dorabella (1897): SA Quadgram Calibration (3,000 Controls)", fontsize=12.5, fontweight="bold", pad=10, color=FG)
    ax.set_xlabel("Best Simulated-Annealing English Quadgram Log10 Score (16 restarts × 15k steps)")
    ax.set_ylabel("Probability Density")
    ax.grid(True)
    ax.legend(loc="upper left", fontsize=8.5, facecolor="#0F172A", edgecolor="#334155", framealpha=0.92)

    # ------------------------------------------------------------------
    # PANEL B: Dorabella 400,000-Trial Generative Model Space (IC vs cos Δθ)
    # ------------------------------------------------------------------
    ax = axes[0, 1]
    mc = res["part_a_dorabella"]["monte_carlo_100k"]
    obs_m = res["part_a_dorabella"]["observed_metrics"]
    obs_ic = obs_m["ic"]
    obs_cos = obs_m["geometry"]["orient_cos_lag1"]

    models_plot = [
        ("Uniform 24-Sym Noise\n(100k MC)", mc["uniform_random_24"], MUTED, (-0.005, 0.09)),
        ("English Vigenère/Beaufort\np=2..12 (100k MC)", mc["english_vigenere_beaufort_p2_12"], CYAN, (-0.008, -0.22)),
        ("English Monoalphabetic\n(100k MC)", mc["english_monoalphabetic"], EMERALD, (0.002, 0.14)),
        ("Musical Pitch-Contour\n(100k MC)", mc["musical_pitch_contour"], ROSE, (-0.014, -0.22)),
    ]

    for label, mdict, col, (dx, dy) in models_plot:
        x_mu, x_sd = mdict["ic"]["mc_mean"], mdict["ic"]["mc_std"]
        y_mu, y_sd = mdict["orient_cos_lag1"]["mc_mean"], mdict["orient_cos_lag1"]["mc_std"]
        # 2-sigma ellipse
        ell = Ellipse((x_mu, y_mu), width=4 * x_sd, height=4 * y_sd,
                      facecolor=col, edgecolor=col, alpha=0.18, lw=1.6)
        ax.add_patch(ell)
        ax.scatter([x_mu], [y_mu], color=col, s=75, zorder=6, edgecolor=BG, lw=1.0)
        ax.text(x_mu + dx, y_mu + dy, label, color=col, fontsize=9.0, fontweight="bold", ha="center", va="center")

    ax.scatter([obs_ic], [obs_cos], marker="*", s=340, color=GOLD, edgecolor=BG, lw=1.2, zorder=15, label="Dorabella Observed")
    ax.annotate(
        f"DORABELLA OBSERVED\nIC = {obs_ic:.4f}, cos Δθ = {obs_cos:+.3f}\n"
        f"vs Uniform IC: p = {mc['uniform_random_24']['ic']['p_two_sided']:.4f}\n"
        f"vs Melody cos: p < 1e-5",
        xy=(obs_ic, obs_cos), xytext=(obs_ic + 0.011, obs_cos - 0.14),
        fontsize=9.0, fontweight="bold", color=GOLD,
        bbox=dict(boxstyle="round,pad=0.4", facecolor="#1E293B", edgecolor=GOLD, lw=1.3),
        arrowprops=dict(arrowstyle="->", color=GOLD, lw=1.6),
        zorder=16,
    )
    ax.axhline(0, color="#475569", lw=0.9, ls=":")
    ax.set_xlim(0.025, 0.098)
    ax.set_ylim(-0.42, 0.85)
    ax.set_title("B. Dorabella: 400,000-Trial Generative Hypothesis Space (2σ Ellipses)", fontsize=12.5, fontweight="bold", pad=10, color=FG)
    ax.set_xlabel("Index of Coincidence (IC)")
    ax.set_ylabel("Orientation Circular Lag-1 Autocorrelation (mean cos Δθ)")
    ax.grid(True)

    # ------------------------------------------------------------------
    # PANEL C: Beale B1 Gillogly Alphabetic-Run Test (1,000,000 Permutations)
    # ------------------------------------------------------------------
    ax = axes[1, 0]
    gill = res["part_b_beale"]["b1_gillogly_alphabetic_run_1m"]
    hist = gill["lnds_histogram"]
    xs = sorted(int(k) for k in hist.keys())
    ys = [hist[str(k)] for k in xs]

    ax.bar(xs, ys, color=CYAN, alpha=0.78, edgecolor="#0E7490", lw=1.0, width=0.72,
           label="1,000,000 Random Permutations (all 490 windows/trial)")
    ax.set_yscale("log")
    ax.set_ylim(0.5, 1.5e7)
    ax.set_xlim(9.5, 20.5)

    obs_lnds = gill["obs_lnds"]
    ax.axvline(obs_lnds, color=ROSE, lw=2.8, ls="-", zorder=10)
    ax.annotate(
        f"BEALE B1 OBSERVED\nLNDS = {obs_lnds} / 20  (1 descent)\n"
        f"Hits: {gill['hits_lnds_ge_obs']} / 1,000,000\n"
        f"p < 1.0 × 10⁻⁶\n"
        f"(17-char monotonic run!)",
        xy=(obs_lnds, 400), xytext=(14.4, 3500),
        fontsize=9.3, fontweight="bold", color="#FDA4AF",
        bbox=dict(boxstyle="round,pad=0.45", facecolor="#2A0F18", edgecolor=ROSE, lw=1.5),
        arrowprops=dict(arrowstyle="->", color=ROSE, lw=1.8),
        zorder=12,
    )
    # Inset box with exact Gillogly string
    ax.text(
        0.03, 0.94,
        f"B1 decoded w/ B2 DoI key (pos 181–200):\n"
        f"  {gill['best_window_str']}\n"
        f"  └───────── 17-char monotonic run ────────┘",
        transform=ax.transAxes, va="top", ha="left", fontsize=9.0,
        family="monospace", color=GOLD,
        bbox=dict(boxstyle="round,pad=0.4", facecolor="#0F172A", edgecolor="#475569", lw=1.0),
    )

    ax.set_title("C. Beale Paper 1: Gillogly Alphabetic-Run Test (1,000,000 Permutations)", fontsize=12.5, fontweight="bold", pad=10, color=FG)
    ax.set_xlabel("Max Longest Non-Decreasing Subsequence (LNDS) in Any 20-Char Window")
    ax.set_ylabel("Permutation Trial Count (log scale)")
    ax.grid(True, which="both", alpha=0.45)
    ax.legend(loc="lower left", fontsize=8.8, facecolor="#0F172A", edgecolor="#334155")

    # ------------------------------------------------------------------
    # PANEL D: Beale B1/B2/B3 Number CDF Fingerprints + 61-Text Sweep Inset
    # ------------------------------------------------------------------
    ax = axes[1, 1]
    b1 = np.sort(np.array(beale_raw["B1"]))
    b2 = np.sort(np.array(beale_raw["B2_ward_1885"]))
    b3 = np.sort(np.array(beale_raw["B3"]))
    fp = res["part_b_beale"]["statistical_fingerprints"]

    ax.plot(b1, np.linspace(0, 1, len(b1)), color=ROSE, lw=2.3,
            label=f"B1 (n=520, max={fp['B1']['max']}, repeat={fp['B1']['repeat_rate']:.3f})")
    ax.plot(b2, np.linspace(0, 1, len(b2)), color=EMERALD, lw=2.5,
            label=f"B2 Control (n=763, max={fp['B2']['max']}, repeat={fp['B2']['repeat_rate']:.3f})")
    ax.plot(b3, np.linspace(0, 1, len(b3)), color=CYAN, lw=2.3, ls="--",
            label=f"B3 (n=618, max={fp['B3']['max']}, repeat={fp['B3']['repeat_rate']:.3f})")
    ax.axvline(1309, color=MUTED, lw=1.2, ls=":")
    ax.text(1335, 0.08, "DoI Length\n(1,309 words)", color=MUTED, fontsize=8.5)

    ax.set_title("D. Beale B1/B2/B3 Number Fingerprints & 61-Text Book-Cipher Sweep", fontsize=12.5, fontweight="bold", pad=10, color=FG)
    ax.set_xlabel("Cipher Number Value (Empirical CDF)")
    ax.set_ylabel("Cumulative Fraction")
    ax.set_xlim(0, 3000)
    ax.set_ylim(0, 1.05)
    ax.grid(True)
    ax.legend(loc="lower right", fontsize=8.6, facecolor="#0F172A", edgecolor="#334155")

    # Inset: 61-Text Book-Cipher Sweep Quadgram Score (B2 positive control vs B1 & B3)
    inset = ax.inset_axes([0.42, 0.28, 0.54, 0.45])
    inset.set_facecolor("#0F172A")
    sw = res["part_b_beale"]["corpus_book_cipher_sweep"]
    b2_ctrl = res["part_b_beale"]["b2_positive_control"]
    bars_x = ["B2\n(DoI Key)", "B1\n(Best/61)", "B3\n(Best/61)", "Corpus\nNoise"]
    bars_y = [
        sw["B2"]["top5_by_quadgram"][0]["mean_quadgram"],
        sw["B1"]["top5_by_quadgram"][0]["mean_quadgram"],
        sw["B3"]["top5_by_quadgram"][0]["mean_quadgram"],
        sw["B1"]["mean_quadgram_across_corpus"],
    ]
    bars_c = [EMERALD, ROSE, CYAN, MUTED]
    bars_idx = np.arange(len(bars_x))
    base_y = -8.2
    b_rects = inset.bar(bars_idx, [v - base_y for v in bars_y], bottom=base_y, color=bars_c, alpha=0.88, edgecolor="#1E293B", width=0.58)
    inset.set_xticks(bars_idx)
    inset.set_xticklabels(bars_x)
    inset.set_ylim(base_y, -3.4)
    inset.set_ylabel("Mean Quadgram", fontsize=8.2, color=FG)
    inset.set_title(
        f"61-Text Sweep (B2 Control: {100*b2_ctrl['authentic_1885_ward_accuracy']:.1f}% exact / 100% w/ 5 typos)",
        fontsize=8.2, fontweight="bold", color=GOLD, pad=5
    )
    inset.tick_params(axis="both", labelsize=7.8, colors=MUTED)
    inset.grid(True, axis="y", alpha=0.35)
    for rect, val in zip(b_rects, bars_y):
        inset.text(rect.get_x() + rect.get_width() / 2.0, val + 0.12, f"{val:.2f}",
                   ha="center", va="bottom", fontsize=7.8, fontweight="bold", color=FG)

    out_path = PLOTS_DIR / "dorabella_beale_forensics_board.png"
    fig.savefig(out_path, dpi=220, facecolor=BG)
    plt.close(fig)
    print(f"Saved Visual Forensics Board to {out_path}")


if __name__ == "__main__":
    make_board()
