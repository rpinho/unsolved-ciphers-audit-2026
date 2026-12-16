"""Exact algebraic impossibility proofs for Kryptos K4.

Covers:
  1. Direct periodic polyalphabetic ciphers (p = 1..48) across 6 families
     (Standard A-Z & KRYPTOS-keyed Vigenere, Beaufort, Variant-Beaufort)
     plus arbitrary-tableau periodic bijective substitution (Quagmire IV).
  2. Exact fixed-point / Enigma reflector impossibility proof.
  3. Exact Hill & Affine Hill cipher impossibility (2x2, 3x3, 4x4 mod 26)
     via Gaussian elimination over GF(2) and GF(13) for both alphabets and all phases.
  4. Exact Ciphertext-Autokey (L = 1..73) and Plaintext-Autokey (testable L)
     impossibility across all 6 cipher families.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from kryptos_data import K4_CT, KRYPTOS_ALPHA, STD_ALPHA, k4_crib_map

FAMILIES = [
    ("STD_VIG", STD_ALPHA, "vig"),
    ("STD_BEAU", STD_ALPHA, "beau"),
    ("STD_VARBEAU", STD_ALPHA, "varbeau"),
    ("KRY_VIG", KRYPTOS_ALPHA, "vig"),
    ("KRY_BEAU", KRYPTOS_ALPHA, "beau"),
    ("KRY_VARBEAU", KRYPTOS_ALPHA, "varbeau"),
]


def required_key(c_idx: int, p_idx: int, mode: str) -> int:
    if mode == "vig":
        return (c_idx - p_idx) % 26
    if mode == "beau":
        return (c_idx + p_idx) % 26
    if mode == "varbeau":
        return (p_idx - c_idx) % 26
    raise ValueError(f"Unknown mode: {mode}")


def audit_direct_periodic(max_period: int = 48) -> dict[str, Any]:
    """Check exact crib consistency for periods 1..max_period across 6 families + arbitrary tableau."""
    cm = k4_crib_map()
    positions = sorted(cm.keys())
    results: dict[str, Any] = {"max_period": max_period, "families": {}, "arbitrary_tableau": {}}

    for fam_name, alpha, mode in FAMILIES:
        idx = {ch: i for i, ch in enumerate(alpha)}
        req = {pos: required_key(idx[K4_CT[pos]], idx[cm[pos]], mode) for pos in positions}
        per_p = {}
        impossible_periods = []
        surviving_periods = []
        for p in range(1, max_period + 1):
            buckets: dict[int, list[tuple[int, int]]] = {}
            for pos in positions:
                buckets.setdefault(pos % p, []).append((pos, req[pos]))
            contradictions = []
            for r, items in sorted(buckets.items()):
                vals = {k for _, k in items}
                if len(vals) > 1:
                    # Record first concrete contradicting pair
                    first_pos, first_k = items[0]
                    for pos2, k2 in items[1:]:
                        if k2 != first_k:
                            contradictions.append(
                                {
                                    "residue": r,
                                    "pos1": first_pos,
                                    "pos2": pos2,
                                    "k1": alpha[first_k],
                                    "k2": alpha[k2],
                                }
                            )
                            break
            if contradictions:
                impossible_periods.append(p)
            else:
                surviving_periods.append(p)
            per_p[str(p)] = {
                "survives": len(contradictions) == 0,
                "num_contradicting_residues": len(contradictions),
                "witness": contradictions[0] if contradictions else None,
                "constrained_residues": len(buckets),
                "free_residues": p - len(buckets),
            }
        results["families"][fam_name] = {
            "impossible_periods": impossible_periods,
            "surviving_periods": surviving_periods,
            "num_impossible": len(impossible_periods),
            "num_surviving": len(surviving_periods),
            "by_period": per_p,
        }

    # Arbitrary bijective substitution per residue class (Quagmire IV / arbitrary monoalphabetic per slot)
    arb_imp = []
    arb_surv = []
    arb_by_p = {}
    for p in range(1, max_period + 1):
        contradictions = []
        for r in range(p):
            pts = [(pos, cm[pos], K4_CT[pos]) for pos in positions if pos % p == r]
            p_to_c: dict[str, tuple[int, str]] = {}
            c_to_p: dict[str, tuple[int, str]] = {}
            for pos, pch, cch in pts:
                if pch in p_to_c and p_to_c[pch][1] != cch:
                    contradictions.append(
                        {"residue": r, "type": "P->C_conflict", "pos1": p_to_c[pch][0], "pos2": pos, "P": pch, "C1": p_to_c[pch][1], "C2": cch}
                    )
                else:
                    p_to_c[pch] = (pos, cch)
                if cch in c_to_p and c_to_p[cch][1] != pch:
                    contradictions.append(
                        {"residue": r, "type": "C->P_conflict", "pos1": c_to_p[cch][0], "pos2": pos, "C": cch, "P1": c_to_p[cch][1], "P2": pch}
                    )
                else:
                    c_to_p[cch] = (pos, pch)
        if contradictions:
            arb_imp.append(p)
        else:
            arb_surv.append(p)
        arb_by_p[str(p)] = {
            "survives": len(contradictions) == 0,
            "num_contradictions": len(contradictions),
            "witness": contradictions[0] if contradictions else None,
        }
    results["arbitrary_tableau"] = {
        "impossible_periods": arb_imp,
        "surviving_periods": arb_surv,
        "num_impossible": len(arb_imp),
        "num_surviving": len(arb_surv),
        "by_period": arb_by_p,
    }
    return results


def _has_solution_mod_prime(A_rows: list[list[int]], b_vals: list[int], p: int) -> bool:
    """Exact Gaussian elimination over GF(p) to test consistency of A x = b (mod p)."""
    if not A_rows:
        return True
    m = len(A_rows)
    n = len(A_rows[0])
    M = [[val % p for val in row] + [b % p] for row, b in zip(A_rows, b_vals)]
    row = 0
    for col in range(n):
        pivot = None
        for r in range(row, m):
            if M[r][col] % p != 0:
                pivot = r
                break
        if pivot is None:
            continue
        M[row], M[pivot] = M[pivot], M[row]
        inv = pow(M[row][col], p - 2, p)
        M[row] = [(x * inv) % p for x in M[row]]
        for r in range(m):
            if r != row and M[r][col] != 0:
                factor = M[r][col]
                M[r] = [(M[r][c] - factor * M[row][c]) % p for c in range(n + 1)]
        row += 1
        if row == m:
            break
    # Check for 0 = nonzero row
    for r in range(row, m):
        if all(M[r][c] == 0 for c in range(n)) and M[r][n] != 0:
            return False
    return True


def audit_hill_ciphers() -> dict[str, Any]:
    """Prove algebraic impossibility of linear and affine Hill ciphers (2x2, 3x3, 4x4 mod 26).

    By CRT, A*P + b = C (mod 26) has a solution iff it has a solution mod 2 AND mod 13.
    We test EVERY row of A independently (no invertibility constraint needed — if even
    non-invertible matrices fail, invertible Hill matrices are strictly impossible!).
    """
    cm = k4_crib_map()
    crib_set = set(cm.keys())
    out: dict[str, Any] = {}

    for alpha_name, alpha in [("STD", STD_ALPHA), ("KRYPTOS", KRYPTOS_ALPHA)]:
        idx = {ch: i for i, ch in enumerate(alpha)}
        out[alpha_name] = {}
        for dim in (2, 3, 4):
            dim_res = {"linear_impossible_all_phases": True, "affine_impossible_all_phases": True, "phases": {}}
            for phase in range(dim):
                # Collect all complete dim-blocks inside cribs starting at i == phase (mod dim)
                blocks = []
                for start in range(phase, len(K4_CT) - dim + 1, dim):
                    if all((start + k) in crib_set for k in range(dim)):
                        p_vec = [idx[cm[start + k]] for k in range(dim)]
                        c_vec = [idx[K4_CT[start + k]] for k in range(dim)]
                        blocks.append((start, p_vec, c_vec))
                # Test linear (A*p = c) and affine (A*p + b = c) for every output coordinate j in 0..dim-1
                lin_mod2 = True
                lin_mod13 = True
                aff_mod2 = True
                aff_mod13 = True
                for j in range(dim):
                    A_lin = [p for _, p, _ in blocks]
                    A_aff = [p + [1] for _, p, _ in blocks]
                    b_j = [c[j] for _, _, c in blocks]
                    if not _has_solution_mod_prime(A_lin, b_j, 2):
                        lin_mod2 = False
                    if not _has_solution_mod_prime(A_lin, b_j, 13):
                        lin_mod13 = False
                    if not _has_solution_mod_prime(A_aff, b_j, 2):
                        aff_mod2 = False
                    if not _has_solution_mod_prime(A_aff, b_j, 13):
                        aff_mod13 = False
                lin_ok = lin_mod2 and lin_mod13
                aff_ok = aff_mod2 and aff_mod13
                if lin_ok:
                    dim_res["linear_impossible_all_phases"] = False
                if aff_ok:
                    dim_res["affine_impossible_all_phases"] = False
                dim_res["phases"][str(phase)] = {
                    "num_complete_blocks": len(blocks),
                    "linear_consistent_mod2": lin_mod2,
                    "linear_consistent_mod13": lin_mod13,
                    "linear_survives": lin_ok,
                    "affine_consistent_mod2": aff_mod2,
                    "affine_consistent_mod13": aff_mod13,
                    "affine_survives": aff_ok,
                }
            out[alpha_name][f"{dim}x{dim}"] = dim_res
    return out


def audit_autokey() -> dict[str, Any]:
    """Test exact Ciphertext-Autokey (L=1..73) and Plaintext-Autokey (L=1..73) across 6 families."""
    cm = k4_crib_map()
    positions = sorted(cm.keys())
    out: dict[str, Any] = {"ciphertext_autokey": {}, "plaintext_autokey": {}}

    for fam_name, alpha, mode in FAMILIES:
        idx = {ch: i for i, ch in enumerate(alpha)}
        req = {pos: required_key(idx[K4_CT[pos]], idx[cm[pos]], mode) for pos in positions}

        # Ciphertext-autokey: K[i] = C[i - L] for all i >= L.
        ct_surviving = []
        ct_tested = 0
        for L in range(1, 74):
            ct_tested += 1
            ok = True
            for pos in positions:
                if pos >= L:
                    if req[pos] != idx[K4_CT[pos - L]]:
                        ok = False
                        break
            if ok:
                ct_surviving.append(L)
        out["ciphertext_autokey"][fam_name] = {
            "primers_tested": ct_tested,
            "surviving_primers": ct_surviving,
            "all_impossible": len(ct_surviving) == 0,
        }

        # Plaintext-autokey: K[i] = P[i - L] whenever both pos and pos-L are in cribs.
        pt_impossible = []
        pt_unconstrained = []
        pt_surviving_constrained = []
        for L in range(1, 74):
            pairs = [pos for pos in positions if (pos - L) in cm]
            if not pairs:
                pt_unconstrained.append(L)
                continue
            ok = all(req[pos] == idx[cm[pos - L]] for pos in pairs)
            if ok:
                pt_surviving_constrained.append({"L": L, "matched_pairs": len(pairs)})
            else:
                pt_impossible.append(L)
        out["plaintext_autokey"][fam_name] = {
            "impossible_primers": pt_impossible,
            "num_impossible": len(pt_impossible),
            "unconstrained_primers": pt_unconstrained,
            "surviving_constrained_primers": pt_surviving_constrained,
        }

    return out


def audit_fixed_points() -> dict[str, Any]:
    cm = k4_crib_map()
    fixed = [{"index": i, "char": K4_CT[i]} for i in sorted(cm) if K4_CT[i] == cm[i]]
    return {
        "total_crib_positions": len(cm),
        "fixed_points": fixed,
        "count": len(fixed),
        "expected_uniform": len(cm) / 26.0,
        "enigma_reflector_impossible": len(fixed) > 0,
    }


def run_all_algebraic_proofs() -> dict[str, Any]:
    return {
        "fixed_points": audit_fixed_points(),
        "direct_periodic": audit_direct_periodic(48),
        "hill_ciphers": audit_hill_ciphers(),
        "autokey": audit_autokey(),
    }


if __name__ == "__main__":
    res = run_all_algebraic_proofs()
    print("=== FIXED POINTS ===")
    print(json.dumps(res["fixed_points"], indent=2))
    print("\n=== DIRECT PERIODIC (p=1..48) ===")
    for fam, d in res["direct_periodic"]["families"].items():
        print(f"  {fam:12s}: {d['num_impossible']:2d}/48 IMPOSSIBLE | surviving={d['surviving_periods']}")
    arb = res["direct_periodic"]["arbitrary_tableau"]
    print(f"  {'ARB_TABLEAU':12s}: {arb['num_impossible']:2d}/48 IMPOSSIBLE | surviving={arb['surviving_periods']}")
    print("\n=== HILL & AFFINE HILL ===")
    for alpha_name, d in res["hill_ciphers"].items():
        for dim, dd in d.items():
            print(f"  {alpha_name:7s} {dim}: linear_all_imp={dd['linear_impossible_all_phases']}, affine_all_imp={dd['affine_impossible_all_phases']}")
    print("\n=== AUTOKEY ===")
    for fam, d in res["autokey"]["ciphertext_autokey"].items():
        print(f"  CT-Autokey {fam:12s}: all_impossible={d['all_impossible']} (tested 1..73)")
    for fam, d in res["autokey"]["plaintext_autokey"].items():
        print(f"  PT-Autokey {fam:12s}: impossible={d['num_impossible']}, surviving_constrained={d['surviving_constrained_primers']}")
