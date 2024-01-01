"""
Central place for anything expensive to load (dictionaries, embedding
models, etc). Loaded once per process and cached - routers/services should
always fetch models through here, never construct them directly, so we
don't accidentally reload a dictionary or model on every request.
"""

import os
from functools import lru_cache

from services.spell_checker import AmharicSpellChecker

DICTIONARY_PATH = os.environ.get(
    "AMHARIC_DICTIONARY_PATH", "nlp/dictionaries/amharic_words.txt"
)


@lru_cache(maxsize=1)
def get_spell_checker() -> AmharicSpellChecker:
    return AmharicSpellChecker(dictionary_path=DICTIONARY_PATH)
