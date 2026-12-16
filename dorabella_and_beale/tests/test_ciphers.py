#!/usr/bin/env python3
"""Pytest verification suite for the Dorabella (1897) & Beale (1885) Forensic Audit."""

import json
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from dorabella import load_dorabella, compute_sequence_metrics
from beale import (
    load_beale,
    build_ward_1885_doi_words,
    decode_with_letters,
    B2_CANONICAL_PLAINTEXT,
    lnds_py,
)


def test_dorabella_canonical_integrity():
    d = load_dorabella()
    assert d["length"] == 87
    assert d["line_lengths"] == [29, 31, 27]
    assert sum(d["line_lengths"]) == 87
    assert d["distinct_symbols_used"] == 20
    assert d["alphabet_capacity"] == 24
    assert len(d["tokens"]) == 87
    assert len(d["orientations"]) == 87
    assert len(d["loops"]) == 87
    assert all(0 <= o <= 7 for o in d["orientations"])
    assert all(1 <= l <= 3 for l in d["loops"])


def test_dorabella_exact_statistics():
    d = load_dorabella()
    uniq = sorted(set(d["tokens"]))
    mp = {s: i for i, s in enumerate(uniq)}
    seq = np.array([mp[t] for t in d["tokens"]], dtype=np.int32)
    m = compute_sequence_metrics(seq, d["orientations"], d["loops"])
    assert abs(m["ic"] - 0.0585405) < 1e-5
    assert abs(m["h1_bits"] - 4.02979) < 1e-4
    assert abs(m["h2_bits"] - 5.94929) < 1e-4
    assert m["max_freq"] == 11
    assert m["geometry"]["orient_cos_lag1"] < -0.15


def test_beale_canonical_lengths_and_ranges():
    b = load_beale()
    assert len(b["B1"]) == 520
    assert len(b["B2_ward_1885"]) == 763
    assert len(b["B3"]) == 618
    assert max(b["B1"]) == 2906
    assert max(b["B2_ward_1885"]) == 1005
    assert max(b["B3"]) == 975
    assert min(b["B1"]) == 1 and min(b["B2_ward_1885"]) == 1 and min(b["B3"]) == 1


def test_beale_b2_positive_control():
    b = load_beale()
    _, ward_letters = build_ward_1885_doi_words(b["doi_raw_text"])
    pt_ward, cov = decode_with_letters(b["B2_ward_1885"], ward_letters)
    assert cov == 1.0
    assert pt_ward.startswith("ihavedepositedinthecountyofbedfordaboutfourmilesfrombufords")
    matches_ward = sum(1 for x, y in zip(pt_ward, B2_CANONICAL_PLAINTEXT) if x == y)
    assert matches_ward == 758  # 99.34% exact on authentic 1885 pamphlet (5 known typos)

    pt_corr, _ = decode_with_letters(b["B2_corrected_typos"], ward_letters)
    matches_corr = sum(1 for x, y in zip(pt_corr, B2_CANONICAL_PLAINTEXT) if x == y)
    assert matches_corr == 763  # 100.00% exact when 5 documented Ward typos are noted


def test_beale_b1_gillogly_run():
    b = load_beale()
    _, ward_letters = build_ward_1885_doi_words(b["doi_raw_text"])
    pt1, _ = decode_with_letters(b["B1"], ward_letters)
    valid = [c for c in pt1 if c != "?"]
    valid_str = "".join(valid)
    assert "abcdefghiijklmmnohpp" in valid_str
    win = [ord(c) - ord("a") for c in "abcdefghiijklmmnohpp"]
    assert lnds_py(win) == 19
    descents = sum(1 for i in range(len(win) - 1) if win[i + 1] < win[i])
    assert descents == 1


def test_deliverables_and_results_json():
    results_path = ROOT / "results.json"
    report_path = ROOT / "REPORT.md"
    plot_path = ROOT / "plots" / "dorabella_beale_forensics_board.png"
    assert results_path.exists()
    assert report_path.exists()
    assert plot_path.exists() and plot_path.stat().st_size > 50_000

    res = json.loads(results_path.read_text(encoding="utf-8"))
    assert res["total_monte_carlo_checks"]["dorabella_statistical_mc_trials"] == 400_000
    assert res["total_monte_carlo_checks"]["dorabella_sa_calibrated_ciphers"] == 3_000
    assert res["total_monte_carlo_checks"]["beale_gillogly_permutations"] == 1_000_000
    assert res["part_b_beale"]["b2_positive_control"]["authentic_1885_ward_accuracy"] > 0.99
    assert res["part_b_beale"]["b1_gillogly_alphabetic_run_1m"]["p_both_exact_or_upper"] <= 1e-6
    assert res["part_b_beale"]["corpus_book_cipher_sweep"]["n_texts_swept"] >= 55
