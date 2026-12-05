"""Read-only HTTP API for the AI news archive."""

from datetime import date
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict

from news_store import DEFAULT_DATABASE_PATH, NewsStore


Category = Literal["agents", "models", "research", "products"]


class StoryResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: int
    title: str
    link: str
    published_at: str
    summary: str
    categories: list[str]
    sources: list[str]
    source_weight: int
    created_at: str


class StoryListResponse(BaseModel):
    items: list[StoryResponse]
    total: int
    limit: int
    offset: int


class HealthResponse(BaseModel):
    status: str


def create_app(database_path: str | Path = DEFAULT_DATABASE_PATH) -> FastAPI:
    store = NewsStore(database_path)
    app = FastAPI(
        title="AI News Archive API",
        version="0.1.0",
        description="Read-only API for curated AI news collected from RSS feeds.",
    )
    app.state.news_store = store
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
        allow_credentials=False,
        allow_methods=["GET"],
        allow_headers=["*"],
    )

    @app.get("/health", response_model=HealthResponse, tags=["health"])
    def health() -> HealthResponse:
        store.initialize()
        return HealthResponse(status="ok")

    @app.get("/api/stories", response_model=StoryListResponse, tags=["stories"])
    def list_stories(
        limit: int = Query(default=20, ge=1, le=100),
        offset: int = Query(default=0, ge=0),
        category: Category | None = Query(default=None),
        published_from: date | None = Query(default=None),
        published_to: date | None = Query(default=None),
    ) -> StoryListResponse:
        if published_from and published_to and published_from > published_to:
            raise HTTPException(
                status_code=422,
                detail="published_from must be on or before published_to",
            )
        items, total = store.list_stories(
            limit=limit,
            offset=offset,
            category=category,
            published_from=published_from.isoformat() if published_from else None,
            published_to=published_to.isoformat() if published_to else None,
        )
        return StoryListResponse(items=items, total=total, limit=limit, offset=offset)

    @app.get("/api/stories/{story_id}", response_model=StoryResponse, tags=["stories"])
    def get_story(story_id: int) -> StoryResponse:
        story = store.get_story(story_id)
        if story is None:
            raise HTTPException(status_code=404, detail="Story not found")
        return StoryResponse(**story)

    return app


app = create_app()
