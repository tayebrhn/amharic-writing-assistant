from nlp.dictionaries.build_dictionary import build


def test_build_orders_equal_frequency_words_deterministically(tmp_path):
    raw_path = tmp_path / "raw.txt"
    out_path = tmp_path / "dictionary.txt"
    raw_path.write_text("ቤት 3\nሰላም 3\nነው 5\n", encoding="utf-8")

    build(str(raw_path), str(out_path), min_count=3, max_word_len=30)

    assert out_path.read_text(encoding="utf-8").splitlines() == [
        "ነው 5",
        "ሰላም 3",
        "ቤት 3",
    ]
