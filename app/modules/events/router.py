from typing import Annotated, Optional

from fastapi import APIRouter, Depends, Query, status

from app.core.auth import verify_supabase_jwt
from app.modules.events.schema import EventCreate, EventFilter, EventResponse
from app.modules.events.service import EventService

router = APIRouter(
    prefix="/api/v1/events",
    tags=["events"],
    dependencies=[Depends(verify_supabase_jwt)],
)


async def get_event_filter(
    type: Annotated[Optional[str], Query()] = None,
    level: Annotated[Optional[str], Query()] = None,
    module: Annotated[Optional[str], Query()] = None,
    http_method: Annotated[Optional[str], Query()] = None,
    limit: Annotated[int, Query(ge=1, le=500)] = 50,
) -> EventFilter:
    return EventFilter(
        type=type,
        level=level,
        module=module,
        http_method=http_method,
        limit=limit,
    )


EventFilterDep = Annotated[EventFilter, Depends(get_event_filter)]


@router.post("/", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
async def create_event(data: EventCreate) -> EventResponse:
    return await EventService.create_event(data)


@router.get("/", response_model=list[EventResponse], status_code=status.HTTP_200_OK)
async def list_events(filters: EventFilterDep) -> list[EventResponse]:
    return await EventService.list_events(filters)
