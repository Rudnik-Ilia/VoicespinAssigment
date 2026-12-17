# SPEC — QA Automation Home Assignment

Source: `QA_Automation_Home_Assignment_Candidate.pdf` (Hebrew). This file is the English source of truth. Time budget: 120 min.
Scenario: call-center call management system. Receives calls, updates statuses, processes events from microservices via a Message Queue.

## 1. API contract

### POST /api/v1/calls — create call
Request: `{"externalId": "ext-1001", "customerId": "customer-10"}`
- 201 Created → `{"id": "call-123", "status": "CREATED"}`
- `externalId` must be unique.
- Missing required field → 400.
- Duplicate `externalId` → 409.

### GET /api/v1/calls/{id} — get call
- 200 with call id and status.
- 404 if call does not exist.

### POST /api/v1/calls/{id}/events — call completion event
Request: `{"eventId": "event-777", "type": "CALL_COMPLETED", "durationSec": 65}`
- Valid event → 202 Accepted.
- `durationSec` must be positive, else 400.
- Re-sending same `eventId` → 200 with `{"duplicate": true}`.
- Event must be stored exactly once.
- After valid completion event, call status becomes `COMPLETED` within 3 seconds (async).

### Environment assumption
- No live API. Automation targets a configurable `BASE_URL` (env var).
- HTTP mocks allowed for demo runs. Do NOT build a backend server.
- If mocks are used: document which behaviors are mocked and which tests require a real service.

## 2. Global constraints
- Test design and framework rules: see docs/TEST_GUIDELINES.md (mandatory, overrides defaults).
- Python 3.11+, pytest, `requests` (or `httpx`). Mock: `responses` / `respx` / `pytest-httpserver` — pick one, keep it.
- `BASE_URL` from env, default only for mock mode. No hardcoded hosts or ids.
- Async status check = polling with timeout and interval. Never bare `time.sleep(N)` as a wait.
- Unique test data per run (`uuid4`) for `externalId` / `eventId`.
- Every HTTP call: explicit request timeout; assert status code before parsing JSON.
- Markers: `mock` (runs offline), `live` (needs real service; skipped when `BASE_URL` unset).
- Text answers: plain .txt, English, natural human language, no markdown, no tables. Line length 150 max.

## 3. Tasks

### Task 1 — Test design (10 min)
Input: API contract. Deliverable: `answers/task1_test_plan.txt`.
DoD:
- Exactly 5 scenarios; each: what is tested, expected result, priority (High/Medium/Low).
- Covers: happy path + async status, validation 400, duplicate 409, event idempotency, 404.
- Section "Top 3 for CI first" with 1–2 sentence reason each.

### Task 2 — Automation (45 min)
Input: legacy test below. Deliverables: `answers/task2a_issues.txt`, `automation/` (`core/`, `business/`, `conftest.py`, `tests/`, `mock/`).
```python
import requests
import time

def test_call_completed():
    requests.post("http://localhost:8000/api/v1/calls", json={"externalId": "ext-1001", "customerId": "customer-10"})
    time.sleep(3)
    response = requests.get("http://localhost:8000/api/v1/calls/call-123")
    assert response.status_code == 200
    assert response.json()["status"] == "COMPLETED"
```
2a. Identify ≥ 4 problems/risks. Expected list (min): hardcoded URL; hardcoded id `call-123`; POST response not checked;
completion event never sent (test is logically broken); `sleep` instead of polling; no request timeouts; static `externalId`
→ 409 on rerun; no error handling for non-JSON / bad responses; no cleanup/isolation.
2b. Improved test must:
- Create call and assert 201 + body (`id`, `status == CREATED`).
- Use the returned `id`, no hardcoded id.
- Send completion event, assert 202.
- Poll GET until `COMPLETED` with timeout (≤ 3 s per contract + margin), fail with clear message.
- Handle timeouts and invalid responses (non-2xx, non-JSON, missing fields).
2c. ≥ 2 negative tests (target all 4): duplicate call 409; invalid `durationSec` (0, negative) 400; unknown call 404;
same event twice → 200 `{"duplicate": true}`.
DoD:
- Structure (docs/TEST_GUIDELINES.md) in `automation/`: `core/`, `business/`, `conftest.py`, `tests/test_calls/`, `tests/test_negative/`, `mock/`.
- `cd automation && pytest -m mock` passes offline.
- `cd automation && pytest -m live` skips cleanly when `BASE_URL` unset.
- README section "Mocked vs requires real service" (e.g. exactly-once storage, real async latency, MQ retries → real only).

### Task 3 — SQL & data validation (20 min)
Tables: `calls(id, status, created_at)`, `call_events(id, call_id, event_id, event_type, created_at)`.
Sample `calls`: (101, COMPLETED), (102, COMPLETED), (103, CREATED).
Sample `call_events`: (501, 101, ev-7, CALL_COMPLETED), (502, 101, ev-7, CALL_COMPLETED), (503, 103, ev-9, CALL_STARTED).
Deliverables: `answers/task3.sql`, `answers/task3_sql.txt`, optional `answers/task3_check.py` (sqlite verification).
DoD:
- Q1: duplicate events by `call_id + event_id` (`GROUP BY ... HAVING COUNT(*) > 1`). Expected: (101, ev-7, 2).
- Q2: calls `COMPLETED` without `CALL_COMPLETED` event (`NOT EXISTS` / `LEFT JOIN ... IS NULL`). Expected: 102.
- Both queries executed on sqlite with sample data; output matches expected.
- Short explanation per query: which system faults can produce such rows.

### Task 4 — Log analysis & bug report (20 min)
Logs:
```
10:02:31.010 API POST eventId=ev-7 status=202
10:02:31.020 QUEUE publish ev-7 attempt=1 timeout
10:02:31.320 QUEUE publish ev-7 attempt=2 success
10:02:31.390 CONSUMER ev-7 inserted row=501
10:02:31.402 CONSUMER ev-7 inserted row=502
10:02:32.040 API GET call=101 status=COMPLETED
```
Deliverable: `answers/task4_bug.txt`.
Questions: 1) what is the fault; 2) two possible causes; 3) how to reproduce and test automatically;
4) Jira-style bug: Title, Steps to Reproduce, Expected Result, Actual Result, Evidence.
DoD:
- Explicit split: **Facts (proven by logs)** vs **Hypotheses (need verification)**.
- Facts: one API event ev-7; publish attempt 1 timed out, attempt 2 succeeded; consumer inserted ev-7 twice (rows 501, 502);
  status became COMPLETED. Contract violated: "event stored exactly once".
- Hypotheses: attempt 1 actually delivered despite timeout (at-least-once) + consumer not idempotent;
  no UNIQUE(call_id, event_id) in DB; consumer dedup check-then-insert race.
- Repro: mock/fault-inject publisher timeout after delivery, or publish same message twice; assert one row via SQL Q1.

### Task 5 — Critical AI use (15 min) — HUMAN ONLY
Agent must NOT write the content. Agent may only create `answers/task5_ai.txt` with empty headings:
Prompt / the solution or main proposal received from the AI / 2 assumptions-limitations-problems found / ≥ 1 improvement made.
Topic of the prompt: automated test for duplicate event delivery in an MQ-based system.

### Task 6 — CI/CD & performance (10 min)
Deliverables: `answers/task6_ci.txt`, `.github/workflows/tests.yml` (or `.gitlab-ci.yml`).
DoD:
- Run on every PR; test environment config (`BASE_URL`, secrets, mock vs live stage); report (JUnit XML / HTML artifact).
- Load test 100 concurrent users: tool (Locust/k6), scenario (create → event → poll), ramp-up, duration.
- Metrics: p95/p99 latency, throughput, error rate, time to COMPLETED, duplicate rows, queue lag, resource usage.

### Task 9 — Repository layout
Move all test code into `automation/`:
```
automation/
  core/  business/  mock/  tests/
  conftest.py  pytest.ini  requirements.txt
answers/  docs/  .claude/  .github/  *.md
```
Root keeps only `answers/`, `docs/`, `.claude/`, `.github/` and md files.
DoD:
- `cd automation && pytest -m mock` passes; `pytest -m live` skips without `BASE_URL`.
- `python3 answers/task3_check.py` passes from root.
- CI workflow runs tests from `automation/`.
- README, SPEC, CLAUDE.md and docs/TEST_GUIDELINES.md paths and commands updated.

## 4. Submission (from PDF)
ZIP or Git repo with: automation code; short README (run instructions, assumptions, limitations);
answers to tasks 1, 3, 4, 6; AI usage record for task 5.
Grading focus: clean code, meaningful tests, independent thinking — not line count.
