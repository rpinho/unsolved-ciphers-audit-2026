"""Statistical forensics for Kryptos K4 vs. 100,000 Monte Carlo controls."""

from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
from scipy import stats

from kryptos_data import K1_CT, K2_CT_LETTERS, K3_CT, K4_CT, STD_ALPHA, k4_crib_map


def text_to_arr(s: str) -> np.ndarray:
    return np.fromiter((ord(c) - 65 for c in s if "A" <= c <= "Z"), dtype=np.int16)


def compute_ioc(arr: np.ndarray) -> float:
    n = len(arr)
    counts = np.bincount(arr, minlength=26)
    return float(np.sum(counts * (counts - 1)) / (n * (n - 1)))


def compute_chi2_uniform(arr: np.ndarray) -> tuple[float, float]:
    n = len(arr)
    counts = np.bincount(arr, minlength=26)
    exp = n / 26.0
    chi2 = float(np.sum((counts - exp) ** 2 / exp))
    pval = float(1.0 - stats.chi2.cdf(chi2, df=25))
    return chi2, pval


def compute_entropies(arr: np.ndarray) -> tuple[float, float, int]:
    n = len(arr)
    counts = np.bincount(arr, minlength=26)
    probs = counts[counts > 0] / n
    h1 = float(-np.sum(probs * np.log2(probs)))

    digrams = arr[:-1] * 26 + arr[1:]
    dcounts = np.bincount(digrams, minlength=676)
    dprobs = dcounts[dcounts > 0] / (n - 1)
    h2 = float(-np.sum(dprobs * np.log2(dprobs)))
    repeated_digrams = int(np.sum(dcounts > 1))
    return h1, h2, repeated_digrams


def compute_autocorr(arr: np.ndarray, max_lag: int = 48) -> list[dict[str, Any]]:
    n = len(arr)
    out = []
    for d in range(1, max_lag + 1):
        pairs = n - d
        matches = int(np.sum(arr[:-d] == arr[d:]))
        exp = pairs / 26.0
        # Exact binomial upper-tail p-value P(X >= matches)
        pval = float(stats.binom.sf(matches - 1, pairs, 1.0 / 26.0)) if matches > 0 else 1.0
        out.append({"lag": d, "pairs": pairs, "matches": matches, "expected": exp, "p_upper": pval})
    return out


def run_monte_carlo(n_trials: int = 100_000, seed: int = 20261215) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    k4 = text_to_arr(K4_CT)
    n = len(k4)
    k4_ioc = compute_ioc(k4)
    k4_chi2, k4_chi2_p = compute_chi2_uniform(k4)
    k4_h1, k4_h2, k4_rep_di = compute_entropies(k4)
    k4_ac = compute_autocorr(k4, 48)
    k4_max_ac_ratio = max(r["matches"] / r["pairs"] for r in k4_ac)
    k4_best_lag = max(k4_ac, key=lambda r: r["matches"] / r["pairs"])

    # Vectorized Monte Carlo in batches of 10,000 for speed & low RAM
    batch = 10_000
    mc_ioc = np.empty(n_trials, dtype=np.float64)
    mc_chi2 = np.empty(n_trials, dtype=np.float64)
    mc_h1 = np.empty(n_trials, dtype=np.float64)
    mc_h2 = np.empty(n_trials, dtype=np.float64)

    exp_c = n / 26.0
    for start in range(0, n_trials, batch):
        end = min(start + batch, n_trials)
        m = end - start
        samples = rng.integers(0, 26, size=(m, n), dtype=np.int16)
        # Counts per row (m, 26)
        counts = np.zeros((m, 26), dtype=np.int32)
        for v in range(26):
            counts[:, v] = np.sum(samples == v, axis=1)
        mc_ioc[start:end] = np.sum(counts * (counts - 1), axis=1) / (n * (n - 1))
        mc_chi2[start:end] = np.sum((counts - exp_c) ** 2 / exp_c, axis=1)
        probs = counts / n
        with np.errstate(divide="ignore", invalid="ignore"):
            logp = np.where(probs > 0, np.log2(probs), 0.0)
        mc_h1[start:end] = -np.sum(probs * logp, axis=1)

        # Digram entropy
        digrams = samples[:, :-1] * 26 + samples[:, 1:]
        # Fast unique digram counts per row via sorting
        digrams.sort(axis=1)
        for i in range(m):
            row = digrams[i]
            # Run-length encode sorted 96-element array
            diffs = np.nonzero(row[1:] != row[:-1])[0] + 1
            starts = np.concatenate(([0], diffs))
            ends = np.concatenate((diffs, [n - 1]))
            lens = ends - starts
            p2 = lens / (n - 1)
            mc_h2[start + i] = -np.sum(p2 * np.log2(p2))

    # Fixed-point exact binomial stats
    cm = k4_crib_map()
    fp_count = sum(1 for i, ch in cm.items() if K4_CT[i] == ch)
    fp_p_zero = float(stats.binom.pmf(0, len(cm), 1.0 / 26.0))
    fp_p_ge_obs = float(stats.binom.sf(fp_count - 1, len(cm), 1.0 / 26.0))

    # Compare K1, K2, K3 IoC as reference
    k1_ioc = compute_ioc(text_to_arr(K1_CT))
    k2_ioc = compute_ioc(text_to_arr(K2_CT_LETTERS))
    k3_ioc = compute_ioc(text_to_arr(K3_CT))

    counts_k4 = {STD_ALPHA[i]: int(c) for i, c in enumerate(np.bincount(k4, minlength=26))}

    return {
        "n_trials": n_trials,
        "seed": seed,
        "k4_stats": {
            "length": n,
            "unique_letters": int(np.sum(np.bincount(k4, minlength=26) > 0)),
            "letter_counts": counts_k4,
            "ioc": k4_ioc,
            "chi2_uniform": k4_chi2,
            "chi2_uniform_p": k4_chi2_p,
            "unigram_entropy_bits": k4_h1,
            "digram_entropy_bits": k4_h2,
            "repeated_digrams": k4_rep_di,
            "best_autocorr_lag": k4_best_lag,
            "autocorr_lags_1_48": k4_ac,
        },
        "reference_iocs": {
            "K1": k1_ioc,
            "K2": k2_ioc,
            "K3": k3_ioc,
            "K4": k4_ioc,
            "uniform_random_expected": 1.0 / 26.0,
            "english_typical": 0.0667,
        },
        "monte_carlo_uniform": {
            "ioc_mean": float(np.mean(mc_ioc)),
            "ioc_std": float(np.std(mc_ioc)),
            "k4_ioc_percentile": float(np.mean(mc_ioc <= k4_ioc) * 100.0),
            "k4_ioc_p_two_sided": float(2.0 * min(np.mean(mc_ioc <= k4_ioc), np.mean(mc_ioc >= k4_ioc))),
            "chi2_mean": float(np.mean(mc_chi2)),
            "chi2_std": float(np.std(mc_chi2)),
            "k4_chi2_percentile": float(np.mean(mc_chi2 <= k4_chi2) * 100.0),
            "h1_mean": float(np.mean(mc_h1)),
            "h1_std": float(np.std(mc_h1)),
            "k4_h1_percentile": float(np.mean(mc_h1 <= k4_h1) * 100.0),
            "h2_mean": float(np.mean(mc_h2)),
            "h2_std": float(np.std(mc_h2)),
            "k4_h2_percentile": float(np.mean(mc_h2 <= k4_h2) * 100.0),
        },
        "fixed_point_stats": {
            "crib_positions": len(cm),
            "observed_fixed_points": fp_count,
            "expected_uniform": len(cm) / 26.0,
            "p_zero_fixed_points": fp_p_zero,
            "p_ge_observed": fp_p_ge_obs,
        },
    }


if __name__ == "__main__":
    res = run_monte_carlo(100_000)
    out_path = Path(__file__).resolve().parent.parent / "data" / "stats_forensics.json"
    out_path.write_text(json.dumps(res, indent=2))
    print("K4 IoC:", round(res["k4_stats"]["ioc"], 5), "percentile:", round(res["monte_carlo_uniform"]["k4_ioc_percentile"], 2))
    print("Reference IoCs:", {k: round(v, 5) for k, v in res["reference_iocs"].items()})
    print("K4 chi2:", round(res["k4_stats"]["chi2_uniform"], 2), "p:", round(res["k4_stats"]["chi2_uniform_p"], 4))
    print("K4 H1:", round(res["k4_stats"]["unigram_entropy_bits"], 4), "pct:", round(res["monte_carlo_uniform"]["k4_h1_percentile"], 2))
    print("K4 H2:", round(res["k4_stats"]["digram_entropy_bits"], 4), "pct:", round(res["monte_carlo_uniform"]["k4_h2_percentile"], 2))
    print("K4 best autocorr lag:", res["k4_stats"]["best_autocorr_lag"])
    print("Fixed points:", res["fixed_point_stats"])
