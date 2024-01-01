# Amharic Writing Assistant

Status: Phase 1 (spell check) working end to end. Grammar, similarity, and
rewrite are stubbed out as empty folders for later phases.

## Run it

    docker-compose up --build

This starts the API on http://localhost:8000 (docs at /docs) and a Postgres
instance with the pgvector extension on :5432. The `db` service isn't used
by any code yet - it's provisioned early for Phase 2 (similarity engine).

Check it's up:

    curl http://localhost:8000/health

Spell-check some text:

    curl -X POST http://localhost:8000/spell/check \
      -H "Content-Type: application/json" \
      -d '{"text": "ሰላም እንደምን ነህ"}'

Response is one entry per word, in reading order:

    {
      "results": [
        {"word": "ሰላም", "is_correct": true, "suggestions": []},
        {"word": "እንደምን", "is_correct": true, "suggestions": []},
        {"word": "ነህ", "is_correct": true, "suggestions": []}
      ]
    }

## Local dev without Docker

    cd api
    pip install -r requirements.txt
    AMHARIC_DICTIONARY_PATH=../nlp/dictionaries/amharic_words.txt uvicorn main:app --reload

## Tests

    pip install pytest httpx
    AMHARIC_DICTIONARY_PATH=nlp/dictionaries/amharic_words.txt pytest tests/ -v

## How the spell checker works

1. `nlp/preprocessing/amharic_normalizer.py` folds Amharic's homophone
   letter families (e.g. ሰ/ሠ, ጸ/ፀ, ሀ/ሐ/ኀ/ኸ, አ/ዐ - letters pronounced
   identically today but historically distinct) down to one canonical
   spelling, and cleans whitespace/legacy punctuation.
2. `nlp/dictionaries/amharic_words.txt` is a ~270k word frequency
   dictionary, normalized with the *exact same* folding function, built by
   `nlp/dictionaries/build_dictionary.py` from a public ~490k word Amharic
   web-crawl frequency list
   ([yididiyan/amharic_spell_corrector](https://github.com/yididiyan/amharic_spell_corrector),
   MIT licensed). Words appearing fewer than 3 times in the source crawl are
   dropped as likely noise.
3. `api/services/spell_checker.py` wraps `symspellpy` (Symmetric Delete
   algorithm) over that dictionary for fast fuzzy lookup, edit distance ≤2.
4. `api/models/loaded_models.py` loads the dictionary once at startup
   (~7s) and caches it, so requests don't pay that cost.

## Known limitations (read before you trust the output)

- **The dictionary isn't a curated wordlist, it's word frequency from raw
  web text.** A handful of common typos survive the min-count-3 filter
  simply because they're common online too (e.g. ኢትዮፕያ, a frequent
  misspelling of ኢትዮጵያ, appears 12+ times in the source crawl). Raising
  `--min-count` in `build_dictionary.py` trims more of this at the cost of
  losing legitimate rare words. Cross-checking against a curated source
  (e.g. the historical dictionaries compiled in
  [geezorg/data](https://github.com/geezorg/data)) would help more than
  just raising the threshold.
- **No morphological analysis yet.** Amharic is agglutinative - a valid
  word with an unusual prefix/suffix combination that never showed up in
  the source crawl will get flagged as "unknown" even though it's
  correctly formed. Stemming with a morphological analyzer (HornMorpho is
  the standard reference tool here) before dictionary lookup is the fix,
  and is a self-contained addition to `spell_checker.py`, not a rewrite.
- Suggestions are ranked by edit distance then frequency, nothing smarter.

## Layout

    api/            FastAPI app (Phase 1: routers/spell.py, services/spell_checker.py)
    nlp/            normalizer, dictionary + the script that builds it
    storage/        empty - Phase 2 (pgvector-backed similarity search)
    client/         empty - Phase 5
    tests/          pytest suite for the normalizer and the API
