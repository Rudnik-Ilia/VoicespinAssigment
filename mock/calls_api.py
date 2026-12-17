from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass, field
from http import HTTPStatus
from types import TracebackType
from typing import Any, Self
from uuid import uuid4

import requests
import responses

MOCK_BASE_URL: str = "http://calls-api.mock"
COMPLETION_DELAY_SEC: float = 0.5
CALL_EVENT_TYPES: frozenset[str] = frozenset({"CALL_COMPLETED"})

Reply = tuple[int, dict[str, str], str]


@dataclass
class _Call:
    id: str
    external_id: str
    customer_id: str
    status: str = "CREATED"
    completes_at: float | None = None
    event_ids: set[str] = field(default_factory=set)

    def current_status(self) -> str:
        if self.completes_at is not None and time.monotonic() >= self.completes_at:
            self.status = "COMPLETED"
        return self.status


class CallsApiMock:
    def __init__(self, base_url: str = MOCK_BASE_URL, completion_delay_sec: float = COMPLETION_DELAY_SEC) -> None:
        self.base_url = base_url.rstrip("/")
        self.completion_delay_sec = completion_delay_sec
        self.calls: dict[str, _Call] = {}
        self.stored_events: list[tuple[str, str]] = []
        self._mock = responses.RequestsMock(assert_all_requests_are_fired=False)

    def __enter__(self) -> Self:
        calls_url = f"{self.base_url}/api/v1/calls"
        self._mock.add_callback(responses.POST, calls_url, callback=self._create_call)
        self._mock.add_callback(responses.GET, re.compile(rf"{re.escape(calls_url)}/([^/]+)$"), callback=self._get_call)
        self._mock.add_callback(responses.POST, re.compile(rf"{re.escape(calls_url)}/([^/]+)/events$"), callback=self._post_event)
        self._mock.start()
        return self

    def __exit__(self, exc_type: type[BaseException] | None, exc: BaseException | None, tb: TracebackType | None) -> None:
        self._mock.stop()
        self._mock.reset()

    def _create_call(self, request: requests.PreparedRequest) -> Reply:
        body = _json_body(request)
        external_id, customer_id = body.get("externalId"), body.get("customerId")
        if not _non_empty_str(external_id) or not _non_empty_str(customer_id):
            return _reply(HTTPStatus.BAD_REQUEST, {"error": "externalId and customerId are required"})
        if any(call.external_id == external_id for call in self.calls.values()):
            return _reply(HTTPStatus.CONFLICT, {"error": f"externalId {external_id} already exists"})
        call = _Call(id=f"call-{uuid4()}", external_id=external_id, customer_id=customer_id)
        self.calls[call.id] = call
        return _reply(HTTPStatus.CREATED, {"id": call.id, "status": call.status})

    def _get_call(self, request: requests.PreparedRequest) -> Reply:
        call = self.calls.get(_call_id(request))
        if call is None:
            return _reply(HTTPStatus.NOT_FOUND, {"error": "call not found"})
        return _reply(HTTPStatus.OK, {"id": call.id, "status": call.current_status()})

    def _post_event(self, request: requests.PreparedRequest) -> Reply:
        call = self.calls.get(_call_id(request))
        if call is None:
            return _reply(HTTPStatus.NOT_FOUND, {"error": "call not found"})
        body = _json_body(request)
        event_id, event_type, duration = body.get("eventId"), body.get("type"), body.get("durationSec")
        if not _non_empty_str(event_id) or event_type not in CALL_EVENT_TYPES:
            return _reply(HTTPStatus.BAD_REQUEST, {"error": "eventId and a supported type are required"})
        if not isinstance(duration, int) or isinstance(duration, bool) or duration <= 0:
            return _reply(HTTPStatus.BAD_REQUEST, {"error": "durationSec must be a positive integer"})
        if event_id in call.event_ids:
            return _reply(HTTPStatus.OK, {"duplicate": True})
        call.event_ids.add(event_id)
        self.stored_events.append((call.id, event_id))
        call.completes_at = time.monotonic() + self.completion_delay_sec
        return _reply(HTTPStatus.ACCEPTED, {})


def _reply(status: HTTPStatus, body: dict[str, Any]) -> Reply:
    return status.value, {"Content-Type": "application/json"}, json.dumps(body)


def _json_body(request: requests.PreparedRequest) -> dict[str, Any]:
    try:
        body = json.loads(request.body or b"{}")
    except ValueError:
        return {}
    return body if isinstance(body, dict) else {}


def _call_id(request: requests.PreparedRequest) -> str:
    return (request.path_url or "").split("?")[0].split("/")[4]


def _non_empty_str(value: Any) -> bool:
    return isinstance(value, str) and value != ""
