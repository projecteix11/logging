from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient

from app.core.config import get_settings


async def init_db() -> None:
    # Deferred import to avoid circular imports at module load time.
    from app.modules.events.model import Event

    settings = get_settings()
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    await init_beanie(
        database=client[settings.MONGODB_DB],
        document_models=[Event],
    )
