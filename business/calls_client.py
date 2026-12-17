from typing import Self

import requests

from core.http_client import HttpClient
from core.validation import Validator

CALLS_PATH = "/api/v1/calls"
COMPLETION_SLA_SEC = 3.0
COMPLETION_TIMEOUT_SEC = COMPLETION_SLA_SEC + 2.0
POLL_STEP_SEC = 0.2


class CallsClient(HttpClient, Validator):
    def __init__(self, base_url: str, timeout: float) -> None:
        HttpClient.__init__(self, base_url, timeout)

    def create_call(self, payload: dict) -> Self:
        return self.request("POST", CALLS_PATH, json=payload)

    def get_call(self, call_id: str) -> Self:
        return self.request("GET", f"{CALLS_PATH}/{call_id}")

    def send_event(self, call_id: str, payload: dict) -> Self:
        return self.request("POST", f"{CALLS_PATH}/{call_id}/events", json=payload)

    def wait_for_status(self, call_id: str, status: str, timeout: float = COMPLETION_TIMEOUT_SEC, step: float = POLL_STEP_SEC) -> Self:
        return self.poll_request("GET", f"{CALLS_PATH}/{call_id}", lambda response: _has_status(response, status), timeout, step)

    def validate_call_status(self, expected: str) -> Self:
        self.validate_required_fields("id", "status")
        return self.validate_json_field("status", expected)

    def validate_call_created(self) -> Self:
        self.validate_status_code(201).validate_call_status("CREATED")
        return self.validate_present(self.get_json_field("id"), "field 'id'")

    def validate_duplicate(self) -> Self:
        return self.validate_status_code(200).validate_json_field("duplicate", True)


def _has_status(response: requests.Response, status: str) -> bool:
    if response.status_code != 200:
        return False
    try:
        body = response.json()
    except ValueError:
        return False
    return isinstance(body, dict) and body.get("status") == status
