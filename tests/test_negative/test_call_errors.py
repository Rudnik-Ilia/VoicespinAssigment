import pytest

from business.payloads import EventPayload

pytestmark = [pytest.mark.negative, pytest.mark.mock, pytest.mark.live]


def test_create_call_duplicate_external_id_returns_conflict(calls_client, call_payload, created_call_id):
    calls_client.create_call(call_payload).validate_status_code(409)


@pytest.mark.parametrize("duration_sec", [0, -1], ids=["zero", "negative"])
def test_send_event_non_positive_duration_returns_bad_request(calls_client, random_id, created_call_id, duration_sec):
    payload = EventPayload.builder().add_event_id(random_id("event")).add_type("CALL_COMPLETED").add_duration_sec(duration_sec).create()
    calls_client.send_event(created_call_id, payload).validate_status_code(400)


def test_get_call_unknown_id_returns_not_found(calls_client, random_id):
    calls_client.get_call(random_id("call")).validate_status_code(404)


def test_send_event_same_event_id_twice_returns_duplicate(calls_client, random_id, created_call_id):
    payload = EventPayload.builder().add_event_id(random_id("event")).add_type("CALL_COMPLETED").add_duration_sec(65).create()
    calls_client.send_event(created_call_id, payload).validate_status_code(202)
    calls_client.send_event(created_call_id, payload).validate_duplicate()
