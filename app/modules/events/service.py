from app.modules.events.repository import EventRepository
from app.modules.events.schema import EventCreate, EventFilter, EventResponse


class EventService:

    @staticmethod
    async def create_event(data: EventCreate) -> EventResponse:
        event = await EventRepository.create(data)
        return EventResponse(
            id=str(event.id),
            timestamp=event.timestamp,
            type=event.type,
            level=event.level,
            module=event.module,
            action=event.action,
            http_method=event.http_method,
            path=event.path,
            status_code=event.status_code,
            user_id=event.user_id,
            session_id=event.session_id,
            request_id=event.request_id,
            metadata=event.metadata,
        )

    @staticmethod
    async def list_events(filters: EventFilter) -> list[EventResponse]:
        events = await EventRepository.find_many(filters)
        return [
            EventResponse(
                id=str(e.id),
                timestamp=e.timestamp,
                type=e.type,
                level=e.level,
                module=e.module,
                action=e.action,
                http_method=e.http_method,
                path=e.path,
                status_code=e.status_code,
                user_id=e.user_id,
                session_id=e.session_id,
                request_id=e.request_id,
                metadata=e.metadata,
            )
            for e in events
        ]
