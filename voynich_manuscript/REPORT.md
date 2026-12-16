# Voynich Manuscript (Beinecke MS 408): Quantitative Statistical & Cipher-Falsification Audit

> **Scientific Position:** Zero decipherment claims. Every result below is computed directly from the public **René Zandbergen `ZL3b-n.txt` (IVTFF 2.0, Version 3b, 2025-05-13)** EVA transcription, benchmarked against **12 authentic natural-language corpora** (including consonantal Hebrew abjad) and **7 synthetic cipher / hoax controls**, with exact Monte Carlo permutation nulls (`10,000` within-line permutations; `1,000` section-label permutations).

![Voynich Forensics Evidence Board](plots/voynich_forensics_board.png)

---

## 1. Corpus Verification & Structural Inventory (`ZL3b-n.txt`)

| Metric | Count |
| :--- | ---: |
| **Total Folios** | **226** |
| **Total Loci (Lines + Labels)** | **5,225** |
| **Paragraph Running-Text Lines (`P`)** | **4,119** |
| **Total Raw Tokens** | **37,726** |
| **Total Clean EVA Tokens** (strictly `[a-z]+`, excluding `?`/`*`/`@`) | **37,427** |
| **Unique Clean Word Types** | **8,290** |
| **EVA Alphabet Size (excluding space)** | **25** (`abcdefghijklmnopqrstuvxyz`) |

### Breakdown by Currier Language (`$L`) & Thematic Section (`$I`)

| Subset | Folios | Loci | Clean Tokens | Unique Types |
| :--- | ---: | ---: | ---: | ---: |
| **Currier Language A** (`$L=A`) | 114 | 1,821 | 10,972 | 3,572 |
| **Currier Language B** (`$L=B`) | 82 | 2,649 | 23,200 | 4,991 |
| **Unclassified** (`$L=?`) | 30 | 755 | 3,255 | 1,589 |
| **Herbal (`H`)** | 129 | 1,640 | 10,845 | 3,591 |
| **Recipes / Stars (`S`)** | 25 | 1,164 | 11,586 | 3,275 |
| **Biological / Balneological (`B`)** | 19 | 861 | 6,306 | 1,477 |
| **Pharmaceutical (`P`)** | 16 | 458 | 2,517 | 1,117 |
| **Zodiac (`Z`)** | 12 | 335 | 1,290 | 758 |
| **Cosmological (`C`)** | 10 | 241 | 1,669 | 842 |
| **Astronomical (`A`)** | 8 | 240 | 868 | 606 |
| **Text-only (`T`)** | 7 | 286 | 2,346 | 977 |

*(Scribal hands `$H`: Hand 1 = 113 folios, Hand 2 = 46, Hand 3 = 33, Hand 4 = 26, Hand 5 = 7, Unknown = 1.)*

---

## 2. Conditional Character Entropy (`h0`, `h1`, `h2`) & Lexical Forensics

All natural-language corpora were matched to Voynich's exact token length (`37,427` words, or full corpus if shorter) to eliminate finite-sample entropy bias. Standard space-included entropies (`bits/char`, Bennett 1976 / Stolfi / Zandbergen convention):

| Corpus / Control | `h0` | `h1` | **`h2`** | Mean Len | Var | Fano ($\sigma^2/\mu$) | Binom TVD | Zipf $\alpha$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Voynich (ALL)** | 4.700 | 3.873 | **2.157** | 5.09 | 3.82 | **0.75** | **0.067** | **1.02** |
| **Voynich Currier A** | 4.644 | 3.846 | **2.198** | 5.03 | 4.48 | 0.89 | 0.082 | 0.97 |
| **Voynich Currier B** | 4.644 | 3.873 | **2.012** | 5.13 | 3.42 | **0.67** | **0.070** | 1.06 |
| **Voynich EVA-Digraph-Collapsed** | 5.088 | 3.849 | **2.364** | 4.33 | 2.96 | **0.68** | **0.025** | 1.02 |
| *Spanish (Don Quijote)* | 4.644 | 3.971 | 3.036 | 4.34 | 6.36 | 1.47 | 0.232 | 1.03 |
| *Portuguese (Os Lusíadas)* | 4.644 | 3.924 | 3.081 | 4.43 | 6.17 | 1.39 | 0.181 | 0.92 |
| *Italian (Divina Commedia)* | 4.585 | 3.942 | 3.092 | 4.11 | 4.94 | 1.20 | 0.159 | 1.01 |
| *French (Candide)* | 4.755 | 3.983 | 3.157 | 4.58 | 6.31 | 1.38 | 0.208 | 1.03 |
| *German (Faust)* | 4.755 | 4.057 | 3.161 | 4.84 | 6.10 | 1.26 | 0.188 | 1.00 |
| *Dutch (Max Havelaar)* | 4.755 | 4.040 | 3.193 | 4.63 | 7.33 | 1.58 | 0.267 | 1.04 |
| *Finnish (Kalevala)* | 4.644 | 3.854 | 3.205 | 6.63 | 6.89 | 1.04 | 0.175 | 0.69 |
| *Middle English (Chaucer)* | 4.755 | 4.019 | 3.274 | 3.92 | 4.37 | 1.12 | 0.123 | 1.03 |
| *Latin (Caesar, De Bello Gallico)* | 4.644 | 4.011 | 3.297 | 6.00 | 8.43 | 1.40 | 0.194 | 0.86 |
| *English (Pride & Prejudice)* | 4.755 | 4.101 | 3.315 | 4.41 | 5.98 | 1.36 | 0.202 | 1.07 |
| *Polish (Pan Tadeusz)* | 4.700 | 4.213 | 3.363 | 5.28 | 7.58 | 1.44 | 0.184 | 0.85 |
| *Hebrew Abjad (WLC Gen+Exod)* | 4.524 | 3.950 | **3.521** | 3.79 | 1.45 | 0.38 | 0.067 | 0.88 |
| `Monoalphabetic (Latin)` | 4.644 | 4.011 | **3.297** | 6.00 | 8.43 | 1.40 | 0.194 | 0.86 |
| `Vigenère k=5 (Latin)` | 4.755 | 4.524 | **4.146** | 6.00 | 8.43 | 1.40 | 0.194 | 0.69 |
| `Vigenère k=10 (Latin)` | 4.755 | 4.570 | **4.334** | 6.00 | 8.43 | 1.40 | 0.194 | 0.66 |
| `Homophonic 52-sym (Latin)` | 5.728 | 5.340 | **4.616** | 6.00 | 8.43 | 1.40 | 0.194 | 0.79 |
| `Vowel-Stripped Latin Abjad` | 4.322 | 3.543 | **3.104** | 3.33 | 3.19 | 0.96 | 0.105 | 0.93 |
| `Verbose / Naibbe Cipher (Latin)` | 4.088 | 3.704 | **2.031** | 4.84 | 2.31 | **0.48** | **0.079** | 1.53 |
| `Rugg (2004) Cardan-Grille Hoax` | 4.088 | 3.840 | **2.322** | 5.10 | 1.87 | **0.37** | **0.026** | **0.32** |

### Key Findings from Section 2
1. **Extreme Low-`h2` Outlier (Not an EVA Artifact):** Voynich's `h2 = 2.157` bits (Currier B = `2.012`) sits **0.88–1.36 bits below** all 12 natural languages (`3.036–3.521` bits). Crucially, collapsing EVA's multi-character ligatures (`ch, sh, cth, ckh, cph, cfh, iin, iiin`) into single glyphs raises `h2` only to **`2.364` bits** — still **0.67+ bits below** the lowest natural language!
2. **Binomial Word-Length Concentration:** Every European language is overdispersed ($\sigma^2/\mu \in [1.04, 1.58]$, Binomial TVD `0.123–0.267`). Voynich is sharply **underdispersed / sub-Poisson** ($\sigma^2/\mu = 0.75$, Currier B = `0.67`, Binomial TVD = `0.067` raw and `0.025` digraph-collapsed).
3. **Zipf's Law (`α = 1.02`, `R² ≈ 0.98` [`0.9785`]):** Voynich exhibits canonical natural-language Zipf scaling, whereas our uniform Rugg Cardan-grille hoax collapses to a flat `α = 0.32`.

---

## 3. Currier's Line-Boundary & Gallows Anomalies (`10,000` Permutation Nulls)

Evaluated over all `3,880` paragraph lines with $\ge 4$ words (`33,469` words), compared against **10,000 exact within-line word-order permutations** AND against Latin and English formatted into Voynich's exact line-length sequence:

| Test | Observed (bits / rate) | Null Mean ± SD | $z$-score | Exact $p$-value (`10,000` perms) |
| :--- | :---: | :---: | :---: | :---: |
| **Voynich Word-Position MI** | `0.4835` bits | `0.2549 ± 0.0026` | **+87.27** | **`1.0 × 10⁻⁴`** (0/10,000) |
| *Latin Negative Control (same line lengths)* | `0.3386` bits | `0.3393 ± 0.0036` | `-0.19` | `0.573` (null) |
| *English Negative Control (same line lengths)* | `0.1489` bits | `0.1476 ± 0.0020` | `+0.63` | `0.261` (null) |
| **Voynich Line-Initial 1st-Char MI** | `0.0808` bits | `0.0007 ± 0.0002` | **+420.55** | **`1.0 × 10⁻⁴`** |
| **Voynich Line-Final Last-Char MI** | `0.0500` bits | `0.0005 ± 0.0001` | **+347.00** | **`1.0 × 10⁻⁴`** |
| **Paragraph-Initial Gallows (`p/t/k/f`)** | **82.43%** (`610/740`) | **6.54%** (non-para-init) | **OR = 67.02×** | **Fisher `p < 10⁻³⁰⁰`**, perm `1.0 × 10⁻⁴` |

- **Strongest Line-Initial Enrichments:** `p` (**6.14×**), `t` (**3.47×**), `y` (**3.10×**); strongly avoided at line start: `a` (**0.07×**), `c` (**0.20×**).
- **Strongest Line-Final Enrichments:** `g` (**6.93×**), `m` (**6.15×** — `15.9%` of line-final words end in `m` vs `2.6%` overall!).
- **Conclusion:** In Voynich, the **physical manuscript line acts as a functional linguistic/encoding unit** — a property completely absent from normal European prose (`z = -0.19` in Latin, `+0.63` in English).

---

## 4. Section-Topic Vocabulary Coherence ("Hoax Killer Test")

Folio-level TF-IDF (`min_df=2`, `sublinear_tf=True`) + Stratified 5-Fold CV (`LinearSVC`) + K-Means `NMI` + `1,000` label-permutation nulls:

| Dataset / Control | Folios | 5-Fold CV Acc | Macro-F1 | K-Means NMI | Perm $z$ | Exact $p$-value |
| :--- | ---: | :---: | :---: | :---: | :---: | :---: |
| **Voynich (4 Major Sections: H, B, A+Z+C, S)** | 202 | **92.6%** | **90.5%** | **0.503** | **+59.5** | **`0.001`** |
| **Voynich (5 Sections: + Pharmaceutical)** | 218 | **89.5%** | **84.8%** | **0.435** | **+54.7** | **`0.001`** |
| **Voynich WITHIN Currier B ONLY (H-B, B, S)** | 74 | **100.0%** | **100.0%** | **0.541** | **+11.3** | **`0.001`** |
| **Uniform Rugg (2004) Cardan-Grille Hoax** | 180 | **20.6%** | **20.7%** | **0.017** | `-0.9` | **`0.834` (Chance)** |
| *Verbose / Naibbe Cipher (4-Topic Control)* | 140 | **93.6%** | **93.5%** | **0.852** | `+16.0` | `0.002` |

- **Crucial Confound Control:** Holding Currier Language B strictly constant (`n = 74` folios across Herbal-B, Balneological, and Recipes) yields **100.0% 5-fold CV accuracy (`p = 0.001`)**. Section-specific vocabulary is **not** merely a Currier A/B dialect artifact — the manuscript encodes genuine, illustration-correlated topical structure (e.g., Herbal: `chor, cthy, daiin, chol`; Balneological: `qol, qokain, shedy, qokedy`; Astronomical: `oteos, oteey, oteody`; Pharmaceutical: `qokeol, okeol, cheol`; Recipes: `qokeedy, qokaiin, lkaiin`).

---

## 5. Explicit 5-Theory Quantitative Falsification Scorecard

| Theory | Low `h2` | Binom Len | Zipf/Heaps | Line MI | Gallows | Topics | Score | Verdict |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **1. Monoalphabetic Substitution (Latin/European)** | FAIL | FAIL | PASS | FAIL | FAIL | PASS | `2/6` | **FALSIFIED** |
| **2. Polyalphabetic / Vigenère Cipher** | FAIL | FAIL | FAIL | FAIL | FAIL | PARTIAL | `0.5/6` | **FALSIFIED** |
| **3. Uniform Rugg (2004) Cardan-Grille Hoax** | PASS | PASS | PARTIAL | FAIL | FAIL | FAIL | `2.5/6` | **FALSIFIED** |
| **4. Verbose / Naibbe-Style Syllable Cipher** | PASS | PASS | PASS | FAIL | FAIL | PASS | `4/6` | **PARTIALLY VIABLE (INCOMPLETE)** |
| **5. Natural Abjad / Orthographic Compression** | FAIL | FAIL | PASS | FAIL | FAIL | PASS | `2/6` | **FALSIFIED (BARE ABJAD)** |

### Bottom Line
Four of the five major theories are **quantitatively falsified** by the raw EVA statistics:
- **Monoalphabetic substitution** cannot alter `h2` (`3.30` vs `2.16` bits).
- **Polyalphabetic / Vigenère ciphers** drive `h2` in the *opposite* direction (`4.33` vs `2.16` bits) and flatten Zipf's law.
- **Bare consonantal abjads** (both real Hebrew `h2 = 3.52` and vowel-stripped Latin `h2 = 3.10`) *increase* or fail to lower `h2` to Voynich's outlier zone.
- **Uniform Rugg Cardan-grille hoaxes** match `h2` and binomial word lengths but are decisively killed by the **Section-Topic Coherence test** (`20.6%` chance vs `92.6%` overall and `100.0%` within Currier B).
- **Verbose / Naibbe-style syllable substitution** is the strongest surviving cipher-class mechanism (`4/6`: reproduces `h2 ≈ 2.03`, narrow word lengths, Zipf scaling, AND preserves section-topic coherence at `93.6%`), **yet remains incomplete** because it does not intrinsically explain Currier's massive line-boundary anomalies (`z = 87.3`) or `67×` paragraph-initial gallows enrichment without additional layout/scribal rules.

---

## 6. Reproducibility

```bash
cd voynich_manuscript
python -m src.run_audit      # Recomputes results.json (10,000 + 1,000 perms)
python -m src.plot_board     # Renders plots/voynich_forensics_board.png
pytest -v                    # Runs 7/7 verification tests
```
