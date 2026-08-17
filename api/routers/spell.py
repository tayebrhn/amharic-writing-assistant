from fastapi import APIRouter
from pydantic import BaseModel, Field

from api.models.loaded_models import get_spell_checker

router = APIRouter()


class SpellCheckRequest(BaseModel):
    text: str = Field(
        ...,
        description="Amharic text to check",
        min_length=1,
        max_length=10_000,
    )
    max_suggestions: int = Field(3, ge=1, le=10)


class WordResult(BaseModel):
    word: str
    is_correct: bool
    suggestions: list[str]


class SpellCheckResponse(BaseModel):
    results: list[WordResult]


@router.post("/check", response_model=SpellCheckResponse)
def check_spelling(request: SpellCheckRequest) -> SpellCheckResponse:
    checker = get_spell_checker()
    results = checker.check(request.text, max_suggestions=request.max_suggestions)
    return SpellCheckResponse(results=results)
