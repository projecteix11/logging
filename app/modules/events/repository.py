from app.modules.events.model import Event
from app.modules.events.schema import EventCreate, EventFilter


class EventRepository:

    @staticmethod
    async def create(data: EventCreate) -> Event:
        event = Event(**data.model_dump())
        await event.insert()
        return event

    @staticmethod
    async def find_many(filters: EventFilter) -> list[Event]:
        query: dict = {}

        if filters.type is not None:
            query["type"] = filters.type
        if filters.level is not None:
            query["level"] = filters.level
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
