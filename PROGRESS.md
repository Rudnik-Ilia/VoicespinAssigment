# PROGRESS

- [x] 0. Skeleton: `requirements.txt`, `pytest.ini` (markers mock/live), folders `tests/ mock/ answers/`
- [x] 2a. `answers/task2a_issues.txt` — ≥ 4 problems in legacy test
- [x] 2b. `core/`, `business/`, root `conftest.py`, `tests/test_calls/` — happy path + polling + timeouts
- [x] 2c. `tests/test_negative/` — 409, 400 durationSec, 404, duplicate event
- [x] 2d. Mock layer in `mock/` (responses) + `pytest -m mock` green, `pytest -m live` skips without BASE_URL
- [x] 1. `answers/task1_test_plan.txt`
- [x] 3. `answers/task3.sql`, `task3_sql.txt`, `task3_check.py` verified on sqlite
- [x] 4. `answers/task4_bug.txt`
- [x] 6. `answers/task6_ci.txt` + CI workflow file
- [x] 5. (HUMAN) `answers/task5_ai.txt` — agent creates headings only
- [x] 7. Review against SPEC (reviewer subagent), fix gaps
- [x] 8. `README.md`: run instructions, assumptions, limitations, mocked vs real service
- [x] 9. Move all test code into automation/: core/, business/, mock/, tests/, conftest.py, pytest.ini, requirements.txt. Root keeps only answers/, docs/, .claude/, .github/ and md files.

## Log
- task0: skeleton (requirements, pytest.ini with strict mock/live markers, tests/ mock/ answers/); mock lib = `responses`. No open issues.
- task2a: 10 legacy-test issues ranked by risk (table: problem/impact/fix); covers all SPEC-expected items. No open issues.
- task2a: rewritten as plain text `answers/task2a_issues.txt` (Problem / What is wrong / Why it matters / How to fix); .md removed. No open issues.
- task2b: core/ (ABC contracts, HttpClient+polling2, Validator) + business/ (CallsClient, fluent payloads) + root conftest per TEST_GUIDELINES (overrides SPEC flat layout); 2 smoke tests in tests/test_calls/; verified vs scratch responses fake (pass, poll timeout, non-JSON) and skip without BASE_URL. Open: mock-mode wiring is task 2d.
- task2c: tests/test_negative/ — 409 duplicate externalId, 400 durationSec (0, -1), 404 unknown call, duplicate eventId → 200 duplicate=true; added CallsClient.validate_duplicate + folder conftest (call_payload, created_call_id). Verified vs scratch fake (pass) and a broken fake (each test fails with clear message). Open: exactly-once storage not observable via API (real service / SQL only); mock wiring is 2d.
- task2d: mock/calls_api.py — stateful `responses` fake (400/409/404, duplicate event → 200, COMPLETED 0.5s after event via monotonic clock); calls_client fixture parametrized mock/live with per-param markers (module pytestmark keeps smoke/negative only). `-m mock` 7 passed offline, `-m live` 7 skipped; slow-mock check fails with clear poll message. Open: README "Mocked vs requires real service" is task 8.
- task1: 5 scenarios (lifecycle+async High, 400 Medium, 409 High, idempotency High, 404 Low) + Top 3 for CI + assumptions. Open: event to unknown call → 404 is an assumption (not in contract), to list in README.
- task3: task3.sql (schema+sample data, Q1 GROUP BY/HAVING, Q2 NOT EXISTS), task3_check.py verified on in-memory sqlite (Q1 (101, ev-7, 2), Q2 102; fails non-zero on mismatch), task3_sql.txt with fault causes per query. Open: schema intentionally lacks UNIQUE(call_id, event_id) to reproduce sample duplicates.
- task4: task4_bug.txt — Facts vs Hypotheses (H1 at-least-once + non-idempotent consumer, H2 no UNIQUE, H3 check-then-insert race), repro via publisher ack-timeout fault injection + SQL Q1, Jira bug. Open: ev-7→call 101 link is inferred (logs lack call_id); storage check needs real env.
- task6: .github/workflows/tests.yml (every PR; mock job offline gate + JUnit artifact; live job on staging env only when vars.BASE_URL set, no fork PRs) + task6_ci.txt (pipeline, Locust 100 users create→event→poll, thresholds). Open: API_TOKEN secret is an assumption (auth not in contract, client doesn't send it); load test not implemented, plan only.
- task5: answers/task5_ai.txt content provided by the human verbatim (agent only placed the file). No open issues.
- task7: reviewer pass (all DoD met; mock 7→9 passed, live skips, task3_check OK). Fixed: poll_request resets stale response before polling; added 400 missing externalId/customerId test; task4 '2. Two possible causes' section; task6 BASE_URL must be repo variable for job-level if. Open (human text, not touched): task2a lines 48-59 >150 chars and Problem 12 recommends docstring/allure (contradicts guidelines), Problems 10-11 use wrong method names; task5 'Main AI proposal' is a summary, not verbatim, line 17 is 153 chars. For README: mock-only assumptions (event type, int durationSec, 404 for event to unknown call).
- task8: README (layout, run commands/env vars, "Mocked vs requires real service" table, assumptions, limitations, "AI usage" per human wording). Verified: mock 9 passed, live 9 skipped, task3_check OK. Open: task2a/task5 human-text issues from task7 log left untouched.
- task9: git mv core/ business/ mock/ tests/ conftest.py pytest.ini requirements.txt -> automation/; CI uses working-directory automation (+ pip cache path, artifact paths); README/SPEC/CLAUDE.md/TEST_GUIDELINES/.claude commands updated. Verified: mock 9 passed, live 9 skipped, task3_check OK from root. Open: answers/*.txt mention bare `pytest -m mock` (other tasks, not touched).
- task6 (paths): task6_ci.txt commands/report paths/conftest now under automation/ to match the task 9 workflow; closes task9 open issue.
- fix (fresh-eyes): commit 42add75 removed test_create_call_valid_payload_returns_created; counts now mock 8 passed, live 8 skipped. Commands use `python3` everywhere; README live example uses a copy-safe BASE_URL. Verified: mock 8 passed, live 8 skipped, task3_check OK.
- fix (fresh-eyes): pytest from repo root warns on unknown markers (automation/pytest.ini not loaded). Chose docs only: README Run section says to run pytest from automation/; no root config, to keep the task 9 layout. Warning remains if run from root.
