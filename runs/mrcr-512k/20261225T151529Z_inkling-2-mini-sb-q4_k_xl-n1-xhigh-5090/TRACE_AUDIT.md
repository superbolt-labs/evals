# SuperBolt Trace-Integrity Watchdog Audit: `DISCREDITED_PROCESS_ERROR`

- **Suite:** `mrcr_512k` | **Audited (UTC):** `2026-12-25T16:44:24.946843+00:00`
- **Items Inspected:** `17` | **Discrediting Process Errors:** `1` | **Warnings:** `0` | **Dataset Artifacts:** `0`

| Severity | Code | Item | Finding | Remediation |
|---|---|---|---|---|
| `DISCREDITING` | `TRUNCATED_THINKING` | `row=29 (128k-256k)` | Completion truncated at 32,768 tokens (finish_reason=length, prefix=False, score=0.0%) before completing retrieved needle. | Increase --max-tokens (recommend >=32768 for reasoning models) and rerun. |
