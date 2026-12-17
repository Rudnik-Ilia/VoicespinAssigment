---
description: Run mock tests and live-skip check, report failures only
---
Run:
cd automation && pytest -m mock -q
cd automation && pytest -m live -q
Report only failures with the failing assertion and file:line. If all pass, say "green".
