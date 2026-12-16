"""Automated verification suite for the Kryptos K4 mathematical & computational forensic audit."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from algebraic_proofs import (
    audit_autokey,
    audit_direct_periodic,
    audit_fixed_points,
    audit_hill_ciphers,
)
from kryptos_data import (
    K1_CT,
    K1_KEY,
    K1_PT_EXPECTED,
    K2_CT_LETTERS,
    K2_KEY,
    K2_PT_EXPECTED,
    K3_CT,
    K3_PT_EXPECTED,
    K4_CT,
    KRYPTOS_ALPHA,
    k3_decrypt,
    k4_crib_map,
    verify_positive_controls,
    vigenere_decrypt,
    vigenere_encrypt,
)


def test_positive_controls_k1_k2_k3_byte_identical() -> None:
    res = verify_positive_controls()
    assert res["k1_len"] == 63
    assert res["k1_exact_match"] is True
    assert vigenere_encrypt(K1_PT_EXPECTED, K1_KEY, KRYPTOS_ALPHA) == K1_CT

    assert res["k2_len"] == 369
    assert res["k2_exact_match"] is True
    assert vigenere_encrypt(K2_PT_EXPECTED, K2_KEY, KRYPTOS_ALPHA) == K2_CT_LETTERS

    assert res["k3_len"] == 336
    assert res["k3_exact_match"] is True
    assert k3_decrypt(K3_CT) == K3_PT_EXPECTED


def test_k4_ciphertext_and_official_cribs() -> None:
    assert len(K4_CT) == 97
    assert K4_CT.startswith("OBKRUOXOGH")
    assert K4_CT.endswith("KUHUAUEKCAR")
    cm = k4_crib_map()
    assert len(cm) == 24
    assert "".join(cm[i] for i in range(21, 25)) == "EAST"
    assert "".join(cm[i] for i in range(25, 34)) == "NORTHEAST"
    assert "".join(cm[i] for i in range(63, 69)) == "BERLIN"
    assert "".join(cm[i] for i in range(69, 74)) == "CLOCK"


def test_fixed_points_rule_out_enigma() -> None:
    fp = audit_fixed_points()
    assert fp["count"] == 2
    assert fp["fixed_points"] == [{"index": 32, "char": "S"}, {"index": 73, "char": "K"}]
    assert fp["enigma_reflector_impossible"] is True


def test_direct_periodic_impossibility_45_of_48() -> None:
    dp = audit_direct_periodic(48)
    for fam, d in dp["families"].items():
        assert d["num_impossible"] == 45, f"Unexpected surviving periods in {fam}"
        assert d["surviving_periods"] == [27, 28, 29], f"Unexpected survivors in {fam}"
    assert dp["arbitrary_tableau"]["num_impossible"] == 18


def test_hill_ciphers_impossible() -> None:
    hill = audit_hill_ciphers()
    for alpha in ("STD", "KRYPTOS"):
        assert hill[alpha]["2x2"]["linear_impossible_all_phases"] is True
        assert hill[alpha]["2x2"]["affine_impossible_all_phases"] is True
        assert hill[alpha]["3x3"]["linear_impossible_all_phases"] is True
        assert hill[alpha]["3x3"]["affine_impossible_all_phases"] is True
        assert hill[alpha]["4x4"]["linear_impossible_all_phases"] is True


def test_autokey_ciphers_impossible() -> None:
    ak = audit_autokey()
    for fam, d in ak["ciphertext_autokey"].items():
        assert d["primers_tested"] == 73
        assert d["all_impossible"] is True, f"CT-Autokey survivor in {fam}"
    for fam, d in ak["plaintext_autokey"].items():
        assert d["num_impossible"] == 35
        assert d["surviving_constrained_primers"] == []


def test_results_json_and_cpp_sweeps_integrity() -> None:
    results_path = ROOT / "results.json"
    assert results_path.exists()
    data = json.loads(results_path.read_text())
    summary = data["audit_summary"]
    assert summary["positive_controls_verified"] is True
    assert summary["k4_solved"] is False
    assert summary["grand_total_checks"] == 1_412_869_828
    assert summary["columnar_p1_22_total_survivors"] == 0
    assert data["cpp_sweeps"]["columnar_widths_2_to_10"]["total_permutations"] == 4_037_912
    assert data["cpp_sweeps"]["k3_rotational_grids"]["survivors_p1_15"] == 0
    assert data["cpp_sweeps"]["gromark_and_recurrences"]["gromark_base10_hits"] == 0
    assert data["cpp_sweeps"]["gromark_and_recurrences"]["gromark_base26_hits"] == 0
    assert data["cpp_sweeps"]["gromark_and_recurrences"]["linear_rec2_hits"] == 0
    assert data["cpp_sweeps"]["gromark_and_recurrences"]["linear_rec3_hits"] == 0
    assert data["running_key_sweep"]["self_test_passed"] is True
    assert data["running_key_sweep"]["total_exact_24_hits"] == 0
    assert (ROOT / "plots" / "kryptos_k4_forensics_board.png").exists()
