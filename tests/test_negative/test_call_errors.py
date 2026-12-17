from __future__ import annotations

from http import HTTPStatus
from typing import Any, Callable

import pytest

from business.calls_client import CallsClient
from business.payloads import EventPayload

pytestmark: list[pytest.MarkDecorator] = [pytest.mark.negative, pytest.mark.mock, pytest.mark.live]


def test_create_call_duplicate_external_id_returns_conflict(calls_client: CallsClient, call_payload: dict[str, Any], created_call_id: str) -> None:
    calls_client.create_call(call_payload).validate_status_code(HTTPStatus.CONFLICT)


@pytest.mark.parametrize("duration_sec", [0, -1], ids=["zero", "negative"])
def test_send_event_non_positive_duration_returns_bad_request(
    calls_client: CallsClient, random_id: Callable[..., str], created_call_id: str, duration_sec: int
) -> None:
    payload = EventPayload.builder().add_event_id(random_id("event")).add_type("CALL_COMPLETED").add_duration_sec(duration_sec).create()
    calls_client.send_event(created_call_id, payload).validate_status_code(HTTPStatus.BAD_REQUEST)


def test_get_call_unknown_id_returns_not_found(calls_client: CallsClient, random_id: Callable[..., str]) -> None:
    calls_client.get_call(random_id("call")).validate_status_code(HTTPStatus.NOT_FOUND)


def test_send_event_same_event_id_twice_returns_duplicate(calls_client: CallsClient, random_id: Callable[..., str], created_call_id: str) -> None:
    payload = EventPayload.builder().add_event_id(random_id("event")).add_type("CALL_COMPLETED").add_duration_sec(65).create()
    calls_client.send_event(created_call_id, payload).validate_status_code(HTTPStatus.ACCEPTED)
    calls_client.send_event(created_call_id, payload).validate_duplicate()
