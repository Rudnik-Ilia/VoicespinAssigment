import pytest

from business.payloads import CallPayload


@pytest.fixture
def call_payload(random_id) -> dict:
    return CallPayload.builder().add_external_id(random_id("ext")).add_customer_id(random_id("customer")).create()


@pytest.fixture
def created_call_id(calls_client, call_payload) -> str:
    return calls_client.create_call(call_payload).validate_call_created().get_json_field("id")
