from datetime import datetime
from typing import Any, Literal, Optional
from uuid import uuid4

from pydantic import BaseModel, Field

from app.modules.events.model import EventType, EventLevel, EventSource


class EventCreate(BaseModel):
    """Input DTO — what the caller sends over the wire."""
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
    session_id: str = Field(default_factory=lambda: str(uuid4()))
    request_id: str = Field(default_factory=lambda: str(uuid4()))
    metadata: dict[str, Any] = Field(default_factory=dict)


class EventResponse(BaseModel):
    """Output DTO — what we return to the caller."""
    id: str
    timestamp: datetime
    type: str
    level: str
    source: str
    module: str
    action: str
    http_method: Optional[str] = None
    path: Optional[str] = None
    status_code: Optional[int] = None
    duration_ms: Optional[float] = None
    user_id: Optional[str] = None
    session_id: str
    request_id: str
    metadata: dict[str, Any]

    model_config = {"from_attributes": True}


class EventFilter(BaseModel):
    """Query parameter DTO — validated filter bag."""
    type: Optional[EventType] = None
    level: Optional[EventLevel] = None
    source: Optional[EventSource] = None
    module: Optional[str] = None
    http_method: Optional[str] = None
    limit: int = Field(default=50, ge=1, le=500)
