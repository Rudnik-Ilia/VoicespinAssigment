from __future__ import annotations

from http import HTTPStatus
from typing import Callable

import pytest

from business.calls_client import CallsClient
from business.payloads import CallPayload, EventPayload

pytestmark: list[pytest.MarkDecorator] = [pytest.mark.smoke, pytest.mark.mock, pytest.mark.live]


def test_create_call_valid_payload_returns_created(calls_client: CallsClient, random_id: Callable[..., str]) -> None:
    payload = CallPayload.builder().add_external_id(random_id("ext")).add_customer_id(random_id("customer")).create()
    calls_client.create_call(payload).validate_call_created()


def test_send_completion_event_valid_call_status_becomes_completed(calls_client: CallsClient, random_id: Callable[..., str]) -> None:
    call_payload = CallPayload.builder().add_external_id(random_id("ext")).add_customer_id(random_id("customer")).create()
    call_id = calls_client.create_call(call_payload).validate_call_created().get_json_field("id")
    event_payload = EventPayload.builder().add_event_id(random_id("event")).add_type("CALL_COMPLETED").add_duration_sec(65).create()
    calls_client.send_event(call_id, event_payload).validate_status_code(HTTPStatus.ACCEPTED)
    calls_client.wait_for_status(call_id, "COMPLETED").validate_call_status("COMPLETED")
