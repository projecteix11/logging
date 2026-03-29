from typing import Annotated, Optional

from fastapi import APIRouter, Depends, Query, status

from app.core.auth import verify_supabase_jwt
from app.core.apikey_auth import verify_api_key
from app.modules.events.schema import EventCreate, EventFilter, EventResponse
from app.modules.events.service import EventService

router = APIRouter(
    prefix="/api/v1/events",
    tags=["events"],
)


async def get_event_filter(
    type: Annotated[Optional[str], Query()] = None,
    level: Annotated[Optional[str], Query()] = None,
    source: Annotated[Optional[str], Query()] = None,
    module: Annotated[Optional[str], Query()] = None,
    http_method: Annotated[Optional[str], Query()] = None,
    limit: Annotated[int, Query(ge=1, le=500)] = 50,
) -> EventFilter:
    return EventFilter(
        type=type,
        level=level,
        source=source,
        module=module,
        http_method=http_method,
        limit=limit,
    )


EventFilterDep = Annotated[EventFilter, Depends(get_event_filter)]


# ── JWT-protected endpoints (management dashboard) ──────────────────────────


@router.post(
    "/",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_supabase_jwt)],
)
async def create_event(data: EventCreate) -> EventResponse:
    return await EventService.create_event(data)


@router.get(
    "/",
    response_model=list[EventResponse],
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_supabase_jwt)],
)
async def list_events(filters: EventFilterDep) -> list[EventResponse]:
    return await EventService.list_events(filters)


# ── API-key-protected endpoints (anonymous clients & backend services) ───────

_MAX_BATCH = 50


@router.post(
    "/ingest",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_api_key)],
)
async def ingest_event(data: EventCreate) -> dict:
    await EventService.create_event(data)
    return {"ok": True}


@router.post(
    "/ingest/batch",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_api_key)],
)
async def ingest_events_batch(data: list[EventCreate]) -> dict:
    count = 0
    for event in data[:_MAX_BATCH]:
        await EventService.create_event(event)
        count += 1
    return {"ok": True, "count": count}
