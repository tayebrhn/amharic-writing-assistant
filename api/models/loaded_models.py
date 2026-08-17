"""
Central place for anything expensive to load (dictionaries, embedding
models, etc). Loaded once per process and cached - routers/services should
always fetch models through here, never construct them directly, so we
don't accidentally reload a dictionary or model on every request.
"""

import os
from functools import lru_cache
from pathlib import Path

from api.services.spell_checker import AmharicSpellChecker

DEFAULT_DICTIONARY_PATH = (
    Path(__file__).resolve().parents[2] / "nlp" / "dictionaries" / "amharic_words.txt"
)
DICTIONARY_PATH = os.environ.get("AMHARIC_DICTIONARY_PATH", str(DEFAULT_DICTIONARY_PATH))


@lru_cache(maxsize=1)
def get_spell_checker() -> AmharicSpellChecker:
    return AmharicSpellChecker(dictionary_path=DICTIONARY_PATH)
