"""Strict IVTFF 2.0 parser for the René Zandbergen (ZL3b-n.txt) Voynich EVA transcription."""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

FOLIO_RE = re.compile(r"^<(f\d+[rv]\d?)>\s*<!\s*(.*?)>")
LOCUS_RE = re.compile(r"^<(f\d+[rv]\d?)\.(\d+),([^>]+)>\s+(.*)$")
META_KV_RE = re.compile(r"\$([A-Z])=([A-Za-z0-9]+)")
INLINE_COMMENT_RE = re.compile(r"<!.*?>")
TAG_RE = re.compile(r"<[^>]*>")
ALT_BRACKET_RE = re.compile(r"\[([^\]:\]]+):[^\]]*\]")
NON_EVA_AT_RE = re.compile(r"@\d+;")
CLEAN_EVA_WORD_RE = re.compile(r"^[a-z]+$")

SECTION_NAMES = {
    "H": "Herbal",
    "B": "Balneological",
    "S": "Recipes",
    "P": "Pharmaceutical",
    "A": "Astronomical",
    "Z": "Zodiac",
    "C": "Cosmological",
    "T": "Text-only",
}

# Grouped 5-section thematic map used in standard Voynich scholarship
SECTION_GROUP = {
    "H": "Herbal",
    "B": "Balneological",
    "S": "Recipes",
    "P": "Pharmaceutical",
    "A": "Astronomical",
    "Z": "Astronomical",
    "C": "Astronomical",
    "T": "Text-only",
}

GALLOWS_CHARS = frozenset({"p", "t", "k", "f"})


@dataclass
class Locus:
    folio: str
    line_num: int
    locus_type: str
    is_paragraph_text: bool
    is_paragraph_start: bool
    raw_text: str
    words: List[str]
    all_raw_words: List[str]


@dataclass
class Folio:
    folio_id: str
    quire: str = "?"
    currier_lang: str = "?"
    hand: str = "?"
    section_code: str = "?"
    section_name: str = "Unknown"
    section_group: str = "Unknown"
    loci: List[Locus] = field(default_factory=list)

    @property
    def words(self) -> List[str]:
        out: List[str] = []
        for loc in self.loci:
            out.extend(loc.words)
        return out

    @property
    def paragraph_loci(self) -> List[Locus]:
        return [loc for loc in self.loci if loc.is_paragraph_text]


def clean_eva_text(raw: str) -> tuple[List[str], List[str]]:
    """Parse an IVTFF locus text into (clean_eva_words, all_raw_words).

    Follows standard EVA conventions:
    - Removes inline comments `<!...>` and tags `<%>`, `<$>`, `<->`, `<~>`.
    - Resolves uncertain bracket alternatives `[a:b]` to the primary reading `a`.
    - Strips alignment/null markers `!` and curly-brace ligature hints `{}`/`'`.
    - Splits on `.` (hard space) and `,` (uncertain space).
    - Keeps strictly alphabetic lowercase EVA tokens in `clean_eva_words`
      (excluding damaged/illegible tokens containing `?`, `*`, or `@NNN;`).
    """
    text = INLINE_COMMENT_RE.sub("", raw)
    text = TAG_RE.sub("", text)
    # Iteratively resolve nested or simple [a:b] alternatives to first reading
    prev = None
    while prev != text:
        prev = text
        text = ALT_BRACKET_RE.sub(r"\1", text)
    text = text.replace("!", "").replace("{", "").replace("}", "").replace("'", "")
    # Split on hard and uncertain spaces
    raw_tokens = [tok.strip() for tok in re.split(r"[.,\s]+", text) if tok.strip()]
    clean_tokens: List[str] = []
    for tok in raw_tokens:
        if "?" in tok or "*" in tok or "@" in tok:
            continue
        tok_low = tok.lower()
        if CLEAN_EVA_WORD_RE.match(tok_low):
            clean_tokens.append(tok_low)
    return clean_tokens, raw_tokens


def parse_zl_ivtff(path: str | Path) -> List[Folio]:
    """Parse a ZL IVTFF 2.0 file into structured Folio objects."""
    folios: List[Folio] = []
    folio_map: Dict[str, Folio] = {}
    current_folio: Optional[Folio] = None

    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\r\n")
            if not line or line.startswith("#"):
                continue
            m_folio = FOLIO_RE.match(line)
            if m_folio:
                fid, meta_str = m_folio.group(1), m_folio.group(2)
                kv = dict(META_KV_RE.findall(meta_str))
                sec = kv.get("I", "?")
                fobj = Folio(
                    folio_id=fid,
                    quire=kv.get("Q", "?"),
                    currier_lang=kv.get("L", "?"),
                    hand=kv.get("H", "?"),
                    section_code=sec,
                    section_name=SECTION_NAMES.get(sec, "Unknown"),
                    section_group=SECTION_GROUP.get(sec, "Unknown"),
                )
                folios.append(fobj)
                folio_map[fid] = fobj
                current_folio = fobj
                continue

            m_locus = LOCUS_RE.match(line)
            if m_locus:
                fid, line_num_str, locus_type, raw_text = m_locus.groups()
                fobj = folio_map.get(fid, current_folio)
                if fobj is None:
                    continue
                is_para = "P" in locus_type
                is_para_start = ("<%>" in raw_text) or (is_para and locus_type.startswith("@"))
                clean_words, raw_words = clean_eva_text(raw_text)
                fobj.loci.append(
                    Locus(
                        folio=fid,
                        line_num=int(line_num_str),
                        locus_type=locus_type,
                        is_paragraph_text=is_para,
                        is_paragraph_start=is_para_start,
                        raw_text=raw_text,
                        words=clean_words,
                        all_raw_words=raw_words,
                    )
                )
    return folios


def summarize_corpus(folios: List[Folio]) -> dict:
    """Return exact folio, locus, line, and token counts by Currier language, hand, and section."""
    total_loci = sum(len(f.loci) for f in folios)
    para_loci = sum(len(f.paragraph_loci) for f in folios)
    all_words = [w for f in folios for w in f.words]
    all_raw_words = [w for f in folios for loc in f.loci for w in loc.all_raw_words]
    para_words = [w for f in folios for loc in f.paragraph_loci for w in loc.words]

    by_lang: Dict[str, dict] = {}
    for lang in ("A", "B", "?"):
        sub = [f for f in folios if f.currier_lang == lang]
        w = [tok for f in sub for tok in f.words]
        by_lang[lang] = {
            "folios": len(sub),
            "loci": sum(len(f.loci) for f in sub),
            "paragraph_lines": sum(len(f.paragraph_loci) for f in sub),
            "clean_tokens": len(w),
            "unique_types": len(set(w)),
        }

    by_hand: Dict[str, dict] = {}
    for hand in sorted({f.hand for f in folios}):
        sub = [f for f in folios if f.hand == hand]
        w = [tok for f in sub for tok in f.words]
        by_hand[hand] = {
            "folios": len(sub),
            "clean_tokens": len(w),
            "unique_types": len(set(w)),
        }

    by_section: Dict[str, dict] = {}
    for sec in sorted({f.section_code for f in folios}):
        sub = [f for f in folios if f.section_code == sec]
        w = [tok for f in sub for tok in f.words]
        by_section[sec] = {
            "name": SECTION_NAMES.get(sec, "Unknown"),
            "group": SECTION_GROUP.get(sec, "Unknown"),
            "folios": len(sub),
            "loci": sum(len(f.loci) for f in sub),
            "clean_tokens": len(w),
            "unique_types": len(set(w)),
        }

    return {
        "total_folios": len(folios),
        "total_loci": total_loci,
        "paragraph_lines": para_loci,
        "total_raw_tokens": len(all_raw_words),
        "total_clean_tokens": len(all_words),
        "paragraph_clean_tokens": len(para_words),
        "unique_clean_types": len(set(all_words)),
        "alphabet_size": len(set("".join(all_words))),
        "alphabet": "".join(sorted(set("".join(all_words)))),
        "by_currier_lang": by_lang,
        "by_hand": by_hand,
        "by_section": by_section,
    }
