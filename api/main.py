from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.models.loaded_models import get_spell_checker
from api.routers import spell


@asynccontextmanager
async def lifespan(app: FastAPI):
    # load the dictionary once here, not on the first incoming request
    get_spell_checker()
    yield


app = FastAPI(
    title="Amharic Writing Assistant API",
    version="0.1.0",
    description="Phase 1: spell check. Grammar, similarity, and rewrite land in later phases.",
    lifespan=lifespan,
)

# wide open for local dev (browser extension / web-editor on a different
# origin) - tighten this before deploying anywhere real.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


app.include_router(spell.router, prefix="/spell", tags=["spell"])
