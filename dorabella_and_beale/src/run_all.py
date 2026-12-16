#!/usr/bin/env python3
"""Master runner for the Dorabella (1897) & Beale (1885) Forensic Cipher Audit."""

import json
import time
from pathlib import Path

from dorabella import run_dorabella_audit
from beale import run_beale_audit

ROOT = Path(__file__).resolve().parent.parent


def main():
    t0 = time.time()
    dora_res = run_dorabella_audit(n_mc=100_000, n_sa_controls=1000)
    beale_res = run_beale_audit(n_mc_gillogly=1_000_000)
    elapsed = time.time() - t0

    # Save full plotting arrays separately so results.json stays clean & readable
    plot_cache = {
        "dorabella_sa_english": dora_res["sa_quadgram_audit"]["english_controls"].pop("scores_sample"),
        "dorabella_sa_noise": dora_res["sa_quadgram_audit"]["noise_controls"].pop("scores_sample"),
        "dorabella_sa_shuffle": dora_res["sa_quadgram_audit"]["dorabella_shuffle_controls"].pop("scores_sample"),
    }
    (ROOT / "data" / "plot_cache.json").write_text(json.dumps(plot_cache), encoding="utf-8")

    combined = {
        "audit_title": "Rigorous Forensic Audit: Edward Elgar's Dorabella Cipher (1897) & The Beale Ciphers (1885)",
        "total_runtime_seconds": float(elapsed),
        "total_monte_carlo_checks": {
            "dorabella_statistical_mc_trials": 4 * 100_000,
            "dorabella_sa_calibrated_ciphers": 3_000,
            "dorabella_sa_calibrated_evaluations": 3_000 * 16 * 15_000,
            "dorabella_sa_deep_evaluations": 256 * 50_000 + 3 * 64 * 30_000 + 11 * 32 * 25_000,
            "beale_gillogly_permutations": 1_000_000,
            "beale_corpus_book_cipher_tests": beale_res["corpus_book_cipher_sweep"]["n_texts_swept"] * 3,
        },
        "part_a_dorabella": dora_res,
        "part_b_beale": beale_res,
    }

    out_path = ROOT / "results.json"
    out_path.write_text(json.dumps(combined, indent=2), encoding="utf-8")
    print(f"\n=== ALL AUDITS COMPLETE in {elapsed:.2f}s -> {out_path} ===")


if __name__ == "__main__":
    main()
