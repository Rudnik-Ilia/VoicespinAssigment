from __future__ import annotations

from typing import Any, Self

from core.contracts import BasePayloadBuilder


class CallPayload(BasePayloadBuilder):
    def __init__(self) -> None:
        self._payload: dict[str, Any] = {}

    @classmethod
    def builder(cls) -> Self:
        return cls()

    def add_external_id(self, external_id: Any) -> Self:
        self._payload["externalId"] = external_id
        return self

    def add_customer_id(self, customer_id: Any) -> Self:
        self._payload["customerId"] = customer_id
        return self

    def create(self) -> dict[str, Any]:
        return dict(self._payload)


class EventPayload(BasePayloadBuilder):
    def __init__(self) -> None:
        self._payload: dict[str, Any] = {}

    @classmethod
    def builder(cls) -> Self:
        return cls()

    def add_event_id(self, event_id: Any) -> Self:
        self._payload["eventId"] = event_id
        return self

    def add_type(self, event_type: Any) -> Self:
        self._payload["type"] = event_type
        return self

    def add_duration_sec(self, duration_sec: Any) -> Self:
        self._payload["durationSec"] = duration_sec
        return self

    def create(self) -> dict[str, Any]:
        return dict(self._payload)
