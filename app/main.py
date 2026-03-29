from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI

from app.core.config import get_settings
from app.core.auth import init_jwks
from app.core.database import init_db
from app.core.middleware import LoggingMiddleware
from app.modules.events.router import router as events_router
from app.modules.metrics.router import router as metrics_router
from fastapi.middleware.cors import CORSMiddleware



@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    await init_db()
    await init_jwks()
    yield


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title="Logging Service",
        version="0.1.0",
        lifespan=lifespan,
        docs_url="/docs" if settings.ENV == "local" else None,
        redoc_url="/redoc" if settings.ENV == "local" else None,
        openapi_url="/openapi.json" if settings.ENV == "local" else None,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(LoggingMiddleware)
    app.include_router(events_router)
    app.include_router(metrics_router)

    return app


app = create_app()
