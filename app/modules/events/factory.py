from typing import Optional

from app.modules.events.model import EventLevel, EventSource
from app.modules.events.schema import EventCreate


class EventFactory:

    @classmethod
    def api_error(
        cls,
        path: str,
        method: str,
        status_code: int,
        source: EventSource = "logging",
        module: str = "http",
        user_id: Optional[str] = None,
        metadata: Optional[dict] = None,
    ) -> EventCreate:
        level: EventLevel = "error" if status_code >= 500 else "warning"
        return EventCreate(
            type="api_error",
            level=level,
            source=source,
            module=module,
            action=f"{method.upper()} {path}",
            http_method=method.upper(),
            path=path,
            status_code=status_code,
            user_id=user_id,
            metadata=metadata or {},
        )

    @classmethod
    def user_action(
        cls,
        module: str,
        action: str,
        source: EventSource = "logging",
        user_id: Optional[str] = None,
        metadata: Optional[dict] = None,
    ) -> EventCreate:
        return EventCreate(
            type="user_action",
            level="info",
            source=source,
            module=module,
            action=action,
            user_id=user_id,
            metadata=metadata or {},
        )

    @classmethod
    def system_event(
        cls,
        module: str,
        action: str,
        source: EventSource = "logging",
        level: EventLevel = "info",
        metadata: Optional[dict] = None,
    ) -> EventCreate:
        return EventCreate(
            type="system_event",
            level=level,
            source=source,
            module=module,
            action=action,
            metadata=metadata or {},
        )

    @classmethod
    def canonical_line(
        cls,
        source: EventSource,
        method: str,
        path: str,
        status_code: int,
        duration_ms: float,
        user_id: Optional[str] = None,
        request_id: Optional[str] = None,
        metadata: Optional[dict] = None,
    ) -> EventCreate:
        level: EventLevel = (
            "error" if status_code >= 500
            else "warning" if status_code >= 400
            else "info"
        )
        event_type = "api_error" if status_code >= 400 else "system_event"
        meta = {**(metadata or {})}
        if request_id:
            meta["request_id"] = request_id
        return EventCreate(
            type=event_type,
            level=level,
            source=source,
            module="http",
            action=f"{method.upper()} {path} -> {status_code}",
            http_method=method.upper(),
            path=path,
            status_code=status_code,
            duration_ms=round(duration_ms, 2),
            user_id=user_id,
            metadata=meta,
        )

    @classmethod
    def payment_event(
        cls,
        action: str,
        order_id: str,
        amount: float,
        method: str,
        source: EventSource = "api",
        user_id: Optional[str] = None,
        error: Optional[str] = None,
    ) -> EventCreate:
        level: EventLevel = "error" if error else "info"
        meta: dict = {"order_id": order_id, "amount": amount, "payment_method": method}
        if error:
            meta["error"] = error
        return EventCreate(
            type="user_action",
            level=level,
            source=source,
            module="payments",
            action=action,
            user_id=user_id,
            metadata=meta,
        )
