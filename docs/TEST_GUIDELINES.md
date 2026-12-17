# Test Guidelines
Rules for writing tests and test framework code. Mandatory for tasks 2b, 2c, 2d.
Keep it simple: this file shows direction and how things work, not implementation details. No extra abstractions beyond this file.

## 1. Main rules
- pytest is the runner.
- Three layers, strict separation: core -> business -> tests. Dependency direction: tests -> business -> core only.
- Contracts first: core defines abstract base classes (abc.ABC + @abstractmethod); business implements them.
- Tests are as short as possible: build payload, call client method, validate. No logic, loops, sleep or raw assert.
- Tests never import requests or polling2 directly.
- No hardcoded URLs or ids. Base URL from env, ids from responses, test data from the random_id fixture.
- Every test has a pytest markers (smoke/negative + mock/live). No steps, no allure.
- No raw status code numbers anywhere: use http.HTTPStatus (e.g. HTTPStatus.CREATED, HTTPStatus.ACCEPTED, HTTPStatus.CONFLICT).
- Full type hints everywhere: every function/method parameter and return value, class attributes and fixtures. Every module starts with
  "from __future__ import annotations"; use typing (Any, Callable, Self, etc.) where needed.

## 2. Project layout
All paths below are relative to automation/; run pytest from there.
conftest.py                      - automation root, next to pytest.ini: shared fixtures for all tests
pytest.ini                       - testpaths, markers (smoke, negative, mock, live), --strict-markers
requirements.txt                 - pytest, requests, polling2, responses
core/__init__.py
core/contracts.py                - abstract base classes (contracts)
core/http_client.py              - HttpClient implementation
core/validation.py               - Validator: all validation logic of the project
business/__init__.py
business/calls_client.py
business/payloads.py
tests/__init__.py
tests/test_calls/__init__.py
tests/test_calls/test_*.py       - positive scenarios (happy path)
tests/test_negative/__init__.py
tests/test_negative/test_*.py    - negative scenarios (task 2c)
mock/                            - responses-based mock (task 2d)

## 3. core/ - generic framework, knows nothing about the calls API
- Contracts (core/contracts.py), abstract classes only, no logic:
  - BaseHttpClient: request(method, path, **kwargs), poll_request(method, path, check, timeout, step, **kwargs).
  - BaseValidator: validate_status_code(expected: HTTPStatus), validate_json_field(path, expected).
  - BasePayloadBuilder: create() -> dict.
- HttpClient(BaseHttpClient) (core/http_client.py):
  - __init__(base_url, timeout): stores base URL, creates requests.Session.
  - request(): sends request with timeout, stores the last response in self.response, returns self.
  - poll_request(): repeats the request via polling2 until check(response) is True or timeout expires.
    Timeout and step are passed by the caller. On timeout fail with the last status code and body.
- Validator(BaseValidator) (core/validation.py): the single place for all validation logic in the project.
  - Response checks: validate_status_code(expected: HTTPStatus), validate_json_field(path, expected), body is JSON, required fields exist.
  - Generic checks usable for any data: equality, presence, type.
  - Clear failure messages with actual value and response body. This is the only place in the project with assert.

## 4. business/ - calls API logic, built on core
- CallsClient(HttpClient, Validator) (business/calls_client.py):
  - __init__(base_url, timeout): initializes both parents.
  - create_call(payload), get_call(call_id), send_event(call_id, payload).
  - wait_for_status(call_id, status, timeout, step): uses poll_request.
  - validate_call_status(expected), validate_duplicate(): built on Validator methods.
  - Methods return self for chaining: calls_client.create_call(payload).validate_status_code(HTTPStatus.CREATED).
- Payload builders (business/payloads.py), implement BasePayloadBuilder, fluent style, create() returns dict JSON:
  - CallPayload.builder().add_external_id(x).add_customer_id(y).create()
  - EventPayload.builder().add_event_id(x).add_type("CALL_COMPLETED").add_duration_sec(65).create()
  - Fields can be omitted (400 tests) or set to invalid values (negative duration).

## 5. Fixtures (automation/conftest.py)
- calls_client: CallsClient with BASE_URL from env.
- random_id: factory, random_id(prefix="ext") -> "ext-<uuid4>"; prefix is configurable.
- Folder-level conftest.py only if a fixture is used by one test folder only.

## 6. Scenarios
- tests/test_calls/: create call -> 201, send CALL_COMPLETED -> 202, wait for COMPLETED -> validate status.
- tests/test_negative/: duplicate externalId -> 409, invalid durationSec -> 400, unknown call -> 404, duplicate eventId -> 200 + duplicate=true.

## 7. Definition of Done
- cd automation && pytest -m mock passes.
- Test files follow section 1 rules; core classes implement contracts from core/contracts.py.
