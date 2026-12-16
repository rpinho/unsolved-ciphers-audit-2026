# Unsolved Historical Ciphers — 2.16-Billion-Check Forensic Audit (2026)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25261991.svg)](https://doi.org/10.5281/zenodo.25261991)
[![Concept DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25261990.svg)](https://doi.org/10.5281/zenodo.25261990)

> **Status: ALL FOUR CIPHERS REMAIN UNSOLVED.**  
> This repository makes **zero** speculative decipherment claims. Its goal is strictly forensic and reproducible: validate every solver on exact positive controls (`K1/K2/K3` byte-exact, Beale `B2` `99.34%` / `100%` with 5 documented 1885 typos), prove exact algebraic impossibilities, run calibrated large-scale C/C++ and Monte Carlo falsification sweeps, and quantify precisely which cipher families and hoax models are mathematically ruled out.

## Executive Summary

| Cipher Target | Scale Audited | Positive Control | Key Mathematical / Statistical Findings | Honest Verdict |
| :--- | ---: | :--- | :--- | :--- |
| **[Kryptos K4](kryptos_k4/REPORT.md)** (1990, 97 chars) | **1,412,869,828** checks | `K1` (`63/63`), `K2` (`369/369`), `K3` (`336/336`) **100% byte-identical** | Two exact crib fixed points (`S` at 32, `K` at 73) rule out **all Enigma/involutory reflectors**; **45/48** periodic periods (`p=1..26, 30..48`), `2×2`/`3×3`/`4×4` linear Hill, all `438/438` CT-autokey primers, **all `1.066B` columnar (`W=2..10`) + periodic (`p=1..22`)** pairs, `31.2M` Gromark primers, `2.85M` 2nd/3rd-order recurrences, and `117.75M` running-key windows (15 books) yield **0 exact survivors**. `IoC = 0.03608` (`p = 0.432` vs uniform). | **UNSOLVED** (textbook single-layer & `W≤10, p≤22` columnar-periodic falsified) |
| **[Voynich Manuscript](voynich_manuscript/REPORT.md)** (Beinecke MS 408) | **37,427** clean EVA tokens (`226` folios) + **35,000+** perm nulls | 12 natural languages + 7 synthetic cipher/hoax controls | Conditional entropy **`h2 = 2.157` bits** (`2.012` Currier B; `2.364` digraph-collapsed) sits `0.67–1.36` bits below all 12 natural languages (`3.04–3.52`). Currier line-position MI **`z = +87.27`** (`p = 10⁻⁴`; Latin `z = -0.19`, English `+0.63`). Paragraph-initial gallows **`82.43%`** vs `6.54%` (`OR = 67.0×`, `p < 10⁻³⁰⁰`). Folio-level section-topic 5-fold CV = **`92.6%`** (`100.0%` within Currier B, `p = 0.001`) vs Rugg Cardan-grille hoax **`20.6%`** (`p = 0.834`). | **UNSOLVED** (4/5 major theories falsified; verbose/Naibbe-style syllable cipher scores `4/6`, still incomplete on line/gallows rules) |
| **[Elgar's Dorabella Cipher](dorabella_and_beale/REPORT.md)** (1897, 87 symbols) | **747,760,000** checks (`400k` MC + `720M` calibrated SA + `27.36M` deep/transp SA) | 1,000 held-out 87-char English monoalphabetic ciphers (`−356.80 ± 18.18`) | `IC = 0.05854` rules out uniform random 24-symbol noise (`p = 0.0004`); circular orientation lag-1 `cos Δθ = −0.1676` rules out stepwise musical pitch-contour (`+0.6196`, `z = −19.08`, `p < 10⁻⁵`). Calibrated SA quadgram score `−406.78` (`−403.83` deep) sits `+2.67σ` **above** frequency-matched shuffles (`p = 0.0030`) yet `−2.75σ` **below** clean monoalphabetic English (`p = 0.0190`). | **UNSOLVED** (rules out uniform noise & stepwise melody; disfavors clean monoalphabetic English) |
| **[The Beale Ciphers](dorabella_and_beale/REPORT.md)** (1885, `B1`/`B2`/`B3`) | **1,000,183** checks (`1,000,000` Gillogly perms × 490 windows + `183` book-cipher tests) | **B2** on 1776 DoI (1885 Ward offsets): **758/763 (`99.34%`)** authentic / **763/763 (`100.00%`)** with 5 documented typos (`−4.226` quadgram) | Applying the exact B2 Ward-DoI key to **B1** yields `abcdefghiijklmmnohpp` at valid positions 181–200 (`LNDS = 19/20`, `1` descent, `17`-char monotonic run): **`0 / 1,000,000`** permutations match (**`p < 1.0 × 10⁻⁶`**). Sweeping 61 public-domain 18th/19th-c texts cleanly isolates B2 on the DoI (`−4.226`) with zero English hits for B1 (`−6.914`) or B3 (`−6.852`). | **B2 VERIFIED; B1 & B3 UNSOLVED** (strongly supports **1885 hoax hypothesis**) |
| **GRAND TOTAL** | **2,161,630,011** checks (+ `35,000+` Voynich perms) | All positive controls 100% verified | Full independent blind audit in [`REFEREE.md`](REFEREE.md) | **ALL 4 UNSOLVED** |

---

## Forensic Visual Evidence Boards

### 1. Kryptos K4 (`1,412,869,828` Checks)
![Kryptos K4 Forensics Board](kryptos_k4/plots/kryptos_k4_forensics_board.png)

### 2. Voynich Manuscript (`ZL3b-n.txt` vs 12 Natural Languages & 7 Synthetic Controls)
![Voynich Forensics Board](voynich_manuscript/plots/voynich_forensics_board.png)

### 3. Elgar's Dorabella Cipher (1897) & The Beale Ciphers (1885)
![Dorabella & Beale Forensics Board](dorabella_and_beale/plots/dorabella_beale_forensics_board.png)

---

## Repository Layout

- [`kryptos_k4/`](kryptos_k4/) — Exact algebraic impossibility proofs (`src/algebraic_proofs.py`), C++17 exhaustive transposition/Gromark/recurrence/running-key engines (`src/k4_sweep.cpp`, `src/running_key_sweep.cpp`), Monte Carlo statistical forensics (`src/stats_forensics.py`), Gutenberg corpus fetcher (`src/fetch_corpus.py`), `results.json`, `REPORT.md`, and `tests/test_k4.py` (`7` tests).
- [`voynich_manuscript/`](voynich_manuscript/) — IVTFF 2.0 EVA parser (`src/eva_parser.py`) on bundled `data/ZL3b-n.txt`, conditional entropy / Zipf / Currier line-boundary / section-topic coherence engine (`src/metrics.py`, `src/corpora.py`, `src/run_audit.py`), Gutenberg corpus fetcher (`src/fetch_corpora.py`), `results.json`, `REPORT.md`, and `tests/test_voynich.py` (`7` tests).
- [`dorabella_and_beale/`](dorabella_and_beale/) — C-accelerated simulated annealing quadgram solver (`src/dorabella_solver.c`) and 1M-permutation Gillogly engine (`src/beale_mc.c`), Python audit drivers (`src/dorabella.py`, `src/beale.py`, `src/run_all.py`), canonical cipher transcriptions (`data/dorabella.json`, `data/beale.json`), Gutenberg 60-text fetcher (`src/fetch_data.py`), `results.json`, `REPORT.md`, and `tests/test_ciphers.py` (`6` tests).
- [`REFEREE.md`](REFEREE.md) — Independent blind `CLEAN_ROOM` adversarial audit report.
- [`MANIFEST.sha256`](MANIFEST.sha256) — Cryptographic SHA-256 manifest of all released files.

---

## Quickstart Verification (`20/20` Pytest)

All three verification suites run directly out of the box without downloading external Gutenberg corpora:

```bash
# Requires: python3 >= 3.10, numpy, scipy, scikit-learn, matplotlib, pytest
(cd kryptos_k4 && pytest -v tests/test_k4.py)
(cd voynich_manuscript && pytest -v tests/test_voynich.py)
(cd dorabella_and_beale && pytest -v tests/test_ciphers.py)
```

### Optional: Full Corpus Re-Download & C/C++ Re-Execution
To keep the repository lightweight (~3.6 MB), large raw Project Gutenberg `.txt` corpora are excluded from Git and can be fetched with one command per subfolder:

```bash
# 1. Kryptos K4 (14 Gutenberg texts + C++17 sweeps)
cd kryptos_k4
python3 src/fetch_corpus.py
g++ -O3 -std=c++17 -pthread src/k4_sweep.cpp -o src/k4_sweep
g++ -O3 -std=c++17 -pthread src/running_key_sweep.cpp -o src/running_key_sweep

# 2. Voynich Manuscript (11 Gutenberg natural-language controls; Hebrew abjad & ZL3b-n.txt bundled)
cd ../voynich_manuscript
python3 -m src.fetch_corpora
python3 -m src.run_audit

# 3. Dorabella & Beale (60 Gutenberg texts + C shared libraries)
cd ../dorabella_and_beale
python3 src/fetch_data.py
clang -O3 -shared -fPIC src/dorabella_solver.c -lm -o src/libdorabella.so
clang -O3 -shared -fPIC src/beale_mc.c -lm -o src/libbeale.so
python3 src/run_all.py
```

---

## Citation

If you use this audit, its positive-control suites, or its impossibility proofs, please cite:

- **Version DOI (v1.0.0):** [10.5281/zenodo.25261991](https://doi.org/10.5281/zenodo.25261991)
- **Concept DOI (all versions):** [10.5281/zenodo.25261990](https://doi.org/10.5281/zenodo.25261990)

```bibtex
@software{pinho_2026_unsolved_ciphers_audit,
  author       = {Pinho, Ricardo},
  title        = {{Unsolved Historical Ciphers — 2.16-Billion-Check Forensic Audit (Kryptos K4, Voynich Manuscript, Elgar's Dorabella Cipher, and The Beale Ciphers)}},
  month        = dec,
  year         = 2026,
  publisher    = {Zenodo},
  version      = {1.0.0},
  doi          = {10.5281/zenodo.25261991},
  url          = {https://doi.org/10.5281/zenodo.25261991}
}
```

---

## Authorship, AI-Assistance Disclosure & License

- **Author:** Ricardo Pinho (ORCID: [0009-0006-2744-2599](https://orcid.org/0009-0006-2744-2599))
- **AI-Assistance Disclosure:** Ricardo Pinho directed this investigation, specified the cryptographic hypotheses, positive-control requirements, and falsification standards. AI agents authored and executed the Python/C/C++ audit scripts, generated the forensic visualizations, and performed an independent blind clean-room referee audit (`REFEREE.md`) verifying every reported claim, positive control, and test suite.
- **License:** Dual-licensed — code under the **MIT License**, reports/data summaries/figures under **CC-BY-4.0** (see [`LICENSE`](LICENSE)).
