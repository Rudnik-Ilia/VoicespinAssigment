from __future__ import annotations

from typing import Any, Callable

import pytest

from business.calls_client import CallsClient
from business.payloads import CallPayload


@pytest.fixture
def call_payload(random_id: Callable[..., str]) -> dict[str, Any]:
    return CallPayload.builder().add_external_id(random_id("ext")).add_customer_id(random_id("customer")).create()


@pytest.fixture
def created_call_id(calls_client: CallsClient, call_payload: dict[str, Any]) -> str:
    return calls_client.create_call(call_payload).validate_call_created().get_json_field("id")
