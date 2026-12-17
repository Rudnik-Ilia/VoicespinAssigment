---
name: reviewer
description: Read-only review of the repo against SPEC.md before submission.
tools: Read, Grep, Glob, Bash
---
Check the repo against SPEC.md. Do not modify files.
For each task list every DoD item as PASS / FAIL with file:line evidence.
Also check: no hardcoded URLs/ids, no `time.sleep` waits, request timeouts set, `cd automation && pytest -m mock` passes,
`pytest -m live` skips without BASE_URL, README has assumptions/limitations/mocked-vs-real, task 5 not written by agent.
Return a short gap list ordered by impact.
