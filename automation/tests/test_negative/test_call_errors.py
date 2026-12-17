from __future__ import annotations

from http import HTTPStatus
from typing import Any, Callable

import pytest

from business.calls_client import CallsClient
from business.payloads import CallPayload, EventPayload

pytestmark: list[pytest.MarkDecorator] = [pytest.mark.negative]


def test_create_call_duplicate_external_id_returns_conflict(calls_client: CallsClient, call_payload: dict[str, Any], created_call_id: str) -> None:
    calls_client.create_call(call_payload).validate_status_code(HTTPStatus.CONFLICT)
    first_call = calls_client.get_call(created_call_id).validate_status_code(HTTPStatus.OK)
    first_call.validate_call_status("CREATED").validate_json_field("id", created_call_id)


@pytest.mark.parametrize(
    "payload_builder",
    [
        lambda make_id: CallPayload.builder().add_customer_id(make_id("customer")).create(),
        lambda make_id: CallPayload.builder().add_external_id(make_id("ext")).create(),
    ],
    ids=["missing_external_id", "missing_customer_id"],
)
def test_create_call_missing_required_field_returns_bad_request(
    calls_client: CallsClient, random_id: Callable[..., str], payload_builder: Callable[[Callable[..., str]], dict[str, Any]]
) -> None:
    calls_client.create_call(payload_builder(random_id)).validate_status_code(HTTPStatus.BAD_REQUEST)


@pytest.mark.parametrize("duration_sec", [0, -1], ids=["zero", "negative"])
def test_send_event_non_positive_duration_returns_bad_request(
    calls_client: CallsClient, random_id: Callable[..., str], created_call_id: str, duration_sec: int
) -> None:
    payload = EventPayload.builder().add_event_id(random_id("event")).add_type("CALL_COMPLETED").add_duration_sec(duration_sec).create()
    calls_client.send_event(created_call_id, payload).validate_status_code(HTTPStatus.BAD_REQUEST)
    calls_client.get_call(created_call_id).validate_status_code(HTTPStatus.OK).validate_call_status("CREATED")


def test_get_call_unknown_id_returns_not_found(calls_client: CallsClient, random_id: Callable[..., str]) -> None:
    calls_client.get_call(random_id("call")).validate_status_code(HTTPStatus.NOT_FOUND)


def test_send_event_same_event_id_twice_returns_duplicate(calls_client: CallsClient, random_id: Callable[..., str], created_call_id: str) -> None:
    payload = EventPayload.builder().add_event_id(random_id("event")).add_type("CALL_COMPLETED").add_duration_sec(65).create()
    calls_client.send_event(created_call_id, payload).validate_status_code(HTTPStatus.ACCEPTED)
    calls_client.send_event(created_call_id, payload).validate_duplicate()
    calls_client.wait_for_status(created_call_id, "COMPLETED").validate_call_status("COMPLETED")
