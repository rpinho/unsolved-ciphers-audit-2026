# Independent Clean-Room Referee Audit Report (`REFEREE.md`)

**Audit Date:** 2026-12-16  
**Audited Release Bundle:** `unsolved-ciphers-audit-2026` (`README.md`, `LICENSE`, `kryptos_k4/`, `voynich_manuscript/`, `dorabella_and_beale/`)  
**Scope:** Independent adversarial code audit, mathematical & statistical verification, claim-to-data cross-check against `results.json`, and test-suite execution across all three modules.

---

## **VERDICT: `VERDICT: ACCEPT_WITH_EDITS` → ALL EDITS APPLIED & VERIFIED**

Every core cryptographic proof, positive control (`K1`/`K2`/`K3` byte-identical, Beale `B2` `758/763` authentic / `763/763` with 5 typos, Voynich 12 natural languages + 7 synthetic controls), C/C++ search engine, and all **20/20** `pytest` checks passed independent adversarial verification. **Zero `FATAL` flaws** exist, and the release strictly maintains an honest **UNSOLVED** scientific posture across all four historical cipher targets.

All **2 `MAJOR`** prose-to-data staleness findings and all **`MINOR`** precision/packaging items identified during the blind audit were corrected at the source and re-verified before publication (see **Section 5: Post-Audit Resolution Log**).

---

## 1. Summary Table Across All 3 Modules

| Module | Positive Controls Verified | Pytest Suite | Core Mathematics & Controls Audit | Claim-to-Data Consistency (`REPORT.md` / `README.md` vs `results.json`) |
| :--- | :--- | :---: | :--- | :--- |
| **`kryptos_k4/`** | `K1` (`63/63`), `K2` (`369/369`), `K3` (`336/336`) **100% byte-identical**; running-key synthetic `24/24` self-test passed | **7 / 7 PASSED** (`test_k4.py`) | **SOUND.** Fixed points (`S` at `32`, `K` at `73`), `45/48` periodic impossibility (`27..29` crib-gap shadow), `18/48` arbitrary-tableau impossibility, Hill `2×2`/`3×3` (linear+affine) & `4×4` linear CRT proofs, `438/438` CT-autokey & `35` constrained PT-autokey proofs, `1.066B` columnar (`W=2..10, p=1..22`) + `3,660` K3 rotational grids (`0` survivors `p≤22`), `31.2M` Gromark, `2.85M` 2nd/3rd-order recurrences, and `117.75M` running-key windows all verified. | **RESOLVED.** Grand total (`1,412,869,828`) and all sweep totals match `results.json`. Minor precision edits (`8` → `10` repeated digrams, `0.0029` → `0.0028` IoC SD, `15.75`/`0.99` Binomial expectations, `14` Gutenberg + `K1-K3` self-corpus wording) applied. |
| **`voynich_manuscript/`** | `12` natural languages (`h2 = 3.04–3.52`) + `7` synthetic cipher/hoax controls (`h2 = 2.03–4.62`); Latin/English line-position negative controls (`z = -0.19, +0.63`) | **7 / 7 PASSED** (`test_voynich.py`) | **SOUND.** Live `ZL3b-n.txt` parsing matches `results.json["corpus_summary"]` 100% (`226` folios, `5,225` loci, `37,427` clean tokens, `8,290` types). `h2 = 2.157` (`2.364` digraph-collapsed), Currier line-pos MI (`z = +87.27`, `p = 1e-4`), gallows enrichment (`82.43%` vs `6.54%`, `OR = 67.02×`), and section CV (`92.6%` / `100.0%` Currier-B) verified—including with **strict in-fold TF-IDF** (`93.6%` / `100.0%`) and **holding Currier B + Scribal Hand 2 constant** (`100.0%` CV). | **RESOLVED.** Stale Section Breakdown table (lines 27–35), Currier line/word counts (`3,880` lines / `33,469` words), and Zipf `R² ≈ 0.98` (`0.9785`) synced to `results.json`. |
| **`dorabella_and_beale/`** | **Beale `B2`** on 1776 DoI (1885 Ward offsets): **758/763 (`99.34%`)** authentic / **763/763 (`100.00%`)** with 5 documented typos (`-4.226` quadgram); **Dorabella** `1,000` held-out English controls (`-356.80 ± 18.18`) | **6 / 6 PASSED** (`test_ciphers.py`) | **SOUND.** Dorabella `IC = 0.05854`, `219` same-symbol pairs, `400k` MC trials, and `3,000` calibrated C-SA evaluations (`-406.78` vs English `-356.80`, `p = 0.0190`; vs shuffle `-429.73`, `p = 0.0030`; vs noise `0/1,000`, `p < 0.001`) verified. Beale `B1` Gillogly (`abcdefghiijklmmnohpp` at 0-indexed `181..200`, `LNDS = 19/20`, `1` descent, `17`-char run) gives `0/1,000,000` perms (`p < 1.0e-6`) across all `490` windows/trial. | **RESOLVED.** Eric Sams (`100` letters, `+13`), `219` same-symbol pairs, musical contour `cos Δθ = +0.6196 ± 0.0413` (`z = −19.08`), MC `orient_cos_lag1` table, alt SA score (`−406.70`), and `beale.py` docstring typo synced across `REPORT.md`, `README.md`, `dorabella.py`, `beale.py`, and `results.json`. |
| **TOTAL** | All positive/negative controls verified | **20 / 20 PASSED** | Zero `FATAL` issues | **All `2` `MAJOR` + `5` `MINOR` edits applied & verified** |

---

## 2. Findings Categorized by Severity (Original Blind Audit)

### `FATAL`
- **NONE.** No mathematical errors, tautologies, broken positive controls, speculative decipherment claims, or falsified test suites were found.

### `MAJOR` (Both Resolved)
1. **`voynich_manuscript/REPORT.md`:** Contained a stale per-section loci/token/type breakdown table and stale Currier line-count (`3,646` / `32,126` vs. `3,880` / `33,469` in `results.json` and live parser).
2. **`dorabella_and_beale/REPORT.md` & `README.md`:** Retained five pre-revision Dorabella summary numbers (`109` vs `100` Sams letters; `235` vs `219` same-symbol pairs; `z = −17.4` vs `−19.08`; pre-revision `orient_cos_lag1` MC `p`-values; `−408.50` vs `−406.70` alt SA score).

### `MINOR` (All Resolved or Documented)
1. **`kryptos_k4/REPORT.md`:** `8` → `10` repeated digrams; `0.0029` → `0.0028` IoC SD; `15` texts clarified as `14` Gutenberg + `K1-K3` self-corpus; Binomial expectations `15.75` (`9/24`) and `0.99` (`≥10/24`).
2. **`kryptos_k4` Transposition Scope Note:** `k4_sweep.cpp` audits standard columnar encryption (`write row-major, read keyed columns`) for `W = 2..10, p = 1..26`. Independent referee sensitivity check verified inverse columnar (`W = 2..6, p = 1..12`) also yields `0` survivors; inverse columnar `W = 7..10` and underdetermined `4×4` affine Hill phases remain outside the strictly falsified envelope.
3. **`voynich_manuscript` ML Hygiene & Confounder Check:** Independent re-run with `TfidfVectorizer` fitted strictly inside each training fold reproduced `93.6%` (4-sec), `89.4%` (5-sec), and `100.0%` (Currier-B only). Holding both Currier B and Scribal Hand 2 constant (`n = 39`) still yielded `100.0%` 5-fold CV accuracy (`F1 = 1.000`). Zipf `R²` clarified to `≈ 0.98` (`0.9785`).
4. **`dorabella_and_beale` Docstring Typo:** Fixed `abfdefghiijklmmnohpp` → `abcdefghiijklmmnohpp` in `src/beale.py` line 12.
5. **Release Finalization:** `REFEREE.md` and `MANIFEST.sha256` bundled; `.pytest_cache/` and `__pycache__/` removed before `release-check` and `egress-gate`.

---

## 3. Honesty & Scope Audit

- **Zero Speculative Decipherments:** Verified across `README.md`, all three `REPORT.md` files, and all `results.json` outputs. Every cipher (`K4`, `Voynich`, `Dorabella`, `Beale B1 & B3`) is explicitly labeled **`UNSOLVED`**; `Beale B2` and `K1/K2/K3` are strictly scoped as positive controls.
- **P-Value & Multiple-Testing Honesty:**
  - `kryptos_k4`: Bonferroni correction across 48 autocorrelation lags (`0.00787 × 48 = 0.378`) properly applied; `p = 23..26` columnar survivors properly explained as `~1/26` random collisions.
  - `voynich_manuscript`: Empirical permutation `p`-values use the conservative `(k + 1)/(N + 1)` estimator (`10⁻⁴` for `0/10,000`; `0.001` for `0/1,000`); Fisher exact underflow (`log10(p) = -547.6`) accurately reported as `p < 10⁻³⁰⁰`.
  - `dorabella_and_beale`: Beale `B1` Gillogly permutations scan all 490 sliding 20-char windows per trial (`0/1,000,000` → `p < 1.0 × 10⁻⁶`).
- **AI-Assistance Disclosure:** `README.md` provides a truthful AI-assistance and human-direction disclosure alongside author ORCID attribution and dual MIT / CC-BY-4.0 licensing (`LICENSE`).

---

## 4. Independent Verification Log

1. **Test Suites (`20 / 20` passed):**
   - `pytest -v kryptos_k4/tests/test_k4.py` → **`7 passed`**
   - `pytest -v voynich_manuscript/tests/test_voynich.py` → **`7 passed`**
   - `pytest -v dorabella_and_beale/tests/test_ciphers.py` → **`6 passed`**
2. **Independent Code & Mathematical Re-Verification:**
   - Verified `1,412,869,828` K4 check arithmetic, CRT Hill solver, inverse columnar `W = 2..6, p = 1..12` (`0` survivors), `10` K4 repeated digrams, and Binomial expectations.
   - Verified live `ZL3b-n.txt` parsing against `results.json["corpus_summary"]`, `h0/h1/h2` (`2.157` / `2.364`), `3,880` Currier lines (`33,469` words), strict in-fold TF-IDF CV (`93.56%` / `100.0%`), and Currier-B + Hand-2 controlled CV (`100.0%`).
   - Verified Eric Sams `100` letters (`+13`), `219` Dorabella same-symbol pairs, `alt_transcription_87` (`2/87` diffs at `24, 84`), SA `z`-scores (`+2.67` vs shuffle, `−2.75` vs English), Beale `B2` 5 Ward typo positions (`222, 530, 666, 701, 722`), and `1,000,000`-trial Gillogly histogram sums.

---

## 5. Post-Audit Resolution Log (2026-12-16)

All `2` `MAJOR` and `5` `MINOR` findings above were fixed directly in the source files, re-exported to the release bundle, and re-verified with `20/20` `pytest` passing, `release-check` **PASS**, and `egress-gate scan .` **PASS**.
