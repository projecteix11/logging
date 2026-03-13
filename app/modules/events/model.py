from datetime import datetime, timezone
from typing import Any, Literal, Optional

from beanie import Document
from pymongo import ASCENDING, DESCENDING
from pydantic import Field
import uuid


class Event(Document):
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    type: Literal["api_error", "user_action", "system_event"]
    level: Literal["info", "warning", "error"]
    module: str
    action: str
    http_method: Optional[str] = None
    path: Optional[str] = None
    status_code: Optional[int] = None
    user_id: Optional[str] = None
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    request_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    metadata: dict[str, Any] = Field(default_factory=dict)

    class Settings:
        name = "events"
        indexes = [
            [("timestamp", DESCENDING)],
            [("type", ASCENDING), ("timestamp", DESCENDING)],
            [("module", ASCENDING), ("timestamp", DESCENDING)],
            [("http_method", ASCENDING), ("type", ASCENDING)],
            [("user_id", ASCENDING), ("timestamp", DESCENDING)],
            "request_id",
        ]
