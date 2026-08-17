"""
Amharic spell checker.

Uses SymSpell (Symmetric Delete algorithm) for fast fuzzy matching against a
pre-built, pre-normalized frequency dictionary (see
nlp/dictionaries/build_dictionary.py).

Note on coverage: Amharic is agglutinative - verbs and nouns take prefixes
and suffixes (negation, tense, object markers, possessives, plurals...), so
even a 270k-word dictionary won't contain every valid inflected form. A word
this flags as "unknown" isn't necessarily wrong; it just isn't in the crawl
this dictionary was built from. Bolting a morphological analyzer (e.g.
HornMorpho) in front of the lookup to strip common affixes before matching
is the natural next improvement here, not a rewrite.
"""

from symspellpy import SymSpell, Verbosity

from nlp.preprocessing.amharic_normalizer import extract_words, normalize


class AmharicSpellChecker:
    def __init__(
        self,
        dictionary_path: str,
        max_edit_distance: int = 2,
        prefix_length: int = 10,
    ):
        self.max_edit_distance = max_edit_distance
        self.symspell = SymSpell(
            max_dictionary_edit_distance=max_edit_distance,
            prefix_length=prefix_length,
        )
        loaded = self.symspell.load_dictionary(
            dictionary_path, term_index=0, count_index=1, separator=" ", encoding="utf-8"
        )
        if not loaded:
            raise RuntimeError(f"Failed to load Amharic dictionary from: {dictionary_path}")

    def check_word(self, word: str, max_suggestions: int = 3) -> dict:
        """Check a single already-normalized word."""
        candidates = self.symspell.lookup(
            word, Verbosity.CLOSEST, max_edit_distance=self.max_edit_distance
        )
        is_correct = bool(candidates) and candidates[0].distance == 0
        suggestions = [] if is_correct else [c.term for c in candidates[:max_suggestions]]
        return {"word": word, "is_correct": is_correct, "suggestions": suggestions}

    def check(self, text: str, max_suggestions: int = 3) -> list[dict]:
        """
        Normalize + tokenize free text, then check every word.
        Returns one result per word, in reading order.
        """
        results = []
        for word in extract_words(text):
            result = self.check_word(normalize(word), max_suggestions=max_suggestions)
            result["word"] = word
            results.append(result)
        return results
