from fastapi import Header, HTTPException

from app.core.config import get_settings


async def verify_api_key(x_api_key: str = Header(...)) -> None:
    """Validate the X-API-Key header against the configured ingest key."""
    settings = get_settings()
    if not settings.INGEST_API_KEY or x_api_key != settings.INGEST_API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
