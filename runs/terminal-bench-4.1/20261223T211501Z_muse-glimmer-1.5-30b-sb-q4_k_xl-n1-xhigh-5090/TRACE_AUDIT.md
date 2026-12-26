# SuperBolt Trace-Integrity Watchdog Audit: `DISCREDITED_PROCESS_ERROR`

- **Suite:** `tb41` | **Audited (UTC):** `2026-12-26T23:38:19.151258+00:00`
- **Items Inspected:** `63` | **Discrediting Process Errors:** `3` | **Warnings:** `0` | **Dataset Artifacts:** `0`

| Severity | Code | Item | Finding | Remediation |
|---|---|---|---|---|
| `DISCREDITING` | `INFRA_ERROR` | `medical-claims-processing` | Infrastructure/container error: RuntimeError: Agent setup failed: Pi MCP adapter pi-mcp-adapter@2.34.0 requires Pi <0.86.0,>=0.84.1; got 0.83.0 | Fix container/harness permission or Docker issue and rerun affected chunk. |
| `DISCREDITING` | `INFRA_ERROR` | `roy-polymorph-cn` | Infrastructure/container error: NonZeroAgentExitCodeError: Command failed (exit 3): set -euo pipefail; curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.2/install.sh / env -u NODE_VERSION bash && export NVM_DIR="$HOME/.nvm" && \. "$NVM_DIR/nvm.sh" // true && command -v | Fix container/harness permission or Docker issue and rerun affected chunk. |
| `DISCREDITING` | `EXCESS_TIMEOUTS` | `run` | Agent/verifier timeout rate 17.5% (11/63) exceeds 15% integrity limit. | Verify reasoning effort, single-slot -np 1 speed, and wall-clock timeout cap before publishing. |
