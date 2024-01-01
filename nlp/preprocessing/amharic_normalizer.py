"""
Amharic text normalizer.

Every other service (spell check, grammar check, embeddings) should run text
through this module first. Without it, the same word spelled two valid-looking
ways will be treated as two different words everywhere downstream.

Why this is needed:
Amharic (Ge'ez script / fidel) has several letters that are pronounced
identically in modern speech but historically represented different sounds.
Writers use them interchangeably, which is one of the most common sources of
"misspellings" that aren't really typos so much as orthographic variation:

  - ሀ family (ha)   vs ሐ family (Ha)  vs ኀ family (xa) vs ኸ family (kha)
  - ሰ family (sa)   vs ሠ family (sha/śa)
  - ጸ family (tsa)  vs ፀ family (tsa, alternate)
  - አ family (glottal stop / alef) vs ዐ family (ayin)

Example: ሰላም and ሠላም ("peace") are both "correct" depending on which era's
orthography you learned. A dictionary that only has one of them will
wrongly flag the other as misspelled. This module folds every variant to one
canonical member of its family, and the dictionary-building script applies
the exact same folding, so lookups stay consistent in both directions.
"""

import re
import unicodedata

# Each tuple below is a 7-member family (the Ge'ez orders: -ä, -u, -i, -a, -e,
# bare consonant, -o). Position i in a variant family maps to position i in
# the canonical family.

_HA_CANON = "ሀሁሂሃሄህሆ"
_HA_VARIANTS = [
    "ሐሑሒሓሔሕሖ",  # "Ha" (pharyngeal)
    "ኀኁኂኃኄኅኆ",  # "xa" (velar)
    "ኸኹኺኻኼኽኾ",  # "kha" (rarer, loanwords)
]

_SA_CANON = "ሰሱሲሳሴስሶ"
_SA_VARIANTS = [
    "ሠሡሢሣሤሥሦ",  # "śa"
]

_TSA_CANON = "ጸጹጺጻጼጽጾ"
_TSA_VARIANTS = [
    "ፀፁፂፃፄፅፆ",  # alternate tsa
]

_GLOTTAL_CANON = "አኡኢኣኤእኦ"
_GLOTTAL_VARIANTS = [
    "ዐዑዒዓዔዕዖ",  # ayin
]

_FAMILIES = [
    (_HA_CANON, _HA_VARIANTS),
    (_SA_CANON, _SA_VARIANTS),
    (_TSA_CANON, _TSA_VARIANTS),
    (_GLOTTAL_CANON, _GLOTTAL_VARIANTS),
]


def _build_fold_map() -> dict:
    fold_map = {}
    for canon, variants in _FAMILIES:
        assert len(canon) == 7, f"canonical family must have 7 members: {canon!r}"
        for variant in variants:
            assert len(variant) == 7, f"variant family must have 7 members: {variant!r}"
            for canon_char, variant_char in zip(canon, variant):
                fold_map[variant_char] = canon_char
    return fold_map


_FOLD_MAP = _build_fold_map()
_FOLD_TABLE = str.maketrans(_FOLD_MAP)

# Legacy Ethiopic word-space (U+1361) - some older texts use it instead of a
# plain space between words.
_ETHIOPIC_WORDSPACE = "\u1361"

_WHITESPACE_RE = re.compile(r"\s+")

# A "word" for our purposes is a run of Ethiopic *syllable* characters only.
# U+1200-U+135F covers the Ge'ez/Amharic syllabary; deliberately stops short
# of U+1360-1368 (Ethiopic punctuation: word-space, full stop, comma, etc.)
# and U+1369-137C (Ethiopic digits), so punctuation glued directly onto a
# word (e.g. "ነው።" with no space before the period) doesn't get swallowed
# into the token and cause a false "misspelling".
ETHIOPIC_WORD_RE = re.compile(r"[\u1200-\u135F]+")


def fold_homophones(text: str) -> str:
    """Map each homophone-family variant letter to its canonical form."""
    return text.translate(_FOLD_TABLE)


def normalize(text: str, fold: bool = True) -> str:
    """
    Normalize Amharic text for downstream NLP.

    - Unicode NFC normalization
    - Legacy word-space (፡) -> plain space
    - Collapse repeated whitespace, strip
    - Fold homophone character families to a canonical form (set fold=False
      to skip this, e.g. if you want to preserve the writer's original
      orthography for display purposes)
    """
    text = unicodedata.normalize("NFC", text)
    text = text.replace(_ETHIOPIC_WORDSPACE, " ")
    text = _WHITESPACE_RE.sub(" ", text).strip()
    if fold:
        text = fold_homophones(text)
    return text


def extract_words(text: str) -> list[str]:
    """Pull out runs of Ethiopic-script characters as tokens, in order."""
    return ETHIOPIC_WORD_RE.findall(text)


if __name__ == "__main__":
    samples = ["ሠላም ለዓለም", "ፀሐይ ወጣች", "እሑድ ዕለት"]
    for s in samples:
        print(f"{s!r} -> {normalize(s)!r}")
