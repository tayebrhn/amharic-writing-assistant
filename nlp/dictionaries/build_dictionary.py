"""
Builds nlp/dictionaries/amharic_words.txt from a raw word-frequency crawl.

Source data: a ~490k word Amharic frequency list crawled from the web
(github.com/yididiyan/amharic_spell_corrector, data/dictionary.txt, MIT
licensed). Format is "word count" per line.

This script does NOT ship the raw file - re-download it if you need to
rebuild from scratch. It:
  1. Normalizes every word with the same amharic_normalizer used at query
     time (critical: dictionary and queries must fold the same way, or valid
     alternate spellings will get flagged as wrong).
  2. Merges counts for words that collide after normalization/folding.
  3. Drops words below a minimum frequency (crawled web text contains real
     typos too - a raw word appearing once or twice is more likely noise
     than a legitimate word SymSpell should treat as "correct").
  4. Drops obvious scraping artifacts (multiple sentences glued together
     with no spaces, 30+ characters long).

Usage:
    python build_dictionary.py raw_dictionary.txt --min-count 3
"""

import argparse
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # repo root
from nlp.preprocessing.amharic_normalizer import normalize, extract_words


def build(raw_path: str, out_path: str, min_count: int, max_word_len: int) -> None:
    counts: Counter[str] = Counter()

    # The source crawl has a known quirk: its most frequent ~1-2k words
    # appear as exact-duplicate "word count" lines twice in the file
    # (looks like two crawl sessions got concatenated without a dedup
    # pass). Read unique raw lines only, so those don't get double-summed.
    with open(raw_path, encoding="utf-8") as f:
        unique_lines = set(line.strip() for line in f if line.strip())

    for line in unique_lines:
        parts = line.rsplit(" ", 1)
        if len(parts) != 2:
            continue
        word, count_str = parts
        try:
            count = int(count_str)
        except ValueError:
            continue

        normalized = normalize(word)
        # a "word" here should be a single token - drop lines where
        # normalization reveals it's actually glued-together text
        tokens = extract_words(normalized)
        if len(tokens) != 1:
            continue
        clean_word = tokens[0]
        if not (2 <= len(clean_word) <= max_word_len):
            continue

        counts[clean_word] += count

    kept = [(w, c) for w, c in counts.items() if c >= min_count]
    kept.sort(key=lambda wc: wc[1], reverse=True)

    with open(out_path, "w", encoding="utf-8") as f:
        for word, count in kept:
            f.write(f"{word} {count}\n")

    print(f"raw unique words after normalization: {len(counts)}")
    print(f"kept (count >= {min_count}): {len(kept)}")
    print(f"wrote {out_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("raw_path", help="path to raw 'word count' crawl file")
    parser.add_argument("--out", default=str(Path(__file__).parent / "amharic_words.txt"))
    parser.add_argument("--min-count", type=int, default=3)
    parser.add_argument("--max-word-len", type=int, default=30)
    args = parser.parse_args()
    build(args.raw_path, args.out, args.min_count, args.max_word_len)
