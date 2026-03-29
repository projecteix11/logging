from app.core.redaction import redact_metadata
from app.modules.events.repository import EventRepository
from app.modules.events.schema import EventCreate, EventFilter, EventResponse


class EventService:

    @staticmethod
    def _to_response(event) -> EventResponse:
        return EventResponse(
            id=str(event.id),
            timestamp=event.timestamp,
            type=event.type,
            level=event.level,
            source=event.source,
            module=event.module,
            action=event.action,
            http_method=event.http_method,
            path=event.path,
            status_code=event.status_code,
            duration_ms=event.duration_ms,
            user_id=event.user_id,
            session_id=event.session_id,
            request_id=event.request_id,
            metadata=event.metadata,
        )

    @staticmethod
    async def create_event(data: EventCreate) -> EventResponse:
        if data.metadata:
            data = data.model_copy(update={"metadata": redact_metadata(data.metadata)})
        event = await EventRepository.create(data)
        return EventService._to_response(event)

    @staticmethod
    async def list_events(filters: EventFilter) -> list[EventResponse]:
        events = await EventRepository.find_many(filters)
        return [EventService._to_response(e) for e in events]
