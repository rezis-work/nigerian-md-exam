from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.auth import ensure_demo_user
from app.config import get_settings
from app.db import SessionLocal, init_db
from app.routers import (
    analytics_router,
    auth_router,
    cbt_router,
    community_router,
    mentors_router,
    meq_router,
    osce_router,
    rag_router,
    spotter_router,
    tracks_router,
)
from app.services.cache import redis_cache
from app.services.ingestion import seed_from_directory
from app.services.llm import llm_service
from app.services.mentor_scheduler import start_mentor_scheduler, stop_mentor_scheduler
from app.services.qdrant_store import qdrant_store
from app.services.storage import tigris_storage

settings = get_settings()
_CANDIDATE_SEED_DIRS = [
    Path(__file__).resolve().parents[2] / "data" / "seed",
    Path(__file__).resolve().parents[2].parent / "data" / "seed",
    Path("/app/data/seed"),
]
SEED_DIR = next((p for p in _CANDIDATE_SEED_DIRS if p.exists()), _CANDIDATE_SEED_DIRS[0])


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    with SessionLocal() as db:
        ensure_demo_user(db)
    qdrant_store.ensure_collections()
    if SEED_DIR.exists():
        seed_from_directory(SEED_DIR, force=False)
    start_mentor_scheduler()
    yield
    stop_mentor_scheduler()


app = FastAPI(
    title="MedPrep NG — Nigerian Medical Exam AI & Qdrant RAG Platform",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_origin_regex=r"https://nigerian-md.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(tracks_router.router)
app.include_router(rag_router.router)
app.include_router(cbt_router.router)
app.include_router(spotter_router.router)
app.include_router(osce_router.router)
app.include_router(meq_router.router)
app.include_router(analytics_router.router)
app.include_router(mentors_router.router)
app.include_router(community_router.router)


@app.get("/health")
def health():
    return {
        "status": "ok",
        "orchestrator": "langchain+langgraph",
        "graphs": [
            "rag_graph",
            "osce_turn_graph",
            "osce_grade_graph",
            "meq_grade_graph",
            "mcq_explain_graph",
            "agent_checkin_graph",
            "mentor_council_graph",
            "cbt_generator_graph",
            "spotter_grade_graph",
        ],
        "ai_provider": llm_service.provider,
        "live_llm": llm_service.is_live_llm,
        "models": {
            "sol": settings.openai_sol_model,
            "luna": settings.openai_luna_model,
            "realtime": settings.openai_realtime_model,
            "embeddings": settings.openai_embed_model,
            "mentors": {
                "ada": settings.openai_sol_model,
                "emeka": settings.openai_sol_model,
                "tunde": settings.openai_luna_model,
            },
        },
        "voice_osce_enabled": bool(
            settings.stream_api_key and settings.stream_api_secret and settings.openai_api_key
        ),
        "qdrant_mode": settings.qdrant_mode,
        "qdrant_collections": qdrant_store.get_collection_counts(),
        "redis": redis_cache.status(),
        "tigris": tigris_storage.status(),
    }
