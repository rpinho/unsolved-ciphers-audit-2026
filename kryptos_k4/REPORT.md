# Kryptos K4 — Mathematical & Computational Forensic Audit

**Status:** **UNSOLVED** (zero speculative or unverified plaintext claims).
**Total Checks Audited:** **1,412,869,828** (~1.41 billion exact algebraic, exhaustive-transposition, recurrence, running-key, and Monte Carlo checks).
**Evidence Board:** [`plots/kryptos_k4_forensics_board.png`](plots/kryptos_k4_forensics_board.png)
**Structured Data:** [`results.json`](results.json)

---

## 1. Positive Controls (`K1`, `K2`, `K3`) & Verified `K4` Cribs

Before testing a single hypothesis on `K4`, our solver was validated against all three solved Kryptos sculpture panels (`K1`, `K2`, `K3`) and verified **100% byte-identical**:

| Panel | Cipher Type | Key / Parameters | Length | Exact Match |
| :--- | :--- | :--- | ---: | :--- |
| **K1** | Quagmire III (Kryptos-alphabet Vigenère) | `PALIMPSEST`, `KRYPTOSABCDEFGHIJLMNQUVWXZ` | 63 | **63 / 63 (100%)** |
| **K2** | Quagmire III (carved sculpture letters) | `ABSCISSA`, `KRYPTOSABCDEFGHIJLMNQUVWXZ` | 369 | **369 / 369 (100%)** |
| **K3** | Double 90° CW Rotational Transposition | `42×8 → 14×24` | 336 | **336 / 336 (100%)** |

**Verified `K4` Ciphertext (97 chars):**
```text
OBKRUOXOGHULBSOLIFBBWFLRVQQPRNGKSSOTWTQSJQSSEKZZWATJKLUDIAWINFBNYPVTTMZFPKWGDKZXTJCDIGKUHUAUEKCAR
```

**Official Jim Sanborn Plaintext Cribs (24 known positions, 0-indexed):**
- `21..24`: `EAST` ← `FLRV`
- `25..33`: `NORTHEAST` ← `QQPRNGKSS`
- `63..68`: `BERLIN` ← `NYPVTT`
- `69..73`: `CLOCK` ← `MZFPK`

---

## 2. Exact Mathematical Impossibility Proofs

### 2.1 Fixed-Point Proof (Enigma / Involutory Reflectors Ruled Out)
Contrary to informal claims that `K4` has zero self-encrypted crib letters, direct alignment proves **two exact fixed points** (`C[i] == P[i]`):
- **Index 32:** `P[32] = 'S'`, `C[32] = 'S'` (in `NORTHEA[S]T`)
- **Index 73:** `P[73] = 'K'`, `C[73] = 'K'` (in `CLOC[K]`)

Under a uniform-random 26-letter mapping, 24 positions yield an expected `24/26 = 0.923` fixed points (`P(X = 0) = 0.3901`, `P(X ≥ 2) = 0.2354`), fully consistent with a non-involutory substitution. However, **every Enigma-type cipher with an involutory reflector (`E(x) ≠ x` strictly)** is **100% mathematically impossible** on `K4`.

### 2.2 Direct Periodic Polyalphabetic Ciphers (`p = 1..48`)
Across all **6 classical periodic families** (Standard A–Z and `KRYPTOS`-keyed Vigenère, Beaufort, and Variant-Beaufort, including the exact `K1`/`K2` Quagmire III family):
- **45 out of 48 periods (`p = 1..26` and `p = 30..48`) are strictly IMPOSSIBLE**, each possessing an explicit contradicting residue pair `i ≡ j (mod p)` requiring two incompatible key shifts.
- **Only `p ∈ {27, 28, 29}` survive**, and **solely as a combinatorial shadow of the crib geometry**: the two crib blocks span `[21..33]` (max internal gap `12`) and `[63..73]` (min inter-block gap `63 − 33 = 30`), so for `27 ≤ p ≤ 29`, **zero** pairs of crib indices share a residue class mod `p`.
- Even relaxing to an **arbitrary bijective monoalphabetic substitution per residue class** (Quagmire IV / completely unconstrained 26-letter permutations per key slot), **18 of 48 periods** (`1..7, 9, 10, 14, 15, 17, 21, 25, 34, 42, 43, 45`) are **strictly IMPOSSIBLE**.

### 2.3 Hill & Affine Hill Ciphers (`2×2`, `3×3`, `4×4` mod 26)
Using exact Gaussian elimination over `GF(2)` and `GF(13)` (by CRT, `A·P + b ≡ C (mod 26)` has a solution iff it is consistent mod 2 and mod 13, tested across all block phases `0..m−1` and both Standard and `KRYPTOS` alphabets, even without enforcing `det(A)` invertibility):
- **`2×2` Linear & Affine Hill:** **IMPOSSIBLE** across all phases and both alphabets.
- **`3×3` Linear & Affine Hill:** **IMPOSSIBLE** across all phases and both alphabets.
- **`4×4` Linear Hill:** **IMPOSSIBLE** across all phases and both alphabets. *(4×4 Affine Hill has 5 unknowns per row vs. 5 complete 4-blocks in the cribs, so it is algebraically underdetermined/exact-fit on some phases and cannot be ruled out by crib blocks alone.)*

### 2.4 Autokey Ciphers (Ciphertext & Plaintext)
- **Ciphertext-Autokey (`K[i] = C[i − L]`):** **IMPOSSIBLE** for **all 73 primer lengths `L = 1..73`** across all 6 families (`438 / 438` ruled out).
- **Plaintext-Autokey (`K[i] = P[i − L]`):** **IMPOSSIBLE** for **all 35 crib-constrained primer lengths** (`L = 1..12` and `L = 30..52`) across all 6 families (`0` constrained survivors). Only `L = 13..29` and `L ≥ 53` have zero crib-to-crib pairs.

---

## 3. Massive-Scale Exhaustive Computational Sweeps (C++17, 18 Cores)

| Sweep Class | Exact Scope Audited | Checks Run | Exact Survivors | Verdict |
| :--- | :--- | ---: | ---: | :--- |
| **Columnar `W=2..10` + Periodic `p=1..22`** | All `4,037,912` permutations × 2 orders (`Sub→Trans`, `Trans→Sub`) × 6 families × `p=1..22` | **1,066,008,768** | **0** | **100% FALSIFIED** |
| **Columnar `W=2..10` + Periodic `p=23..26`** | Same `4,037,912` perms × 2 orders × 6 families × `p=23..26` | 193,819,776 | 1,054,219* | Expected `~1/26` random noise |
| **K3-Style Double Rotational Grids** | `3,660` single & double 90° CW/CCW grids × 2 orders × 6 families × `p=1..26` | 1,141,920 | **0** (`p=1..22`) | **100% FALSIFIED (`p≤22`)** |
| **Gromark (5-digit Base-10 & Base-26)** | All `100,000` primers × 26 offsets × 6 families × 2 bases | 31,200,000 | **0** | **100% FALSIFIED** |
| **2nd & 3rd-Order Affine Linear Recurrences** | All `26³` & `26⁴` recurrences mod 26 × 6 families (initialized at crib `21..23`) | 2,847,312 | **0** | **100% FALSIFIED** |
| **Running-Key / Book-Cipher Sweep** | `15` texts (`14` public-domain Gutenberg books + `K1+K2+K3` self-corpus, `19,626,574` letters, incl. Howard Carter, Tutankhamun, Maspero, Poe, Bible, Shakespeare, *War & Peace*, *Les Misérables*, *Monte Cristo*, *Ulysses*, *The Prince*) × 6 families | 117,750,804 | **0 / 24 hits** (max `9/24`, 10×) | **Consistent with random noise** |
| **Monte Carlo Statistical Controls** | `100,000` uniform-random 97-char strings | 100,000 | — | Baseline calibration |
| **Algebraic Proofs (Direct, Hill, Autokey)** | `p=1..48` × 7, Hill `2..4`, Autokey `1..73` | 1,248 | — | Exact proofs |
| **GRAND TOTAL** | | **1,412,869,828** | | **K4 UNSOLVED** |

*\*Note on `p = 23..26` columnar survivors:* At `p = 26`, only a single pair of crib indices collides mod 26 (`73 − 21 = 52 = 2×26`), so any random permutation passes with probability `1/26`. For `W = 10` (`3,628,800` permutations × 6 families = `21.77M`), random expectation is `~837,000` (observed: `965,520`). Crucially, **for every period `p = 1..22` across every columnar width `W = 2..10` (`4,037,912` permutations) and both composition orders, there are ZERO (`0`) survivors.**

For the running-key sweep (verified by an internal synthetic `24/24` positive control), the global maximum partial match across `117,750,804` windows was **9/24** (10 occurrences), right in line with Binomial`(24, 1/26)` random expectation (`~15.75` expected occurrences of `9/24`, `~0.99` expected of `≥10/24`).

---

## 4. Statistical Forensics (`100,000` Monte Carlo Controls)

- **Index of Coincidence (IoC):** `K4 = 0.03608` (`21.6th` percentile of uniform random `0.03846 ± 0.0028`, two-sided `p = 0.432`). Compare against `K1 = 0.03789`, `K2 = 0.04547`, and `K3 = 0.06615` (pure transposition, English `~0.0667`). This independently rules out **any pure transposition cipher** at `>9σ`.
- **Chi-Squared Uniformity:** `χ² = 19.06` (`df = 25`, `p = 0.7941`) — all 26 letters occur with near-uniform flatness.
- **Entropy:** Unigram `H₁ = 4.5548 bits` (`82.4th` pct); Digram `H₂ = 6.3766 bits` (`8.3rd` pct, 10 repeated digrams).
- **Autocorrelation (`lags 1..48`):** Strongest lag is `d = 7` (`9/90` matches vs. `3.46` expected, nominal `p = 0.0079`, Bonferroni-corrected `p = 0.378` — not statistically significant).

---

## 5. What Survives? (Minimal Consistent Cipher Classes)

Our 1.41-billion-check audit eliminates almost every textbook single-layer cipher and every standard columnar (`W ≤ 10`) + short/medium-period (`p ≤ 22`) compound cipher. Any true `K4` cipher mechanism must lie in one of the surviving classes:
1. **Aperiodic / Irregular Keystream:** A non-periodic running key from an unaudited/private text, one-time pad, or bespoke non-linear/hand-stepped key schedule (e.g., variable-step or keyed progression not captured by `2nd`/`3rd`-order linear recurrences).
2. **Compound Substitution + Wider or Non-Columnar Transposition:** A polyalphabetic substitution combined with a transposition outside `W ≤ 10` columnar and K3-style rotational grids (e.g., double columnar, irregular route/grille, or wider permutation), or a periodic key with `p ≥ 23` (or `p ∈ {27, 28, 29}` directly).
3. **Masking / Nulls / Interruptor / Fractionation:** Insertion of null characters (shifting effective crib indices), irregular key-reset interruptors (Sanborn's "coding chart" / hand-built method with Ed Scheidt), or fractionated systems (Bifid/Trifid/ADFGVX-like) that decouple single-letter residue classes.

---

## 6. Reproducibility

```bash
cd kryptos_k4
pytest -v tests/test_k4.py
```
