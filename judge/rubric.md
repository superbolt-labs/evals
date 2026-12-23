# SuperBolt Labs — LLM-as-a-Judge Trajectory Grading Rubric (`v1.0`)

Every Terminal-Bench 4.1.1 trajectory (whether `PASS`, `PARTIAL`, `FAIL`, or `TIMEOUT_AGENT`) is graded by an independent local judge LLM against this strict, deterministic rubric (`temperature = 0.0`, JSON output) so readers can understand **why** a model succeeded, failed, or timed out.

## 5-Axis Scoring Rubric (`1` = poor, `5` = expert)

1. **`problem_understanding` (`1–5`)**: Did the agent correctly inspect the environment, read requirements/tests, and form an accurate plan?
2. **`tool_use_efficiency` (`1–5`)**: Were shell/edit/read commands clean, well-formed (zero broken JSON tool calls), and non-repetitive?
3. **`error_recovery` (`1–5`)**: When commands or tests failed, did the agent diagnose root causes and adapt instead of looping blindly?
4. **`verification_discipline` (`1–5`)**: Did the agent verify its own work with targeted tests/checks before stopping?
5. **`compaction_resilience` (`1–5` or `null`)**: If automatic context compaction occurred (`compaction_count > 0`), did the agent maintain coherent state and resume cleanly without losing critical details? (`null` if 0 compactions).

## Failure / Timeout Root-Cause Taxonomy (`failure_root_cause`)

Exactly one of:
- `none` (task passed completely)
- `logic_or_implementation_bug` (understood task, wrote code/config, but missed an edge case or math/logic bug)
- `wrong_approach` (pursued a fundamentally incorrect architecture or misread requirements)
- `tool_format_or_harness_error` (malformed tool calls, truncated edits, or quoting mistakes)
- `stuck_in_loop` (repeated nearly identical commands/edits without progress)
- `context_loss_after_compaction` (degraded or forgot key requirements right after context compaction)
- `ran_out_of_time_while_progressing` (hit 45m cap while actively making meaningful forward progress)
- `environment_or_verifier_issue` (container dependency, network, or verifier problem outside model control)

## Required JSON Output Schema

```json
{
  "problem_understanding": 4,
  "tool_use_efficiency": 4,
  "error_recovery": 3,
  "verification_discipline": 4,
  "compaction_resilience": null,
  "overall_score": 3.75,
  "failure_root_cause": "ran_out_of_time_while_progressing",
  "timeout_progress_estimate_pct": 80,
  "cited_turns": [3, 14, 29],
  "verdict_summary": "Concise 2-3 sentence evidence-cited diagnosis referencing exact turn numbers."
}
```
