# QA Automation Home Assignment — Call Management API

API tests for the call-center service (create call → completion event → async `COMPLETED`), plus written answers.
There is no backend server in this repo. Tests run offline against an HTTP mock, or against a real service when `BASE_URL` is set.

## Layout

| Path | Content |
|---|---|
| `automation/` | All test code; run `pytest` from here (holds `pytest.ini`, `conftest.py`, `requirements.txt`) |
| `automation/core/` | Generic HTTP client (request timeout, polling via `polling2`, clear failure messages) and response validator |
| `automation/business/` | `CallsClient` (domain calls and checks) and payload builders |
| `automation/conftest.py` | `calls_client` fixture parametrized `mock` / `live`, `uuid4` test data |
| `automation/tests/test_calls/` | Happy path: create call, send event, poll until `COMPLETED` |
| `automation/tests/test_negative/` | 409 duplicate `externalId`, 400 missing field, 400 `durationSec` 0 / -1, 404 unknown call, duplicate `eventId` |
| `automation/mock/calls_api.py` | Stateful fake of the API built on `responses` |
| `answers/` | Tasks 1, 2a, 3, 4, 5, 6 |
| `.github/workflows/tests.yml` | CI: offline mock gate on every PR, live stage on staging |

## Run

Requires Python 3.11+. Tests run from `automation/`; the SQL check runs from the repo root.
Run `pytest` only from `automation/`: its `pytest.ini` registers the markers and sets `--strict-markers`.
Run from the repo root, pytest does not load that file and shows `PytestUnknownMarkWarning`.

```bash
python3 -m venv .venv                            # once, from the repo root
source .venv/bin/activate                        # Windows: .venv\Scripts\activate
cd automation
pip install -r requirements.txt
pytest -m mock -v                                # offline, no network
BASE_URL=https://your-service pytest -m live -v  # real service
pytest -m live -v                                # without BASE_URL: all tests skipped, not failed
cd ..
python3 answers/task3_check.py                   # runs Task 3 SQL on in-memory sqlite, exits non-zero on mismatch
```

Environment variables:
- `BASE_URL` — real service root. Used only by `live` tests. No default.
- `REQUEST_TIMEOUT_SEC` — per-request timeout, default `5`.

Every test runs once per mode (`[mock]` and `[live]`), so the same test code is the spec for both.
Status polling: step 0.2 s, timeout 5 s (3 s contract SLA + 2 s margin). On timeout the test fails with the last response.

## Mocked vs requires real service

The mock checks the **HTTP contract and the test logic**. It cannot prove any property of the real system behind the API.

| Behavior | Mock (`-m mock`) | Real service only (`-m live` or other tooling) |
|---|---|---|
| 201 / 400 / 404 / 409 responses and bodies | Simulated by the fake | Real validation and error handling |
| Duplicate `eventId` → 200 `{"duplicate": true}` | Simulated (in-memory set) | Real dedup in API and consumer |
| Async `COMPLETED` | Fixed 0.5 s delay, so it only proves the polling code works | Real latency through the queue and consumer, the 3 s SLA |
| Event stored exactly once | Not provable through the API | Needs DB access: Q1 from `answers/task3.sql` must return 0 rows |
| MQ redelivery / publisher retry (Task 4 bug) | Not simulated | Fault injection on staging (see `answers/task4_bug.txt`) |
| Concurrency, races, load | Not covered | Load test plan in `answers/task6_ci.txt` |

## Assumptions

Facts come from the contract in `SPEC.md`. The items below are my assumptions where the contract is silent; the mock implements them,
so they must be confirmed before trusting a green mock run as evidence.

- Event to an unknown call id returns 404 (contract defines 404 only for `GET`).
- Missing or empty `externalId` / `customerId` returns 400; empty string counts as missing.
- Only `type == "CALL_COMPLETED"` is accepted; other types return 400.
- `durationSec` must be a positive integer; floats, strings and booleans return 400.
- Validation runs before the duplicate check, so an invalid repeated event returns 400, not 200 duplicate.
- Duplicate event response is checked only on `duplicate == true`; the rest of the body is unspecified.
- `202` response body for an event is not asserted (contract does not define it).
- Tests create data with unique `uuid4` ids and do not delete it: the API has no delete endpoint. On a shared staging this leaves test data behind.
- CI `API_TOKEN` secret is a placeholder; auth is not part of the contract and the client does not send it.

## Limitations

- No test proves exactly-once storage; it needs DB access or an admin API, which the contract does not provide.
- Load testing is a plan only (`answers/task6_ci.txt`), no Locust script is included.
- The live mode has never been run against a real service; it is verified only to skip cleanly without `BASE_URL`.
- Mock timing is deterministic, so flaky behavior caused by real latency cannot appear in `-m mock`.

## AI usage

Claude Code was used as a coding assistant for the framework and drafts.
The Task 5 prompt, the choice of AI tool and the critique of its answer (`answers/task5_ai.txt`) were done by me.
