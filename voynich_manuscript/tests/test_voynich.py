"""Reproducible pytest verification suite for the Voynich Manuscript forensic audit."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.corpora import (
    load_natural_corpora,
    make_monoalphabetic_cipher,
    make_rugg_cardan_grille_hoax,
    make_vigenere_cipher,
)
from src.eva_parser import clean_eva_text, parse_zl_ivtff, summarize_corpus
from src.metrics import (
    collapse_eva_digraphs,
    compute_char_entropies,
    compute_zipf_heaps_wordlen,
    evaluate_section_coherence,
    test_line_position_anomalies as run_line_position_anomalies,
)

BASE_DIR = Path(__file__).resolve().parent.parent
EVA_PATH = BASE_DIR / "data" / "ZL3b-n.txt"
CORPORA_DIR = BASE_DIR / "data" / "corpora"
RESULTS_PATH = BASE_DIR / "results.json"
PLOT_PATH = BASE_DIR / "plots" / "voynich_forensics_board.png"


def test_clean_eva_text_markup_stripping():
    raw = "<%>fachys.ykal.[cth:oto]res.sholdy<!@254;>.qok?dy.d*aiin"
    clean, all_raw = clean_eva_text(raw)
    assert clean == ["fachys", "ykal", "cthres", "sholdy"]
    assert len(all_raw) == 6


def test_zl_corpus_parsing_counts():
    folios = parse_zl_ivtff(EVA_PATH)
    summary = summarize_corpus(folios)
    assert summary["total_folios"] == 226
    assert summary["total_clean_tokens"] > 37000
    assert summary["by_currier_lang"]["A"]["folios"] == 114
    assert summary["by_currier_lang"]["B"]["folios"] == 82
    assert set(summary["by_section"].keys()) >= {"H", "B", "S", "P", "A", "Z", "C"}


def test_monoalphabetic_entropy_invariance_and_voynich_outlier():
    folios = parse_zl_ivtff(EVA_PATH)
    voy_words = [w for f in folios for w in f.words]
    nat = load_natural_corpora(CORPORA_DIR, max_words=len(voy_words))

    if len(nat) >= 12 and "latin" in nat:
        latin = nat["latin"]
        min_nat_h2 = min(compute_char_entropies(w, include_space=True)["h2"] for w in nat.values())
    else:
        # Fresh clone without downloaded Gutenberg texts: use public-domain Caesar excerpt
        # for exact algebraic invariance/Vigenere tests, and verify all 12 natural-language
        # h2 benchmarks recorded in results.json.
        caesar_excerpt = (
            "gallia est omnis divisa in partes tres quarum unam incolunt belgae aliam aquitani "
            "tertiam qui ipsorum lingua celtae nostra galli appellantur hi omnes lingua institutis "
            "legibus inter se differunt gallos ab aquitanis garumna flumen a belgis matrona et "
            "sequana dividit horum omnium fortissimi sunt belgae propterea quod a cultu atque "
            "humanitate provinciae longissime absunt minimeque ad eos mercatores saepe commeant "
            "atque ea quae ad effeminandos animos pertinent important proximique sunt germanis "
            "qui trans rhenum incolunt quibuscum continenter bellum gerunt qua de causa helvetii "
            "quoque reliquos gallos virtute praecedunt quod fere cotidianis proeliis cum germanis "
            "contendunt cum aut suis finibus eos prohibent aut ipsi in eorum finibus bellum gerunt"
        ).split()
        latin = caesar_excerpt * 50
        data = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
        assert len(data["natural_metrics"]) == 12
        min_nat_h2 = min(v["entropy"]["h2"] for v in data["natural_metrics"].values())

    mono = make_monoalphabetic_cipher(latin, seed=7)
    vig = make_vigenere_cipher(latin, key="voynichkey")

    e_lat = compute_char_entropies(latin, include_space=True)
    e_mono = compute_char_entropies(mono, include_space=True)
    e_vig = compute_char_entropies(vig, include_space=True)
    e_voy = compute_char_entropies(voy_words, include_space=True)
    e_voy_col = compute_char_entropies(collapse_eva_digraphs(voy_words), include_space=True)

    # Exact bijective invariance for monoalphabetic substitution
    assert e_lat["h1"] == pytest.approx(e_mono["h1"], abs=1e-4)
    assert e_lat["h2"] == pytest.approx(e_mono["h2"], abs=1e-4)
    # Vigenere strictly increases h2
    assert e_vig["h2"] > e_lat["h2"] + 0.8
    # Voynich (even digraph-collapsed) is strictly lower in h2 than every natural language
    assert e_voy["h2"] < 2.25
    assert e_voy_col["h2"] < min_nat_h2 - 0.5


def test_wordlen_and_zipf_anomalies():
    folios = parse_zl_ivtff(EVA_PATH)
    voy_words = [w for f in folios for w in f.words]
    lx = compute_zipf_heaps_wordlen(voy_words, matched_n=30000)
    assert 0.85 <= lx["zipf_alpha"] <= 1.15
    assert lx["zipf_r2"] > 0.95
    assert lx["wordlen_fano"] < 0.85  # Sub-Poisson / binomial concentration
    assert lx["binom_tvd"] < 0.08


def test_currier_line_position_and_gallows_fast():
    folios = parse_zl_ivtff(EVA_PATH)
    para_lines = [loc.words for f in folios for loc in f.paragraph_loci if len(loc.words) > 0]
    para_starts = [loc.is_paragraph_start for f in folios for loc in f.paragraph_loci if len(loc.words) > 0]

    res = run_line_position_anomalies(para_lines, is_para_start=para_starts, n_perm=200, seed=42)
    assert res["word_position_mi"]["z_score"] > 30.0
    assert res["word_position_mi"]["p_value"] < 0.01
    assert res["paragraph_initial_gallows"]["odds_ratio"] > 40.0
    assert res["paragraph_initial_gallows"]["para_initial_rate"] > 0.75


def test_hoax_killer_section_coherence():
    folios = parse_zl_ivtff(EVA_PATH)
    voy_docs = [(f.section_group, f.words) for f in folios]
    voy_res = evaluate_section_coherence(
        voy_docs,
        target_sections=["Herbal", "Balneological", "Astronomical", "Recipes"],
        n_perm=50,
        seed=42,
    )
    _, rugg_folios = make_rugg_cardan_grille_hoax(n_words=37000, n_folios=180, seed=42)
    rugg_res = evaluate_section_coherence(
        rugg_folios,
        target_sections=["Herbal", "Balneological", "Astronomical", "Recipes"],
        n_perm=50,
        seed=42,
    )
    assert voy_res["cv_accuracy"] > 0.85
    assert voy_res["cv_p_value"] < 0.05
    assert rugg_res["cv_accuracy"] < 0.35


def test_outputs_and_scorecard_present():
    assert RESULTS_PATH.exists(), "results.json missing"
    assert PLOT_PATH.exists(), "plots/voynich_forensics_board.png missing"
    assert PLOT_PATH.stat().st_size > 50_000
    data = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    assert len(data["theory_falsification_scorecard"]) == 5
    assert len(data["natural_metrics"]) == 12
    assert data["currier_anomalies"]["voynich"]["word_position_mi"]["n_perm"] == 10000
