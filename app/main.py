"""
DocuMind AI entry point: a RAG + agent-powered document intelligence API.
"""
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import chat, documents

logging.basicConfig(
    level=logging.DEBUG if settings.debug else logging.INFO,
    format="time=%(asctime)s level=%(levelname)s logger=%(name)s msg=%(message)s",
)
logger = logging.getLogger("documind")

app = FastAPI(
    title=settings.app_name,
    description="RAG + LangGraph agent that answers questions from uploaded documents and MCP tools.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(documents.router)
app.include_router(chat.router)


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok", "service": settings.app_name}


@app.on_event("startup")
async def on_startup():
    logger.info("%s started", settings.app_name)
