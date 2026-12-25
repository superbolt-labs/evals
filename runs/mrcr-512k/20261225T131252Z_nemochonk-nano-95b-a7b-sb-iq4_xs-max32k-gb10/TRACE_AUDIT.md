# SuperBolt Trace-Integrity Watchdog Audit: `DISCREDITED_PROCESS_ERROR`

- **Suite:** `mrcr_512k` | **Audited (UTC):** `2026-12-25T15:17:45.638635+00:00`
- **Items Inspected:** `17` | **Discrediting Process Errors:** `1` | **Warnings:** `0` | **Dataset Artifacts:** `0`

| Severity | Code | Item | Finding | Remediation |
|---|---|---|---|---|
| `DISCREDITING` | `RUNTIME_HTTP_ERROR` | `row=58 (256k-512k)` | HTTP/runtime error during inference: timed out | Inspect server logs, verify server liveness and HTTP timeout (>=1800s), and rerun. |
