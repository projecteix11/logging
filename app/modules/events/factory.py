from typing import Optional

from app.modules.events.schema import EventCreate


class EventFactory:

    @classmethod
    def api_error(
        cls,
        path: str,
        method: str,
        status_code: int,
        module: str = "http",
        user_id: Optional[str] = None,
        metadata: Optional[dict] = None,
    ) -> EventCreate:
        level = "error" if status_code >= 500 else "warning"
        return EventCreate(
            type="api_error",
            level=level,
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
        user_id: Optional[str] = None,
        metadata: Optional[dict] = None,
    ) -> EventCreate:
        return EventCreate(
            type="user_action",
            level="info",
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
        level: str = "info",
        metadata: Optional[dict] = None,
    ) -> EventCreate:
        return EventCreate(
            type="system_event",
            level=level,  # type: ignore[arg-type]
            module=module,
            action=action,
            metadata=metadata or {},
        )
