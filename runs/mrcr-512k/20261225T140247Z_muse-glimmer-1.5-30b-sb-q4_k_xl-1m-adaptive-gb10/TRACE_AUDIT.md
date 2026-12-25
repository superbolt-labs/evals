# SuperBolt Trace-Integrity Watchdog Audit: `DISCREDITED_PROCESS_ERROR`

- **Suite:** `mrcr_512k` | **Audited (UTC):** `2026-12-25T19:16:41.957399+00:00`
- **Items Inspected:** `16` | **Discrediting Process Errors:** `4` | **Warnings:** `0` | **Dataset Artifacts:** `0`

| Severity | Code | Item | Finding | Remediation |
|---|---|---|---|---|
| `DISCREDITING` | `RUNTIME_HTTP_ERROR` | `row=73 (128k-256k)` | HTTP/runtime error during inference: timed out | Inspect server logs, verify server liveness and HTTP timeout (>=1800s), and rerun. |
| `DISCREDITING` | `RUNTIME_HTTP_ERROR` | `row=90 (256k-512k)` | HTTP/runtime error during inference: timed out | Inspect server logs, verify server liveness and HTTP timeout (>=1800s), and rerun. |
| `DISCREDITING` | `RUNTIME_HTTP_ERROR` | `row=260 (256k-512k)` | HTTP/runtime error during inference: timed out | Inspect server logs, verify server liveness and HTTP timeout (>=1800s), and rerun. |
| `DISCREDITING` | `RUNTIME_HTTP_ERROR` | `row=214 (256k-512k)` | HTTP/runtime error during inference: timed out | Inspect server logs, verify server liveness and HTTP timeout (>=1800s), and rerun. |
