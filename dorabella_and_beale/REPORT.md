# Forensic Cryptographic Audit: Edward Elgar's Dorabella Cipher (1897) & The Beale Ciphers (1885)

**Audit Scope:** Reproducible, large-scale statistical, cryptanalytic, and Monte Carlo falsification audit of two classic unsolved historical ciphers — **(A) Edward Elgar's Dorabella Cipher (1897, 87 symbols)** and **(B) The Beale Ciphers (1885, Papers B1, B2 Control, and B3)**.  
**Core Principle:** Zero speculative or unverified "solved" claims — reproduce exact positive controls, run massive calibrated null/positive Monte Carlo benchmarks, and quantify precisely what is mathematically ruled out.

![Forensic Cipher Audit Board](plots/dorabella_beale_forensics_board.png)

---

## Executive Summary & Total Check Counts

| Audit Component | Scale / Check Count | Key Control / Observed Metric | Empirical *p*-Value | Honest Verdict |
| :--- | :---: | :--- | :---: | :--- |
| **Dorabella Statistical MC** | **400,000** trials (`100,000` × 4 models) | `IC = 0.05854`, `H1 = 4.030 bits`, `cos Δθ = −0.1676` | vs. Uniform IC: `p = 0.0004`<br>vs. Melody `cos Δθ`: `p < 1×10⁻⁵` | **Rules out uniform noise & stepwise musical contour** |
| **Dorabella SA Quadgram Audit** | **3,000** calibrated ciphers (`720M` evals) + `27.36M` deep/transposition evals | Dorabella = `−406.78` (deep `−403.83`)<br>English = `−356.80 ± 18.18`<br>Shuffle = `−429.73 ± 8.59`<br>Noise = `−476.72 ± 15.06` | vs. English: `p = 0.0190`<br>vs. Shuffle: `p = 0.0030`<br>vs. Noise: `p < 0.001` | **UNSOLVED** — disfavors clean monoalphabetic English; preserves genuine non-random sequential structure |
| **Beale B2 Positive Control** | **763** numbers vs. 1776 DoI (1885 Ward offsets) | **758/763 (`99.34%`)** exact on authentic 1885 pamphlet (**763/763 = `100.00%`** with 5 documented typos noted); quadgram = `−4.226` | Positive Control Verified | **VERIFIED** (`"I have deposited in the county of Bedford..."`) |
| **Beale B1 Gillogly Run Test** | **1,000,000** C-accelerated permutations (490 windows/trial) | `abcdefghiijklmmnohpp` (pos 181–200): `LNDS = 19/20`, `1` descent, `17`-char monotonic run | `0 / 1,000,000` hits<br>**`p < 1.0 × 10⁻⁶`** | **Strong hoax signature** (B1 fabricated using the DoI) |
| **Beale 61-Text Corpus Sweep** | **183** cipher-text tests (61 texts × B1/B2/B3) | B2 best = `−4.226` (DoI); B1 best = `−6.914`; B3 best = `−6.852` (noise `−7.61`) | Zero English hits for B1/B3 | **B1 & B3 UNSOLVED** — strongly favors **1885 hoax hypothesis** |

---

## Part A: Edward Elgar's Dorabella Cipher (1897)

### 1. Canonical Transcription & Geometric Structure
- **Ciphertext:** 87 symbols across 3 physical lines (`29`, `31`, `27` symbols), drawn from an alphabet capacity of **24 shapes** (8 compass orientations `A..H` in $45^\circ$ increments × `1, 2, 3` semicircular loops). Exactly **20 distinct symbols** appear (`4` unused shapes). Cross-checked against independent public transcriptions (Roberts / Pelling / `0xInsiderhq` vs. `mhartwig123`, which agree on 85/87 positions and differ only on 2 well-known ambiguous handwritten glyphs at indices 24 and 84; calibrated SA scores are invariant across both).
- **Exact Observed Statistics:**
  - **Index of Coincidence (`IC`):** `0.05854` (top 5 symbol frequencies: `11, 8, 8, 7, 6`; max = `12.64%`, matching English `E` ~`12.70%`).
  - **Unigram Shannon Entropy (`H1`):** `4.0298 bits/symbol`.
  - **Bigram Shannon Entropy (`H2`):** `5.9493 bits` (conditional `H2 − H1 = 1.9195 bits`).
  - **Uniformity vs. 24 Symbols:** $\chi^2 = 57.83$ (`p = 7.82 × 10⁻⁵`).
  - **Orientation Geometry:** Circular lag-1 cosine autocorrelation `mean cos(Δθ) = −0.1676` (loop-count lag-1 `r = −0.0607`). Orientation steps mod 8 are strongly non-uniform (`[14, 9, 5, 7, 27, 11, 6, 7]`, $\chi^2 = 33.63$, `p = 2.02 × 10⁻⁵`), driven by a `2.5×` excess of exact $180^\circ$ reversals (`Δo = 4`: 27/86 transitions, largely between the two most frequent orientations `B` [15] and `F` [23]). Orientation and loop count are also non-independent ($8\times 3$ contingency $\chi^2 = 40.18$, `dof = 14`, `p = 2.39 × 10⁻⁴`), whereas loop marginal counts (`29, 33, 25`) are uniform (`p = 0.576`).

### 2. 400,000-Trial Monte Carlo Generative Model Audit
Each generative model was evaluated across **`100,000`** length-87 synthetic trials (using held-out 19th-century English prose from 10 classic books, `4.97M` characters):

| Generative Model (`100,000` MC trials each) | Mean `IC` (`p` two-sided) | Mean `H1` bits (`p`) | Mean `H2` bits (`p`) | Mean `cos Δθ` (`p`) | Assessment |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Dorabella Observed** | **`0.05854`** | **`4.0298`** | **`5.9493`** | **`−0.1676`** | Target |
| (i) English Monoalphabetic (24-sym `I=J, U=V`) | `0.06517` (`0.3233`) | `3.9477` (`0.4034`) | `5.8973` (`0.7390`) | `−0.0080` (`0.0696`) | Unigram/bigram stats consistent |
| (ii) English Vigenère / Beaufort (`p = 2..12`) | `0.04612` (`0.0680`) | `4.2988` (`0.0287`) | `6.1996` (`0.0410`) | `−0.0001` (`0.0313`) | Mildly disfavored (`p = 2` closest) |
| (iii) Musical Pitch-Contour (8 pitches × 3 durs) | `0.06007` (`0.9830`) | `4.0509` (`0.8124`) | `5.7270` (`0.1412`) | **`+0.6196` (`< 1e-5`)** | **Strongly ruled out** by orientation lag-1 |
| (iv) Uniform Random 24-Symbol Draws | **`0.04165` (`0.0004`)** | **`4.3800` (`< 1e-5`)** | **`6.2831` (`< 1e-5`)** | `+0.0001` (`0.0269`) | **Strongly ruled out** (`p = 0.0004`) |

### 3. Falsification of Classic Claimed Solutions & C-SA Quadgram Calibration
- **Eric Sams (1970):** Claimed plaintext (`"STARTS: LARKS! IT'S CHAOTIC..."`) contains **100 letters** vs. **87 cipher symbols** (`+13` unencoded letters inserted via ad-hoc phonetic shorthand) — **FALSIFIED** as a 1-to-1 cipher mapping.
- **Bijection / Homophone Conflicts (e.g., Henderson 2011):** Dorabella contains **219 identical-symbol position pairs** across its 20 distinct symbols; claimed ad-hoc English plaintexts violate one-to-one mapping across these equivalence classes — **FALSIFIED**.
- **Javier Atance (Musical Melody):** Stepwise melodic contour predicts `mean cos(Δθ) = +0.6196 ± 0.0413`, whereas Dorabella yields `−0.1676` (`z = −19.08`, **`p < 1 × 10⁻⁵`**) — **STRONGLY DISFAVORED**.
- **Calibrated Simulated Annealing Quadgram Audit (`clang -O3`, empirical LM trained on `25.4M` chars of 50 18th/19th-c books, tested on 10 held-out books):**
  - Under the exact same SA budget (`16` restarts × `15,000` steps = `240,000` evals/cipher):
    - **Dorabella:** **`−406.78`** (alternate 2-glyph transcription: `−406.70`; deep `256 × 50,000` = `12.8M`-eval search: **`−403.83`**; best columnar/3-line transposition `columnar_k2`: `−416.56`).
    - **1,000 Held-Out 87-Char English Monoalphabetic Ciphertexts:** **`−356.80 ± 18.18`** (`p = 0.0190`, Dorabella is `−2.75σ` below clean English!).
    - **1,000 Frequency-Matched Random Shuffles of Dorabella:** **`−429.73 ± 8.59`** (`p = 0.0030`, Dorabella is `+2.67σ` **above** shuffled versions of itself!).
    - **1,000 Uniform 24-Symbol Noise Draws:** **`−476.72 ± 15.06`** (`p < 0.001`).
- **Part A Verdict:** **UNSOLVED.** Dorabella is definitively *not* uniform random noise (`p = 0.0004`) and *not* a stepwise musical pitch-contour (`p < 10⁻⁵`), and it carries genuine sequential structure (`p = 0.003` above frequency-matched shuffles). However, clean monoalphabetic English substitution (with or without standard columnar/3-line transposition) is statistically disfavored (`p = 0.019`), pointing toward noisy/abbreviated English, foreign-language text (e.g., Italian/Latin musical terms), or a more complex private cipher.

---

## Part B: The Beale Ciphers (1885: B1, B2 Control, B3)

### 1. Positive Control: Beale Paper 2 (763 Numbers)
Using the canonical 1885 Ward pamphlet sequence (`763` numbers; restoring the single Wikisource OCR merge `108 → 10, 8` at index 570 while preserving all 5 original 1885 pamphlet typos) and the documented 1885 Ward-pamphlet Declaration of Independence numbering offsets (Ward pamphlet pp. 17–18: `self-evident` as 2 words, insert `"a"` after #154 `"institute"`, remove `"a"` after #240, remove 10 words after #466 `"houses"`, split `"meantime"`, remove `"the"` after #630 and `"their"` after #677, #811=`y`, #1005=`x`):
- **Authentic 1885 Ward B2 Recovery:** **758 / 763 (`99.34%`)** exact character-by-character match to the canonical plaintext (`"ihavedepositedinthecountyofbedfordaboutfourmilesfrombufords..."`).
- **With the 5 Documented Ward Pamphlet Typos Noted** (`consistcd`, `rhousand`, `covereduith`, `thc`, `varlt`): **763 / 763 (`100.00%`)** exact recovery!
- **Raw Unadjusted 1776 DoI (no offsets):** `625 / 763` (`81.91%`).
- **English Quadgram Score:** **`−4.226`** log10/quadgram (massive `+3.38` separation above corpus noise `−7.61`).

### 2. Nickell / Gillogly Alphabetic-Run Test (`1,000,000` Permutations)
Applying the **exact B2 Ward-DoI key** to **Beale Paper 1 (520 numbers)** yields `509` valid letters (`11` numbers exceed the DoI word count of `1,309`). At valid-stream positions `181–200`, the exact decoded 20-character window is:
```
a b c d e f g h i i j k l m m n o h p p
└───────── 17-char monotonic run ────────┘
```
- **Observed Statistics:** Longest Non-Decreasing Subsequence **`LNDS = 19 / 20`**, only **`1` adjacent descent** (`o → h`), and a **`17`-character contiguous monotonically non-decreasing run** (`abcdefghiijklmmno`).
- **Exact `1,000,000`-Permutation Monte Carlo Null (`clang -O3`, scanning all `490` sliding windows per trial — full multiple-testing correction built in):**
  - Trials with `max LNDS ≥ 19`: **`0 / 1,000,000`** (**`p < 1.0 × 10⁻⁶`**)
  - Trials with `min descents ≤ 1`: **`1 / 1,000,000`** (**`p = 1.0 × 10⁻⁶`**)
  - Trials with **BOTH** `LNDS ≥ 19` and `descents ≤ 1`: **`0 / 1,000,000`** (**`p < 1.0 × 10⁻⁶`**)
- **Interpretation:** Reproduces and sharpens Gillogly (1980): it is statistically impossible (`p < 10⁻⁶`) for a cipher encrypted with an unrelated key book to produce a 19-of-20 alphabetical run when decrypted with the Declaration of Independence. This is the classic forensic fingerprint of a hoaxer fabricating B1 numbers while scanning sequentially through the Declaration of Independence.

### 3. Statistical Fingerprinting & 61-Text Public-Domain Book-Cipher Sweep

| Metric | Beale B1 (`n=520`) | Beale B2 Control (`n=763`) | Beale B3 (`n=618`) | Synthetic DoI Book Cipher (`n=200`) |
| :--- | :---: | :---: | :---: | :---: |
| **Range (Min – Max)** | `1 – 2,906` | `1 – 1,005` | `1 – 975` | `1 – 1,309` |
| **Median / Mean** | `123.0 / 273.4` | `85.0 / 161.4` | `94.5 / 154.3` | — |
| **Unique Numbers / Repeat Rate** | `298` (`0.427`) | `180` (`0.764`) | `263` (`0.574`) | `0.300 ± 0.016` |
| **Number IC** | `0.00309` | `0.00817` | `0.00467` | `0.00194 ± 0.00035` |
| **Mean Repeat-Interval Gap** | `127.5` | `109.0` | `122.0` | — |
| **Benford First-Digit $\chi^2$ (`p`)** | `52.05` (`1.6e-8`) | `34.62` (`3.1e-5`) | `60.76` (`3.3e-10`) | — |
| **Last-Digit Mod-10 $\chi^2$ (`p`)** | `47.42` (`3.3e-7`) | `80.24` (`1.4e-13`) | `38.05` (`1.7e-5`) | — |
| **Best 61-Text Quadgram** | `−6.914` (`Hamlet`) | **`−4.226` (DoI)** | `−6.852` (`Hamlet`) | — |

- **Pairwise Number-Distribution KS Tests:** `B1 vs B2` (`D = 0.172`, `p = 1.68 × 10⁻⁸`), `B1 vs B3` (`D = 0.176`, `p = 4.01 × 10⁻⁸`), `B2 vs B3` (`D = 0.126`, `p = 3.22 × 10⁻⁵`) — all three papers have statistically distinct number distributions, with B2 showing far heavier reuse of a small pool of favorite low-index words (`repeat rate = 0.764`, `number IC = 0.00817`).
- **61-Text Book-Cipher Sweep:** Sweeping 60 classic 18th/19th-century public-domain English texts (US Constitution, Federalist Papers, KJV Bible, 10 Shakespeare plays, Paine, Franklin, Austen, Dickens, Poe, Twain, Melville, Shelley, Brontë, etc.) plus the Ward-offset DoI cleanly isolates **B2 on the Declaration of Independence (`−4.226`)** while producing **zero English-like decryptions for B1 or B3** (`−6.914` and `−6.852`, indistinguishable from corpus noise `−7.61`).
- **Part B Verdict:** **B2 POSITIVE CONTROL VERIFIED (`99.34%` authentic 1885 / `100%` with 5 typos); B1 & B3 UNSOLVED.** Combined with the `p < 1.0 × 10⁻⁶` Gillogly alphabetical-run signature in B1 under the B2 key and total absence of signal across 61 historical English texts, the forensic evidence strongly supports the **1885 hoax hypothesis**.

---

## Reproducibility
- `src/fetch_data.py` — Fetches and verifies canonical Dorabella, Beale B1/B2/B3 (cross-checked against Wikisource 1885 DjVu scan), DoI, and 60 public-domain 18th/19th-c texts.
- `src/dorabella_solver.c` & `src/dorabella.py` — C-accelerated SA solver + 400k MC + 3,000 SA controls.
- `src/beale_mc.c` & `src/beale.py` — C-accelerated 1M Gillogly permutation engine + B2 positive control + 61-text sweep.
- `src/run_all.py` & `src/make_plots.py` — End-to-end execution and dark-mode forensics board.
- `tests/test_ciphers.py` — Pytest verification suite covering canonical data integrity, B2 positive control, Gillogly run detection, and Dorabella statistics.
