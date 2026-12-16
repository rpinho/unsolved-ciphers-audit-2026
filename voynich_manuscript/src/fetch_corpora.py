"""Fetch the 11 Project Gutenberg natural-language control corpora for the Voynich audit.

Note: data/corpora/hebrew_abjad.txt (Westminster Leningrad Codex Genesis+Exodus consonantal
Hebrew abjad) is bundled directly in the repository.
"""

from __future__ import annotations

import hashlib
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORPORA_DIR = ROOT / "data" / "corpora"

# (filename, gutenberg_id, expected_sha256_prefix)
GUTENBERG_CORPORA = [
    ("dutch.txt", 11024, "9cf9f2efa2481468"),
    ("english.txt", 1342, "3f6bb9d6f78e0293"),
    ("finnish.txt", 7000, "23e57fdc123b738f"),
    ("french.txt", 4650, "1cc10ab3268a76aa"),
    ("german.txt", 2229, "fed2a58edd6910ee"),
    ("italian.txt", 1012, "568035b4af7bda4f"),
    ("latin.txt", 218, "84ac8411841a4d8f"),
    ("middle_english.txt", 22120, "94ae337faad105ae"),
    ("polish.txt", 31536, "dcc37105a025e141"),
    ("portuguese.txt", 3333, "5c00f8f33b8d88ee"),
    ("spanish.txt", 2000, "8a3738c61aa507f2"),
]


def fetch_all() -> None:
    CORPORA_DIR.mkdir(parents=True, exist_ok=True)
    for fname, pg_id, prefix in GUTENBERG_CORPORA:
        dest = CORPORA_DIR / fname
        if dest.exists():
            print(f"[skip] {fname} already exists")
            continue
        url = f"https://www.gutenberg.org/cache/epub/{pg_id}/pg{pg_id}.txt"
        print(f"[fetch] {fname} <- {url}")
        urllib.request.urlretrieve(url, dest)
        actual = hashlib.sha256(dest.read_bytes()).hexdigest()
        status = "MATCH" if actual.startswith(prefix) else f"DIFF ({actual[:16]})"
        print(f"        sha256={status}")


if __name__ == "__main__":
    fetch_all()
