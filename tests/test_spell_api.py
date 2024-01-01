import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "api"))
os.environ.setdefault(
    "AMHARIC_DICTIONARY_PATH", str(REPO_ROOT / "nlp/dictionaries/amharic_words.txt")
)

import pytest
from fastapi.testclient import TestClient

from main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_correct_sentence_has_no_flagged_words(client):
    r = client.post("/spell/check", json={"text": "ሰላም እንደምን ነህ"})
    assert r.status_code == 200
    results = r.json()["results"]
    assert len(results) == 3
    assert all(w["is_correct"] for w in results)


def test_homophone_variant_spelling_is_accepted(client):
    r = client.post("/spell/check", json={"text": "ሠላም"})
    assert r.json()["results"][0]["is_correct"] is True


def test_nonsense_word_is_flagged(client):
    r = client.post("/spell/check", json={"text": "ዽዽዽዽዽ"})
    result = r.json()["results"][0]
    assert result["is_correct"] is False


def test_punctuation_does_not_break_tokenization(client):
    r = client.post("/spell/check", json={"text": "ነው።"})
    results = r.json()["results"]
    assert results[0]["word"] == "ነው"
    assert results[0]["is_correct"] is True
