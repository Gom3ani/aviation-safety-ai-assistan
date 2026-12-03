from __future__ import annotations
from contextlib import asynccontextmanager
from typing import Any
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from src import config


class QueryRequest(BaseModel):
    question: str = Field(min_length=3, max_length=4000, description="Question about aviation safety")
    top_k: int = Field(default=config.TOP_K, ge=1, le=10)


class SourceItem(BaseModel):
    label: str
    filename: str | None = None
    page: int | str | None = None
    category: str | None = None
    document_type: str | None = None
    distance: float | None = None
    excerpt: str = ""


class QueryResponse(BaseModel):
    answer: str
    sources: list[SourceItem]
    generation_status: str
    retrieval_status: str
    elapsed_seconds: float
    generation_error: str | None = None


def create_app(pipeline: Any | None = None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.pipeline = pipeline
        app.state.startup_error = None
        if app.state.pipeline is None:
            try:
                from src.rag_pipeline import AviationRAGPipeline
                app.state.pipeline = AviationRAGPipeline()
            except Exception as exc:
                app.state.startup_error = f"{type(exc).__name__}: {exc}"
        yield

    application = FastAPI(
        title="Aviation Safety AI Assistant",
        description="Grounded aviation-safety RAG over the supplied Chroma knowledge base.",
        version="1.0.0",
        lifespan=lifespan,
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=config.CORS_ORIGINS or ["*"],
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["*"],
    )

    @application.get("/health")
    @application.get("/api/health", include_in_schema=False)
    def health():
        current = application.state.pipeline
        if current is None:
            return {"status": "degraded", "project": "Aviation Safety AI", "error": application.state.startup_error}
        try:
            details = current.health()
        except Exception as exc:
            details = {"error": f"{type(exc).__name__}: {exc}"}
        return {"status": "ok", "project": "Aviation Safety AI", "details": details}

    @application.post("/query", response_model=QueryResponse)
    @application.post("/api/query", response_model=QueryResponse, include_in_schema=False)
    def query(payload: QueryRequest):
        current = application.state.pipeline
        if current is None:
            raise HTTPException(status_code=503, detail=f"RAG pipeline is not initialized: {application.state.startup_error}")
        try:
            result = current.ask(payload.question.strip(), top_k=payload.top_k)
            return result
        except Exception as exc:
            raise HTTPException(status_code=500, detail=f"Query failed: {type(exc).__name__}: {exc}") from exc

    @application.get("/")
    def root():
        return {"message": "Aviation Safety AI Assistant API", "docs": "/docs", "health": "/health"}

    return application


app = create_app()
