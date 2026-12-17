# Task 2a — Problems in the legacy test

Legacy test: `test_call_completed` (see SPEC §3, Task 2). Ordered by risk.

| # | Problem | Impact | Fix |
|---|---------|--------|-----|
| 1 | No `CALL_COMPLETED` event sent, yet `COMPLETED` asserted | Logically broken; a pass would be accidental | Send event, assert 202 |
| 2 | Hardcoded id `call-123` | Checks an unrelated call (or 404) | Use `id` from POST response |
| 3 | POST response not checked | Failed create (400/409/5xx) hidden; later error is confusing | Assert 201, `id`, `status == CREATED` |
| 4 | Static `externalId = "ext-1001"` | 409 on rerun or parallel run | `uuid4` per test |
| 5 | `time.sleep(3)` instead of polling | Always slow; flaky above 3 s; zero margin over the SLA | Poll with interval + deadline |
| 6 | Hardcoded `http://localhost:8000` | Cannot target CI/staging or mock | `BASE_URL` from env |
| 7 | No request `timeout` | Hung service blocks the whole run | Explicit `timeout=` per request |
| 8 | `response.json()["status"]` unguarded | `JSONDecodeError`/`KeyError` instead of a clear failure | Check status code, JSON, fields |
| 9 | No fixtures / isolation | Shared state leaks between tests and runs | Unique data, `conftest.py` fixtures |
| 10 | Create + async completion in one opaque block | Failure does not say which step broke | Step-wise asserts with messages |

## Assumption
- The API has no delete endpoint (SPEC §1), so cleanup = isolation via unique data, not deleting records.
