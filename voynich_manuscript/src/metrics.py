"""Core quantitative statistical & cipher-falsification metrics for the Voynich Manuscript."""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Dict, List, Sequence, Tuple

import numpy as np
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, f1_score, normalized_mutual_info_score
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.model_selection import StratifiedKFold
from sklearn.svm import LinearSVC

from .eva_parser import GALLOWS_CHARS, Folio, Locus

# Standard EVA multi-character glyphs (digraphs/trigraphs/ligatures) for the EVA-artifact check
EVA_LIGATURE_MAP = [
    ("cth", "A"),
    ("ckh", "B"),
    ("cph", "C"),
    ("cfh", "D"),
    ("iiin", "E"),
    ("iin", "F"),
    ("ch", "G"),
    ("sh", "H"),
]


def collapse_eva_digraphs(words: Sequence[str]) -> List[str]:
    """Collapse standard EVA multi-character glyphs into single symbols to test EVA-encoding bias."""
    out: List[str] = []
    for w in words:
        s = w
        for seq, sym in EVA_LIGATURE_MAP:
            s = s.replace(seq, sym)
        out.append(s)
    return out


# ---------------------------------------------------------------------------
# 1. Conditional Character Entropies (h0, h1, h2)
# ---------------------------------------------------------------------------


def compute_char_entropies(words: Sequence[str], include_space: bool = True) -> Dict[str, float]:
    """Compute h0, h1, h2 (in bits/char) over a word sequence.

    With include_space=True (Bennett 1976 / Stolfi / Zandbergen standard),
    tokens are joined by a single space character.
    """
    stream = " ".join(words) if include_space else "".join(words)
    n = len(stream)
    if n < 2:
        return {"n_chars": n, "alphabet_size": 0, "h0": 0.0, "h1": 0.0, "h2": 0.0}

    uni = Counter(stream)
    v = len(uni)
    h0 = math.log2(v) if v > 0 else 0.0
    h1 = -sum((c / n) * math.log2(c / n) for c in uni.values())

    bi = Counter(zip(stream[:-1], stream[1:]))
    n_bi = n - 1
    h_joint = -sum((c / n_bi) * math.log2(c / n_bi) for c in bi.values())
    # Exact conditional entropy H(X_t | X_{t-1}) = H(X_{t-1}, X_t) - H(X_{t-1})
    prev_counts = Counter(stream[:-1])
    h_prev = -sum((c / n_bi) * math.log2(c / n_bi) for c in prev_counts.values())
    h2 = h_joint - h_prev

    return {
        "n_chars": n,
        "alphabet_size": v,
        "h0": round(h0, 4),
        "h1": round(h1, 4),
        "h2": round(h2, 4),
    }


# ---------------------------------------------------------------------------
# 2. Zipf's Law, Heaps' Law, and Word-Length Binomial Anomaly
# ---------------------------------------------------------------------------


def compute_zipf_heaps_wordlen(words: Sequence[str], matched_n: int = 30000) -> Dict[str, float]:
    """Compute Zipf exponent, Heaps exponent, and word-length binomiality metrics."""
    w_list = list(words)
    n_tok = len(w_list)
    counts = Counter(w_list)
    n_types = len(counts)

    # Zipf's law on top min(1000, n_types) ranks
    freqs = np.array([c for _, c in counts.most_common(1000)], dtype=float)
    ranks = np.arange(1, len(freqs) + 1, dtype=float)
    log_r = np.log10(ranks)
    log_f = np.log10(freqs)
    slope, intercept, r_val, _, _ = stats.linregress(log_r, log_f)
    zipf_alpha = -slope
    zipf_r2 = r_val**2

    # Heaps' law V(N) = K * N^beta across 40 log-spaced prefix lengths
    sub = w_list[: min(n_tok, matched_n)]
    n_sub = len(sub)
    sample_pts = sorted(set(np.unique(np.geomspace(50, max(51, n_sub), num=40).astype(int))))
    seen = set()
    xs, ys = [], []
    pt_idx = 0
    for i, w in enumerate(sub, 1):
        seen.add(w)
        if pt_idx < len(sample_pts) and i == sample_pts[pt_idx]:
            xs.append(i)
            ys.append(len(seen))
            pt_idx += 1
    if len(xs) >= 3:
        h_slope, h_int, h_r, _, _ = stats.linregress(np.log10(xs), np.log10(ys))
        heaps_beta = h_slope
        heaps_k = 10**h_int
        heaps_r2 = h_r**2
    else:
        heaps_beta, heaps_k, heaps_r2 = 0.0, 0.0, 0.0

    # Word-length distribution & Binomial(n, p) fit
    lengths = np.array([len(w) for w in w_list], dtype=float)
    mean_l = float(np.mean(lengths))
    var_l = float(np.var(lengths, ddof=1))
    std_l = float(np.std(lengths, ddof=1))
    fano = var_l / mean_l if mean_l > 0 else 0.0
    skew_l = float(stats.skew(lengths))

    # Best-fit Binomial(n_bin, p_bin) to empirical length PMF via Total Variation Distance (TVD)
    max_len = int(np.max(lengths))
    emp_counts = np.bincount(lengths.astype(int), minlength=max_len + 1)
    emp_pmf = emp_counts / emp_counts.sum()
    ks = np.arange(max_len + 1)

    best_tvd = 1.0
    best_n = max(1, int(round(mean_l * 2)))
    best_p = 0.5
    # Search candidate n around mean..max(20, max_len+4)
    n_lo = max(1, int(math.ceil(mean_l)))
    n_hi = max(n_lo + 1, min(40, max_len + 8))
    for n_cand in range(n_lo, n_hi + 1):
        p_cand = min(0.999, max(0.001, mean_l / n_cand))
        binom_pmf = stats.binom.pmf(ks, n_cand, p_cand)
        tvd = 0.5 * float(np.sum(np.abs(emp_pmf - binom_pmf)))
        if tvd < best_tvd:
            best_tvd = tvd
            best_n = n_cand
            best_p = p_cand

    return {
        "n_tokens": n_tok,
        "n_types": n_types,
        "ttr_matched": round(len(set(sub)) / max(1, n_sub), 4),
        "hapax_ratio": round(sum(1 for c in counts.values() if c == 1) / max(1, n_types), 4),
        "zipf_alpha": round(float(zipf_alpha), 4),
        "zipf_r2": round(float(zipf_r2), 4),
        "heaps_beta": round(float(heaps_beta), 4),
        "heaps_k": round(float(heaps_k), 2),
        "heaps_r2": round(float(heaps_r2), 4),
        "wordlen_mean": round(mean_l, 4),
        "wordlen_std": round(std_l, 4),
        "wordlen_var": round(var_l, 4),
        "wordlen_fano": round(fano, 4),
        "wordlen_skew": round(skew_l, 4),
        "binom_best_n": int(best_n),
        "binom_best_p": round(float(best_p), 4),
        "binom_tvd": round(float(best_tvd), 4),
        "length_pmf": {int(k): round(float(emp_pmf[k]), 5) for k in range(1, min(16, len(emp_pmf)))},
    }


# ---------------------------------------------------------------------------
# 3. Currier's Positional & Line-Boundary Anomalies (10,000 Permutation Nulls)
# ---------------------------------------------------------------------------


def _fast_mi_bits(x_ids: np.ndarray, y_ids: np.ndarray, n_x: int, n_y: int) -> float:
    """Exact discrete mutual information I(X; Y) in bits."""
    n = len(x_ids)
    if n == 0:
        return 0.0
    joint_idx = x_ids * n_y + y_ids
    joint = np.bincount(joint_idx, minlength=n_x * n_y).reshape(n_x, n_y).astype(float)
    px = joint.sum(axis=1, keepdims=True)
    py = joint.sum(axis=0, keepdims=True)
    mask = joint > 0
    p_xy = joint[mask] / n
    denom = (px @ py)[mask] / (n * n)
    return float(np.sum(p_xy * np.log2(p_xy / denom)))


def test_line_position_anomalies(
    lines: Sequence[Sequence[str]],
    is_para_start: Sequence[bool] | None = None,
    n_perm: int = 10000,
    seed: int = 42,
) -> Dict[str, object]:
    """Quantify Currier's line-boundary anomalies with exact within-line permutation nulls.

    Tests:
      1. Word identity vs. line position {initial, medial, final} -> MI (bits) + 10,000 perms.
      2. First character vs. line-initial -> MI (bits) + 10,000 perms.
      3. Last character vs. line-final -> MI (bits) + 10,000 perms.
      4. Paragraph-initial gallows (p/t/k/f) enrichment -> Odds Ratio, Fisher p, 10,000 perms.
    """
    rng = np.random.default_rng(seed)
    valid_lines = [list(ln) for ln in lines if len(ln) >= 4]
    n_lines = len(valid_lines)

    # Encode words, first chars, last chars as compact integer IDs
    vocab_w: Dict[str, int] = {}
    vocab_fc: Dict[str, int] = {}
    vocab_lc: Dict[str, int] = {}

    line_lens = np.array([len(ln) for ln in valid_lines], dtype=np.int32)
    offsets = np.zeros(n_lines + 1, dtype=np.int32)
    offsets[1:] = np.cumsum(line_lens)
    total_w = int(offsets[-1])

    w_ids = np.empty(total_w, dtype=np.int32)
    fc_ids = np.empty(total_w, dtype=np.int32)
    lc_ids = np.empty(total_w, dtype=np.int32)
    pos_ids = np.ones(total_w, dtype=np.int32)  # 0=initial, 1=medial, 2=final

    idx = 0
    for ln in valid_lines:
        L = len(ln)
        for j, w in enumerate(ln):
            if w not in vocab_w:
                vocab_w[w] = len(vocab_w)
            fc, lc = w[0], w[-1]
            if fc not in vocab_fc:
                vocab_fc[fc] = len(vocab_fc)
            if lc not in vocab_lc:
                vocab_lc[lc] = len(vocab_lc)
            w_ids[idx] = vocab_w[w]
            fc_ids[idx] = vocab_fc[fc]
            lc_ids[idx] = vocab_lc[lc]
            if j == 0:
                pos_ids[idx] = 0
            elif j == L - 1:
                pos_ids[idx] = 2
            else:
                pos_ids[idx] = 1
            idx += 1

    n_w = len(vocab_w)
    n_fc = len(vocab_fc)
    n_lc = len(vocab_lc)

    # Observed MIs
    obs_mi_word = _fast_mi_bits(w_ids, pos_ids, n_w, 3)
    obs_mi_fc = _fast_mi_bits(fc_ids, (pos_ids == 0).astype(np.int32), n_fc, 2)
    obs_mi_lc = _fast_mi_bits(lc_ids, (pos_ids == 2).astype(np.int32), n_lc, 2)

    # Vectorized within-line permutation nulls:
    # Under uniform within-line permutation of each line of length L,
    # line-initial is a uniformly random index i0 in [0..L-1] and line-final is a distinct i1 != i0!
    # This exact mathematical equivalence makes 10,000 permutations blazingly fast and 100% exact!
    starts = offsets[:-1]
    null_mi_word = np.empty(n_perm, dtype=np.float64)
    null_mi_fc = np.empty(n_perm, dtype=np.float64)
    null_mi_lc = np.empty(n_perm, dtype=np.float64)

    # Precompute word/char totals for fast MI computation
    w_tot = np.bincount(w_ids, minlength=n_w).astype(np.float64)
    fc_tot = np.bincount(fc_ids, minlength=n_fc).astype(np.float64)
    lc_tot = np.bincount(lc_ids, minlength=n_lc).astype(np.float64)

    p_init = n_lines / total_w
    p_fin = n_lines / total_w
    p_med = (total_w - 2 * n_lines) / total_w
    p_non_init = 1.0 - p_init
    p_non_fin = 1.0 - p_fin

    def _mi_from_init_fin(init_ids: np.ndarray, fin_ids: np.ndarray, tot: np.ndarray, n_vocab: int) -> float:
        c0 = np.bincount(init_ids, minlength=n_vocab).astype(np.float64)
        c2 = np.bincount(fin_ids, minlength=n_vocab).astype(np.float64)
        c1 = tot - c0 - c2
        mi = 0.0
        for c, py in ((c0, p_init), (c1, p_med), (c2, p_fin)):
            m = c > 0
            pxy = c[m] / total_w
            px = tot[m] / total_w
            mi += float(np.sum(pxy * np.log2(pxy / (px * py))))
        return mi

    def _mi_binary(pos_slice: np.ndarray, tot: np.ndarray, n_vocab: int, p1: float, p0: float) -> float:
        c1 = np.bincount(pos_slice, minlength=n_vocab).astype(np.float64)
        c0 = tot - c1
        mi = 0.0
        for c, py in ((c1, p1), (c0, p0)):
            m = c > 0
            pxy = c[m] / total_w
            px = tot[m] / total_w
            mi += float(np.sum(pxy * np.log2(pxy / (px * py))))
        return mi

    for b in range(n_perm):
        # Sample distinct (r0, r1) within each line [0, L-1]
        r0 = (rng.random(n_lines) * line_lens).astype(np.int32)
        r1 = (rng.random(n_lines) * (line_lens - 1)).astype(np.int32)
        r1 = np.where(r1 >= r0, r1 + 1, r1)
        idx0 = starts + r0
        idx1 = starts + r1

        null_mi_word[b] = _mi_from_init_fin(w_ids[idx0], w_ids[idx1], w_tot, n_w)
        null_mi_fc[b] = _mi_binary(fc_ids[idx0], fc_tot, n_fc, p_init, p_non_init)
        null_mi_lc[b] = _mi_binary(lc_ids[idx1], lc_tot, n_lc, p_fin, p_non_fin)

    def _stats(obs: float, null: np.ndarray) -> dict:
        mu = float(np.mean(null))
        sd = float(np.std(null, ddof=1))
        z = (obs - mu) / sd if sd > 0 else 0.0
        p = float((np.sum(null >= obs) + 1) / (len(null) + 1))
        return {
            "observed_bits": round(obs, 6),
            "null_mean_bits": round(mu, 6),
            "null_std_bits": round(sd, 6),
            "excess_bits": round(obs - mu, 6),
            "z_score": round(z, 2),
            "p_value": p,
            "n_perm": n_perm,
        }

    # Detailed char enrichment profiles (line-initial first char & line-final last char)
    init_fc = Counter(ln[0][0] for ln in valid_lines)
    all_fc = Counter(w[0] for ln in valid_lines for w in ln)
    fin_lc = Counter(ln[-1][-1] for ln in valid_lines)
    all_lc = Counter(w[-1] for ln in valid_lines for w in ln)

    fc_profile = {}
    for ch, cnt in all_fc.most_common(12):
        p_all = cnt / total_w
        p_in = init_fc[ch] / n_lines
        fc_profile[ch] = {
            "line_initial_rate": round(p_in, 4),
            "overall_rate": round(p_all, 4),
            "enrichment": round(p_in / p_all, 3) if p_all > 0 else 0.0,
        }

    lc_profile = {}
    for ch, cnt in all_lc.most_common(12):
        p_all = cnt / total_w
        p_fi = fin_lc[ch] / n_lines
        lc_profile[ch] = {
            "line_final_rate": round(p_fi, 4),
            "overall_rate": round(p_all, 4),
            "enrichment": round(p_fi / p_all, 3) if p_all > 0 else 0.0,
        }

    # Paragraph-initial gallows enrichment (if is_para_start provided)
    gallows_res = None
    if is_para_start is not None:
        p_init_words = []
        non_p_init_words = []
        for ln, is_ps in zip(lines, is_para_start):
            if not ln:
                continue
            if is_ps:
                p_init_words.append(ln[0])
                non_p_init_words.extend(ln[1:])
            else:
                non_p_init_words.extend(ln)
        a = sum(1 for w in p_init_words if w[0] in GALLOWS_CHARS)
        b_cnt = len(p_init_words) - a
        c = sum(1 for w in non_p_init_words if w[0] in GALLOWS_CHARS)
        d = len(non_p_init_words) - c
        odds, fisher_p = stats.fisher_exact([[a, b_cnt], [c, d]], alternative="greater")

        # 10,000-permutation null for paragraph-initial gallows rate
        all_g = np.array([1 if w[0] in GALLOWS_CHARS else 0 for w in (p_init_words + non_p_init_words)], dtype=np.int8)
        n_pi = len(p_init_words)
        obs_g_rate = a / max(1, n_pi)
        # Hypergeometric exact sampling via rng.hypergeometric is equivalent to permutation!
        n_good = int(all_g.sum())
        n_bad = len(all_g) - n_good
        perm_hits = rng.hypergeometric(n_good, n_bad, n_pi, size=n_perm)
        perm_p = float((np.sum(perm_hits >= a) + 1) / (n_perm + 1))

        gallows_res = {
            "para_initial_total": n_pi,
            "para_initial_gallows": a,
            "para_initial_rate": round(obs_g_rate, 4),
            "non_para_initial_rate": round(c / max(1, len(non_p_init_words)), 4),
            "odds_ratio": round(float(odds), 2),
            "fisher_p": float(fisher_p),
            "perm_p": perm_p,
            "n_perm": n_perm,
        }

    # Cross-line vs within-line adjacent word repetition
    within_adj = 0
    within_tot = 0
    cross_adj = 0
    cross_tot = 0
    for i, ln in enumerate(valid_lines):
        for j in range(len(ln) - 1):
            within_tot += 1
            if ln[j] == ln[j + 1]:
                within_adj += 1
        if i + 1 < len(valid_lines):
            cross_tot += 1
            if ln[-1] == valid_lines[i + 1][0]:
                cross_adj += 1

    return {
        "n_lines_ge4": n_lines,
        "n_words_in_lines": total_w,
        "word_position_mi": _stats(obs_mi_word, null_mi_word),
        "first_char_initial_mi": _stats(obs_mi_fc, null_mi_fc),
        "last_char_final_mi": _stats(obs_mi_lc, null_mi_lc),
        "line_initial_char_profile": fc_profile,
        "line_final_char_profile": lc_profile,
        "paragraph_initial_gallows": gallows_res,
        "adjacent_repeat_within_line": round(within_adj / max(1, within_tot), 5),
        "adjacent_repeat_cross_line": round(cross_adj / max(1, cross_tot), 5),
    }


# ---------------------------------------------------------------------------
# 4. Section-Topic Coherence (Hoax Killer Test)
# ---------------------------------------------------------------------------


def evaluate_section_coherence(
    docs: Sequence[Tuple[str, Sequence[str]]],
    target_sections: Sequence[str],
    n_perm: int = 1000,
    seed: int = 42,
) -> Dict[str, object]:
    """Evaluate section-topic vocabulary coherence via TF-IDF + 5-fold CV + NMI + permutation null."""
    filtered = [(sec, " ".join(words)) for sec, words in docs if sec in target_sections and len(words) >= 15]
    labels = np.array([sec for sec, _ in filtered])
    texts = [txt for _, txt in filtered]

    sec_counts = Counter(labels)
    present_secs = [s for s in target_sections if sec_counts[s] >= 5]
    if len(present_secs) < 2:
        return {"error": "Too few sections with >=5 folios"}

    mask = np.isin(labels, present_secs)
    labels = labels[mask]
    texts = [t for t, m in zip(texts, mask) if m]

    vec = TfidfVectorizer(min_df=2, token_pattern=r"[a-zA-Z]+", sublinear_tf=True)
    X = vec.fit_transform(texts)

    n_splits = min(5, min(Counter(labels).values()))
    skf = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=seed)
    preds = np.empty_like(labels)
    for tr, te in skf.split(X, labels):
        clf = LinearSVC(C=1.0, random_state=seed)
        clf.fit(X[tr], labels[tr])
        preds[te] = clf.predict(X[te])

    obs_acc = float(accuracy_score(labels, preds))
    obs_f1 = float(f1_score(labels, preds, average="macro"))

    # Unsupervised K-Means NMI
    km = KMeans(n_clusters=len(present_secs), n_init=20, random_state=seed)
    clusters = km.fit_predict(X)
    obs_nmi = float(normalized_mutual_info_score(labels, clusters))

    # Label-permutation null for CV accuracy
    rng = np.random.default_rng(seed)
    null_accs = np.empty(n_perm, dtype=np.float64)
    # Use fast stratified split reuse for 1,000 permutations
    splits = list(skf.split(X, labels))
    for b in range(n_perm):
        perm_y = rng.permutation(labels)
        p_preds = np.empty_like(perm_y)
        for tr, te in splits:
            clf = LinearSVC(C=1.0, random_state=seed)
            clf.fit(X[tr], perm_y[tr])
            p_preds[te] = clf.predict(X[te])
        null_accs[b] = accuracy_score(perm_y, p_preds)

    p_val = float((np.sum(null_accs >= obs_acc) + 1) / (n_perm + 1))
    z_score = float((obs_acc - np.mean(null_accs)) / max(1e-9, np.std(null_accs, ddof=1)))

    # Pairwise section centroid cosine similarity matrix (mean TF-IDF per section)
    sec_centroids = []
    for s in present_secs:
        s_idx = np.where(labels == s)[0]
        sec_centroids.append(np.asarray(X[s_idx].mean(axis=0)).ravel())
    sec_centroids = np.vstack(sec_centroids)
    sim_mat = cosine_similarity(sec_centroids)

    # Top distinctive words per section (highest mean TF-IDF difference vs rest)
    feat_names = np.array(vec.get_feature_names_out())
    top_words: Dict[str, List[str]] = {}
    for s in present_secs:
        in_idx = np.where(labels == s)[0]
        out_idx = np.where(labels != s)[0]
        diff = np.asarray(X[in_idx].mean(axis=0) - X[out_idx].mean(axis=0)).ravel()
        top_idx = np.argsort(-diff)[:8]
        top_words[s] = [str(feat_names[i]) for i in top_idx if diff[i] > 0]

    return {
        "sections": present_secs,
        "section_folio_counts": {s: int(sec_counts[s]) for s in present_secs},
        "n_folios": int(len(labels)),
        "cv_folds": int(n_splits),
        "cv_accuracy": round(obs_acc, 4),
        "cv_macro_f1": round(obs_f1, 4),
        "null_acc_mean": round(float(np.mean(null_accs)), 4),
        "null_acc_std": round(float(np.std(null_accs, ddof=1)), 4),
        "cv_z_score": round(z_score, 2),
        "cv_p_value": p_val,
        "n_perm": n_perm,
        "kmeans_nmi": round(obs_nmi, 4),
        "section_similarity_matrix": [[round(float(v), 4) for v in row] for row in sim_mat],
        "top_distinctive_words": top_words,
    }
