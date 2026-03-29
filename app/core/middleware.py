import asyncio
import time

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

from app.modules.events.factory import EventFactory
from app.modules.events.service import EventService


class LoggingMiddleware(BaseHTTPMiddleware):

    def __init__(self, app: ASGIApp) -> None:
        super().__init__(app)

    async def dispatch(self, request: Request, call_next) -> Response:
        start = time.perf_counter()
        response = await call_next(request)
        duration_ms = (time.perf_counter() - start) * 1000

        if response.status_code >= 400:
            event_data = EventFactory.api_error(
                path=request.url.path,
                method=request.method,
                status_code=response.status_code,
                source="logging",
                metadata={"duration_ms": round(duration_ms, 2)},
            )
            asyncio.create_task(EventService.create_event(event_data))

        return response
