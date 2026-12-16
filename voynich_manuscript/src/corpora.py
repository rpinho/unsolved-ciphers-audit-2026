"""Natural-language corpus loader and synthetic cipher/hoax generators."""

from __future__ import annotations

import re
import unicodedata
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np

START_RE = re.compile(r"\*\*\*\s*START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*", re.I)
END_RE = re.compile(r"\*\*\*\s*END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*", re.I)
WORD_RE = re.compile(r"[a-z]+")


def strip_gutenberg(text: str) -> str:
    """Remove Project Gutenberg header and footer if present."""
    m_start = START_RE.search(text)
    if m_start:
        text = text[m_start.end() :]
    m_end = END_RE.search(text)
    if m_end:
        text = text[: m_end.start()]
    return text


def normalize_to_ascii_words(text: str) -> List[str]:
    """Fold Unicode diacritics to ASCII a-z and tokenize into alphabetic words."""
    # Decompose accented characters (é -> e, ä -> a, ł -> l handled below)
    text = text.replace("ł", "l").replace("Ł", "L").replace("ß", "ss")
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("ascii").lower()
    return WORD_RE.findall(text)


def load_natural_corpora(corpora_dir: str | Path, max_words: int | None = None) -> Dict[str, List[str]]:
    """Load all natural language corpora from data/corpora/*.txt."""
    cdir = Path(corpora_dir)
    out: Dict[str, List[str]] = {}
    for p in sorted(cdir.glob("*.txt")):
        raw = p.read_text(encoding="utf-8", errors="replace")
        body = strip_gutenberg(raw)
        words = normalize_to_ascii_words(body)
        if max_words is not None and len(words) > max_words:
            words = words[:max_words]
        out[p.stem] = words
    return out


# ---------------------------------------------------------------------------
# Synthetic Cipher & Hoax Controls (generated from real Latin plaintext)
# ---------------------------------------------------------------------------


def make_monoalphabetic_cipher(words: List[str], seed: int = 42) -> List[str]:
    """Apply a random bijective monoalphabetic substitution over a-z."""
    rng = np.random.default_rng(seed)
    alpha = list("abcdefghijklmnopqrstuvwxyz")
    perm = list(alpha)
    rng.shuffle(perm)
    table = str.maketrans("".join(alpha), "".join(perm))
    return [w.translate(table) for w in words]


def make_vigenere_cipher(words: List[str], key: str = "voynichkey") -> List[str]:
    """Apply a polyalphabetic Vigenere cipher preserving word boundaries."""
    shifts = [ord(c) - ord("a") for c in key.lower()]
    klen = len(shifts)
    out: List[str] = []
    pos = 0
    for w in words:
        chars = []
        for ch in w:
            if "a" <= ch <= "z":
                c = chr(((ord(ch) - ord("a") + shifts[pos % klen]) % 26) + ord("a"))
                chars.append(c)
                pos += 1
        if chars:
            out.append("".join(chars))
    return out


def make_homophonic_cipher(words: List[str], seed: int = 42) -> List[str]:
    """Apply a homophonic substitution cipher (common letters get 2-4 homophones).

    Uses a 26-symbol output alphabet + digit/extended codes mapped onto 36 symbols
    or 26-letter bigram-free single symbols to flatten unigram entropy h1.
    """
    rng = np.random.default_rng(seed)
    # Allocate 52 distinct single-character symbols (a-z, A-Z) proportional to Latin frequency
    from collections import Counter

    counts = Counter("".join(words))
    total = sum(counts.values())
    symbols = list("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")
    letters = sorted(counts.keys(), key=lambda c: -counts[c])
    # Every letter gets at least 1 symbol; remaining 26 symbols distributed by frequency
    alloc = {c: 1 for c in letters}
    rem = len(symbols) - len(letters)
    for c in letters:
        if rem <= 0:
            break
        extra = min(rem, max(0, int(round((counts[c] / total) * len(symbols))) - 1))
        alloc[c] += extra
        rem -= extra
    idx = 0
    while rem > 0:
        alloc[letters[idx % len(letters)]] += 1
        rem -= 1
        idx += 1

    mapping: Dict[str, List[str]] = {}
    pos = 0
    for c in letters:
        mapping[c] = symbols[pos : pos + alloc[c]]
        pos += alloc[c]

    out: List[str] = []
    for w in words:
        cw = []
        for ch in w:
            opts = mapping.get(ch)
            if opts:
                cw.append(opts[int(rng.integers(0, len(opts)))])
        if cw:
            out.append("".join(cw))
    return out


def make_abjad_latin(words: List[str]) -> List[str]:
    """Strip vowels (a, e, i, o, u) from Latin words to simulate consonantal abjad compression."""
    vowels = frozenset("aeiou")
    out: List[str] = []
    for w in words:
        cons = "".join(ch for ch in w if ch not in vowels)
        if cons:
            out.append(cons)
    return out


def make_verbose_naibbe_cipher(words: List[str], seed: int = 42) -> List[str]:
    """Verbose / Naibbe-style syllable substitution cipher on Latin plaintext.

    Inspired by Greshko (2025, Cryptologia): encodes plaintext words/letters into
    rigid Voynich-like [prefix][core][suffix] morphological templates using a
    deterministic/table-driven syllable codebook. This reproduces ultra-low h2
    and narrow word-length variance while preserving underlying topic structure!
    """
    rng = np.random.default_rng(seed)
    # Voynich-like prefix/core/suffix syllable pools with strict slot grammar
    prefixes = ["qok", "qo", "ch", "sh", "ok", "ot", "ol", "da", "s", "o", "d", "y"]
    cores = ["e", "ee", "ed", "ek", "et", "eo", "a", "ai", "o", "ol", "or", "al", "ar", "k", "t", "ch", "sh"]
    suffixes = ["y", "dy", "ey", "in", "iin", "aiin", "ol", "or", "al", "ar", "am", "an", "s", ""]

    # Map each plaintext letter (a-z) to a small set of Voynich-like syllables (slot-dependent)
    alpha = list("abcdefghijklmnopqrstuvwxyz")
    pref_map = {c: prefixes[i % len(prefixes)] for i, c in enumerate(alpha)}
    core_map = {c: cores[i % len(cores)] for i, c in enumerate(alpha)}
    suff_map = {c: suffixes[i % len(suffixes)] for i, c in enumerate(alpha)}

    # Break each plaintext word into 1-2 short Voynich-like verbose tokens
    out: List[str] = []
    for w in words:
        if len(w) == 1:
            out.append(pref_map[w[0]] + suffixes[int(rng.integers(0, len(suffixes)))])
        elif len(w) == 2:
            out.append(pref_map[w[0]] + suff_map[w[1]])
        else:
            # Split longer words into 2-3 character chunks -> [prefix][core][suffix]
            i = 0
            while i < len(w):
                chunk = w[i : i + 3]
                if len(chunk) == 3:
                    tok = pref_map[chunk[0]] + core_map[chunk[1]] + suff_map[chunk[2]]
                elif len(chunk) == 2:
                    tok = pref_map[chunk[0]] + suff_map[chunk[1]]
                else:
                    tok = core_map[chunk[0]] + "y"
                out.append(tok)
                i += 3
    return out


def make_rugg_cardan_grille_hoax(
    n_words: int = 37000,
    n_folios: int = 180,
    seed: int = 42,
) -> Tuple[List[str], List[Tuple[str, List[str]]]]:
    """Gordon Rugg (2004, Cryptologia) Cardan-grille hoax generator.

    Constructs a 2D syllable table with Voynich-like prefix, midfix, and suffix
    columns and moves a 3-hole Cardan grille across the table to produce
    meaningless pseudo-Voynich words, partitioned into synthetic folios across
    4 uniform 'sections' (to test the Hoax Killer section-topic coherence test).
    """
    rng = np.random.default_rng(seed)
    # 12 x 12 table of (prefix, core, suffix) cells modeled on Rugg (2004)
    pref_pool = ["qok", "qo", "ch", "sh", "ok", "ot", "ol", "da", "d", "o", "s", "y", "cth", "ckh", ""]
    core_pool = ["e", "ee", "ed", "o", "a", "ai", "ol", "or", "al", "ar", "k", "t", "ch", "sh", ""]
    suff_pool = ["y", "dy", "ey", "in", "iin", "aiin", "ol", "or", "al", "ar", "am", "s", ""]

    rows, cols = 12, 12
    p_grid = rng.choice(pref_pool, size=(rows, cols))
    c_grid = rng.choice(core_pool, size=(rows, cols))
    s_grid = rng.choice(suff_pool, size=(rows, cols))

    # 3-hole Cardan grille offsets (dr, dc) relative to anchor
    grilles = [
        [(0, 0), (0, 1), (0, 2)],
        [(0, 0), (1, 1), (0, 2)],
        [(0, 0), (0, 1), (1, 2)],
        [(0, 0), (1, 0), (1, 2)],
    ]

    words: List[str] = []
    # Walk across grid positions with occasional grille switches (per Rugg 2004)
    g_idx = 0
    r, c = 0, 0
    while len(words) < n_words:
        if rng.random() < 0.05:
            g_idx = int(rng.integers(0, len(grilles)))
        g = grilles[g_idx]
        p = p_grid[(r + g[0][0]) % rows, (c + g[0][1]) % cols]
        m = c_grid[(r + g[1][0]) % rows, (c + g[1][1]) % cols]
        s = s_grid[(r + g[2][0]) % rows, (c + g[2][1]) % cols]
        w = f"{p}{m}{s}"
        if w:
            words.append(w)
        c = (c + 1) % cols
        if c == 0:
            r = (r + 1) % rows
        # Random jumps simulate moving the grille across the table
        if rng.random() < 0.15:
            r = int(rng.integers(0, rows))
            c = int(rng.integers(0, cols))

    # Partition into synthetic folios labeled by 4 uniform sections
    sec_labels = ["Herbal", "Balneological", "Astronomical", "Recipes"]
    folio_size = max(1, n_words // n_folios)
    synthetic_folios: List[Tuple[str, List[str]]] = []
    for i in range(n_folios):
        sec = sec_labels[i % len(sec_labels)]
        chunk = words[i * folio_size : (i + 1) * folio_size]
        if chunk:
            synthetic_folios.append((sec, chunk))
    return words, synthetic_folios
