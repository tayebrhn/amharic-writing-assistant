import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from nlp.preprocessing.amharic_normalizer import extract_words, fold_homophones, normalize


def test_homophone_families_fold_to_same_form():
    assert fold_homophones("ሠላም") == fold_homophones("ሰላም") == "ሰላም"
    assert fold_homophones("ፀሐይ") == "ጸሀይ"
    # ዓ is the 4th-order ("-a") member of the ayin family; it folds to the
    # 4th-order member of the glottal-stop family, which is ኣ (not አ, the
    # 1st-order/base member) - each of the 7 orders maps positionally.
    assert fold_homophones("ዓመት") == "ኣመት"


def test_normalize_collapses_whitespace():
    assert normalize("ሰላም   ለዓለም\n\n") == "ሰላም ለኣለም"


def test_normalize_converts_legacy_wordspace():
    assert normalize("ሰላም፡ለዓለም") == "ሰላም ለኣለም"


def test_extract_words_excludes_attached_punctuation():
    words = extract_words(normalize("ይህ ትክክል ነው። እሺ፣ ቀጥል።"))
    assert words == ["ይህ", "ትክክል", "ነው", "እሺ", "ቀጥል"]


def test_fold_false_preserves_original_spelling():
    assert normalize("ሠላም", fold=False) == "ሠላም"
