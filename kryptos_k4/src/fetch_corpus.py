"""Fetch the 14 public-domain Project Gutenberg texts used in the K4 running-key sweep."""

from __future__ import annotations

import hashlib
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORPUS_DIR = ROOT / "data" / "corpus"

# (filename, gutenberg_id, expected_sha256)
GUTENBERG_TEXTS = [
    ("pg10.txt", 10, "0204adaed1f25700aa854218cae63c7172228c41088f335e99167a071eed83c0"),
    ("pg100_shakespeare.txt", 100, "eb61e33cab23dbe712ad57091ded6c7292ba91ac3bb2764f51a3223ec0068fe5"),
    ("pg1184_monte_cristo.txt", 1184, "99245b8f3f6b637a3670d37305bb1ba52003f05797b6638571562999fd623f9c"),
    ("pg1232_the_prince.txt", 1232, "33496a305f7a4b933784fb5aec95f920fbc3d4687794817e4cc444aa6578d2e4"),
    ("pg135_les_miserables.txt", 135, "6cf3b9d6fc5e6f733737425267d3af296d7f99f9b9fd1d255a3ab7689a6346ab"),
    ("pg14400.txt", 14400, "39971df4027f413ccaa8dc32d999d158d343b376f4abb3490237d0bf1b2e0024"),
    ("pg17325.txt", 17325, "9ebb79c9109fd4a6c4fd64beb98be2949108857e1a9750c6ceb9be7a2b966a24"),
    ("pg2147.txt", 2147, "c8d5fec040f1dc29be8d4e9cb7d3279b65bf894adea50544d99d400b2d587386"),
    ("pg2600.txt", 2600, "2d5bb2ad5f422765e714617e21fa31bbaf8958aa79682c86fca6660fcc5d1b2b"),
    ("pg4300_ulysses.txt", 4300, "e03094626f9528cf3fc287a49d6edbdbf47cd40483cb13ceb301e74e15ebbf9e"),
    ("pg44608.txt", 44608, "8e3b7542ab9eb79518b1af82d2c2aa5f37f515dd7b1126e83b8a81f70f8d7515"),
    ("pg48382_thebes_carter.txt", 48382, "8c06225228735e9f2615e458553b935b2216eb5dbc99ecb934c82cc3fcd2468c"),
    ("pg59783_tutankhamen.txt", 59783, "ebb4eb13b2a71641ef1e933b22e0ba6f7823d35b1690cd545de50df9813f1ce"),
    ("pg7993_oliver_goldsmith.txt", 7993, "5e42360fce52a7b2c30f71a8d9c75e3583e8bea77c6998f753a89e571b9754bc"),
]


def fetch_all() -> None:
    CORPUS_DIR.mkdir(parents=True, exist_ok=True)
    for fname, pg_id, expected_sha in GUTENBERG_TEXTS:
        dest = CORPUS_DIR / fname
        if dest.exists():
            print(f"[skip] {fname} already exists")
            continue
        url = f"https://www.gutenberg.org/cache/epub/{pg_id}/pg{pg_id}.txt"
        print(f"[fetch] {fname} <- {url}")
        urllib.request.urlretrieve(url, dest)
        actual = hashlib.sha256(dest.read_bytes()).hexdigest()
        status = "MATCH" if actual == expected_sha else f"DIFF ({actual[:12]})"
        print(f"        sha256={status}")


if __name__ == "__main__":
    fetch_all()
