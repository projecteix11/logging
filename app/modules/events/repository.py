from datetime import timedelta

from app.core.config import get_settings
from app.modules.events.model import Event
from app.modules.events.schema import EventCreate, EventFilter

_RETENTION: dict[str, str] = {
    "info": "RETENTION_DAYS_INFO",
    "warning": "RETENTION_DAYS_WARNING",
    "error": "RETENTION_DAYS_ERROR",
}


class EventRepository:

    @staticmethod
    async def create(data: EventCreate) -> Event:
        dump = data.model_dump()

        settings = get_settings()
        attr = _RETENTION.get(dump["level"])
        if attr:
            from datetime import datetime, timezone
            days = getattr(settings, attr)
            dump["expires_at"] = datetime.now(timezone.utc) + timedelta(days=days)
        # fatal level → no expiry (expires_at stays None)

        event = Event(**dump)
        await event.insert()
        return event

    @staticmethod
    async def find_many(filters: EventFilter) -> list[Event]:
        query: dict = {}

        if filters.type is not None:
            query["type"] = filters.type
        if filters.level is not None:
            query["level"] = filters.level
        if filters.source is not None:
            query["source"] = filters.source
        if filters.module is not None:
            query["module"] = filters.module
        if filters.http_method is not None:
            query["http_method"] = filters.http_method

        return (
            await Event.find(query)
            .sort([("timestamp", -1)])
            .limit(filters.limit)
            .to_list()
        )
