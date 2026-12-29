# SuperBolt Trace-Integrity Watchdog Audit: `DISCREDITED_PROCESS_ERROR`

- **Suite:** `tb41` | **Audited (UTC):** `2026-12-29T18:25:21.101642+00:00`
- **Items Inspected:** `3` | **Discrediting Process Errors:** `1` | **Warnings:** `0` | **Dataset Artifacts:** `0`

| Severity | Code | Item | Finding | Remediation |
|---|---|---|---|---|
| `DISCREDITING` | `EXCESS_TIMEOUTS` | `run` | Agent/verifier timeout rate 33.3% (1/3) exceeds 15% integrity limit. | Verify reasoning effort, single-slot -np 1 speed, and wall-clock timeout cap before publishing. |
