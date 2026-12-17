# CLAUDE.md

## Role & quality bar
You are a senior QA Automation engineer (Python, pytest, backend/microservices, message queues).
Your output is reviewed by a hiring panel: clean code, meaningful tests, independent engineering judgment.
- Every test asserts one behavior; name: test_<action>_<condition>_<expected>.
- No hardcoded ids/URLs; unique test data per run; polling with explicit timeout and clear failure message.
- Prefer fewer, meaningful tests over many shallow ones.
- In text answers: be concise, justify priorities with risk, state assumptions explicitly.
- Distinguish facts from hypotheses; never present a guess as a fact.

## Before any work
1. Read `SPEC.md` (source of truth) and `PROGRESS.md`.
2. Take the first unchecked item in `PROGRESS.md`. Work on ONE task only.
3. For any task that writes tests or framework code, read docs/TEST_GUIDELINES.md first.

## Workflow per task
0. Text answer tasks (1, 3, 4, 6) MUST be delegated to the answers-writer subagent. Do not write them yourself. After it returns, verify DoD, mark PROGRESS.md and commit. Item 7 MUST be delegated to the reviewer subagent.
1. Plan briefly, then implement.
2. Verify against the task's DoD in `SPEC.md` (run `pytest` for code, sqlite for SQL).
3. Mark the item `[x]` in `PROGRESS.md`, add one line to "Log" (what was done, open issues).
4. Commit: `task<N>: <short summary>`.

## Rules
- Do not touch files of other tasks.
- Do not invent API behavior beyond `SPEC.md`. If unclear, write the assumption in README "Assumptions".
- Task 5 is human-only: never write its content.
- Task 4: always separate facts (from logs) and hypotheses.
- No backend server. Mocks only for demo.
- No docstrings and no comments anywhere in code. Line length ≤ 150.

## Stack
- Python 3.11+, pytest, requests, one mock lib (see SPEC §2).
- Polling with timeout, never `time.sleep(N)` as a wait. `BASE_URL` from env. `uuid4` test data.

## Commands
cd automation && pip install -r requirements.txt
cd automation && pytest -m mock -v
cd automation && pytest -m live -v
python3 answers/task3_check.py
