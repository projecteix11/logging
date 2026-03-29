from datetime import datetime, timezone
from typing import Any, Literal, Optional

from beanie import Document
from pymongo import ASCENDING, DESCENDING, IndexModel
from pydantic import Field
import uuid


EventType = Literal["api_error", "user_action", "auth_event", "system_event"]
EventLevel = Literal["info", "warning", "error", "fatal"]
EventSource = Literal["api", "management", "clients", "logging"]


class Event(Document):
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    type: EventType
    level: EventLevel
    source: EventSource = "logging"
    module: str
    action: str
    http_method: Optional[str] = None
    path: Optional[str] = None
    status_code: Optional[int] = None
    duration_ms: Optional[float] = None
    user_id: Optional[str] = None
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    request_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    metadata: dict[str, Any] = Field(default_factory=dict)
    expires_at: Optional[datetime] = None

    class Settings:
        name = "events"
        indexes = [
            [("timestamp", DESCENDING)],
            [("type", ASCENDING), ("timestamp", DESCENDING)],
            [("source", ASCENDING), ("timestamp", DESCENDING)],
            [("module", ASCENDING), ("timestamp", DESCENDING)],
            [("http_method", ASCENDING), ("type", ASCENDING)],
            [("user_id", ASCENDING), ("timestamp", DESCENDING)],
            "request_id",
            IndexModel(
                [("expires_at", ASCENDING)],
                expireAfterSeconds=0,
            ),
        ]
