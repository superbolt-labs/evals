#!/usr/bin/env python3
"""Deep Timeout-vs-Failure Forensics, Secret Sanitizer & Open-Source Trajectory Exporter
for SuperBolt Labs Terminal-Bench 4.1.1 runs.

Distinguishes strictly between:
  - PASS             (reward == 1.0)
  - PARTIAL          (0 < reward < 1.0)
  - FAIL             (agent completed normally, verifier reward == 0.0)
  - TIMEOUT_AGENT    (agent hit wall-clock cap; records exact elapsed sec, turn #, last tool call, peak ctx, compactions)
  - TIMEOUT_VERIFIER (verifier timed out)
  - INFRA_ERROR      (container/setup/network failure)

Exports sanitized per-task trajectories (`trajectory.json`, readable `trajectory.md`, `verifier.txt`, `forensics.json`)
plus aggregate `summary.json` and `REPORT.md` ready to publish openly to superbolt-labs/evals.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
from pathlib import Path
from typing import Any

# Sanitize potential tokens, private IPs, and host home paths before open-source publication
_SECRET_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"hf_[A-Za-z0-9]{20,}"), "[REDACTED_HF_TOKEN]"),
    (re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"), "[REDACTED_GH_TOKEN]"),
    (re.compile(r"sk-[A-Za-z0-9_-]{20,}"), "[REDACTED_API_KEY]"),
    (re.compile(r"Bearer\s+[A-Za-z0-9._-]{16,}"), "Bearer [REDACTED_KEY]"),
    (re.compile(r"/home/[a-zA-Z0-9._-]+/"), "/home/<user>/"),
    (re.compile(r"\b192\.168\.\d+\.\d+\b"), "<local-lan-ip>"),
]


def sanitize_text(text: str) -> str:
    out = text
    for pat, repl in _SECRET_PATTERNS:
        out = pat.sub(repl, out)
    return out


def sanitize_obj(obj: Any) -> Any:
    if isinstance(obj, str):
        return sanitize_text(obj)
    if isinstance(obj, list):
        return [sanitize_obj(x) for x in obj]
    if isinstance(obj, dict):
        return {k: sanitize_obj(v) for k, v in obj.items()}
    return obj


def read_json(path: Path) -> Any:
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return None


def parse_iso_seconds(start_iso: str | None, end_iso: str | None) -> float | None:
    if not start_iso or not end_iso:
        return None
    try:
        t0 = dt.datetime.fromisoformat(start_iso.replace("Z", "+00:00"))
        t1 = dt.datetime.fromisoformat(end_iso.replace("Z", "+00:00"))
        return max(0.0, (t1 - t0).total_seconds())
    except Exception:
        return None


def extract_reward(result: dict[str, Any]) -> float | None:
    vr = result.get("verifier_result")
    if not isinstance(vr, dict):
        return None
    rewards = vr.get("rewards")
    if not isinstance(rewards, dict) or not rewards:
        return None
    if "reward" in rewards and rewards["reward"] is not None:
        return float(rewards["reward"])
    first = next(iter(rewards.values()))
    return float(first) if first is not None else None


def classify_trial(result: dict[str, Any], reward: float | None) -> tuple[str, str]:
    exc = result.get("exception_info")
    if isinstance(exc, dict) and exc:
        et = str(exc.get("exception_type") or "")
        em = str(exc.get("exception_message") or "")
        low = (et + " " + em).lower()
        if "timeout" in low:
            if "verifier" in low:
                return "TIMEOUT_VERIFIER", f"{et}: {em[:220]}"
            return "TIMEOUT_AGENT", f"{et}: {em[:220]}"
        return "INFRA_ERROR", f"{et}: {em[:220]}"
    if reward is None:
        return "INFRA_ERROR", "Missing verifier reward"
    if reward >= 1.0 - 1e-9:
        return "PASS", "All verifier checks passed (reward=1.0)"
    if reward > 0.0:
        return "PARTIAL", f"Partial credit (reward={reward:.3f})"
    return "FAIL", "Agent completed; verifier returned reward=0.0"


def inspect_trajectory(trial_dir: Path) -> tuple[dict[str, Any] | None, dict[str, Any]]:
    agent_dir = trial_dir / "agent"
    traj_path = agent_dir / "trajectory.json"
    if not traj_path.is_file() and agent_dir.is_dir():
        cands = sorted(agent_dir.glob("trajectory*.json"))
        if cands:
            traj_path = cands[0]
    traj = read_json(traj_path)

    steps = (traj.get("steps") or []) if isinstance(traj, dict) else []
    agent_steps = [s for s in steps if isinstance(s, dict) and s.get("source") == "agent"]

    # Extract tool calls, peak context tokens, compaction timestamps, API errors, and last active action
    tool_calls: list[dict[str, Any]] = []
    peak_prompt_tokens = 0
    total_completion_tokens = 0
    api_error_count = 0
    for idx, st in enumerate(agent_steps, start=1):
        m = st.get("metrics") or {}
        pt = int(m.get("prompt_tokens") or 0)
        ct = int(m.get("completion_tokens") or 0)
        if pt > peak_prompt_tokens:
            peak_prompt_tokens = pt
        total_completion_tokens += ct
        ex = st.get("extra") or {}
        if str(ex.get("stop_reason") or "").lower() == "error":
            api_error_count += 1
        for tc in st.get("tool_calls") or []:
            if isinstance(tc, dict):
                fn = str(tc.get("function_name") or tc.get("name") or "tool")
                args = tc.get("arguments")
                arg_preview = json.dumps(args)[:180] if isinstance(args, (dict, list)) else str(args or "")[:180]
                tool_calls.append({"turn": idx, "tool": fn, "args_preview": arg_preview})

    terminal_api_error = False
    terminal_api_error_msg = ""
    if agent_steps and str((agent_steps[-1].get("extra") or {}).get("stop_reason") or "").lower() == "error":
        terminal_api_error = True
    pi_txt_path = agent_dir / "pi.txt"
    if pi_txt_path.is_file():
        for raw_line in pi_txt_path.read_text(encoding="utf-8", errors="replace").splitlines()[-80:]:
            if '"auto_retry_end"' in raw_line and '"success":false' in raw_line:
                terminal_api_error = True
                try:
                    ev = json.loads(raw_line)
                    terminal_api_error_msg = str(ev.get("finalError") or "auto_retry_end failed")
                except Exception:
                    terminal_api_error_msg = "auto_retry_end failed"

    # Inspect Pi session JSONL for exact compaction events (turn & tokens before/after)
    compactions: list[dict[str, Any]] = []
    pi_sessions = agent_dir / "pi" / "sessions"
    if pi_sessions.is_dir():
        for jf in sorted(pi_sessions.glob("*.jsonl")):
            for line in jf.read_text(encoding="utf-8", errors="replace").splitlines():
                if '"compaction"' not in line:
                    continue
                try:
                    ev = json.loads(line)
                    if ev.get("type") == "compaction":
                        compactions.append({
                            "timestamp": ev.get("timestamp"),
                            "tokens_before": ev.get("tokensBefore"),
                            "summary_chars": len(str(ev.get("summary") or "")),
                        })
                except Exception:
                    continue

    # Detect potential loop in last 6 tool calls
    loop_detected = False
    if len(tool_calls) >= 6:
        last6 = [(c["tool"], c["args_preview"][:80]) for c in tool_calls[-6:]]
        if len(set(last6)) <= 2:
            loop_detected = True

    last_tool = tool_calls[-1] if tool_calls else None
    last_msg = ""
    if agent_steps:
        last_msg = str(agent_steps[-1].get("message") or "")[:300].strip()

    meta = {
        "total_steps": len(steps),
        "agent_turns": len(agent_steps),
        "tool_call_count": len(tool_calls),
        "peak_context_tokens": peak_prompt_tokens,
        "total_completion_tokens": total_completion_tokens,
        "compaction_count": len(compactions),
        "compactions": compactions,
        "loop_detected_at_end": loop_detected,
        "api_error_count": api_error_count,
        "terminal_api_error": terminal_api_error,
        "terminal_api_error_msg": terminal_api_error_msg,
        "last_tool_call": last_tool,
        "last_assistant_excerpt": last_msg,
    }
    return traj, meta


def render_trajectory_markdown(task_name: str, forensics: dict[str, Any], traj: dict[str, Any] | None) -> str:
    lines = [
        f"# Trajectory — `{task_name}`",
        "",
        f"- **Status:** `{forensics['status']}` (`reward={forensics['reward']}`)",
        f"- **Elapsed:** `{forensics['agent_elapsed_sec']}` s (cap: `{forensics['timeout_cap_sec']}` s)",
        f"- **Agent Turns / Tool Calls:** `{forensics['agent_turns']}` turns / `{forensics['tool_call_count']}` tool calls",
        f"- **Peak Context / Compactions:** `{forensics['peak_context_tokens']:,}` tokens / `{forensics['compaction_count']}` compactions",
    ]
    if forensics["status"] == "TIMEOUT_AGENT":
        lt = forensics.get("last_tool_call") or {}
        lines.append(
            f"- **Timeout Point:** Stopped at turn `{forensics['agent_turns']}` after `{forensics['agent_elapsed_sec']}s` "
            f"(last tool: `{lt.get('tool', 'none')}` — `{lt.get('args_preview', '')[:120]}`; "
            f"loop_detected=`{forensics['loop_detected_at_end']}`)"
        )
    lines.append("")

    if not isinstance(traj, dict):
        lines.append("_No ATIF trajectory.json was emitted for this trial._")
        return "\n".join(lines) + "\n"

    for i, step in enumerate(traj.get("steps") or [], start=1):
        if not isinstance(step, dict):
            continue
        src = step.get("source", "unknown")
        lines.append(f"## Step {i} (`{src}`)")
        msg = sanitize_text(str(step.get("message") or "").strip())
        if msg:
            lines.append(msg[:2500])
        for tc in step.get("tool_calls") or []:
            if isinstance(tc, dict):
                fn = tc.get("function_name") or tc.get("name") or "tool"
                args = sanitize_text(json.dumps(tc.get("arguments"), indent=2)[:1500])
                lines.append(f"\n**Tool Call:** `{fn}`\n```json\n{args}\n```")
        obs = step.get("observation")
        if isinstance(obs, dict):
            for res in obs.get("results") or []:
                if isinstance(res, dict) and res.get("content"):
                    c = sanitize_text(str(res["content"]).strip())[:1500]
                    lines.append(f"\n**Observation:**\n```text\n{c}\n```")
        lines.append("")
    return "\n".join(lines) + "\n"


def discover_trials(raw_jobs_dir: Path) -> list[Path]:
    trials: list[Path] = []
    if not raw_jobs_dir.is_dir():
        return trials
    for p in sorted(raw_jobs_dir.rglob("result.json")):
        # Harbor trial result.json has `task_name` and sits in `<job>/<trial>/result.json`
        d = read_json(p)
        if isinstance(d, dict) and d.get("task_name"):
            trials.append(p.parent)
    return trials


def main() -> None:
    ap = argparse.ArgumentParser(description="Analyze TB 4.1.1 timeouts/failures and export open-source trajectories.")
    ap.add_argument("--run-dir", required=True, help="Path to runs/terminal-bench-4.1/<run-id>")
    args = ap.parse_args()

    run_dir = Path(args.run_dir).resolve()
    manifest = read_json(run_dir / "manifest.json")
    if not isinstance(manifest, dict):
        raise SystemExit(f"Missing manifest.json in {run_dir}")

    raw_jobs_dir = Path(manifest["raw_jobs_dir"])
    timeout_cap = float(manifest.get("timeouts", {}).get("agent_timeout_sec", 28800.0))
    max_turns_cap = manifest.get("timeouts", {}).get("max_turns") or manifest.get("agent", {}).get("max_turns")
    traj_root = run_dir / "trajectories"
    traj_root.mkdir(parents=True, exist_ok=True)

    # Deduplicate by task_name (keep latest attempt if chunk re-ran)
    by_task: dict[str, Path] = {}
    for td in discover_trials(raw_jobs_dir):
        res = read_json(td / "result.json") or {}
        tname = str(res.get("task_name") or td.name).split("/")[-1]
        by_task[tname] = td

    rows: list[dict[str, Any]] = []
    for task_name, td in sorted(by_task.items()):
        res = read_json(td / "result.json") or {}
        reward = extract_reward(res)
        status, reason = classify_trial(res, reward)

        ae = res.get("agent_execution") or {}
        agent_sec = parse_iso_seconds(ae.get("started_at"), ae.get("finished_at"))
        total_sec = parse_iso_seconds(res.get("started_at"), res.get("finished_at"))
        if agent_sec is None:
            agent_sec = total_sec

        traj, tmeta = inspect_trajectory(td)
        if status == "FAIL" and bool(tmeta.get("terminal_api_error")):
            err_detail = str(tmeta.get("terminal_api_error_msg") or "stop_reason=error")
            status = "INFRA_ERROR"
            reason = f"Terminal API/connection error ({err_detail}; {tmeta.get('api_error_count', 0)} error turns)"
        verifier_txt_p = td / "verifier" / "test-stdout.txt"
        verifier_txt = sanitize_text(verifier_txt_p.read_text(encoding="utf-8", errors="replace")) if verifier_txt_p.is_file() else ""

        forensics = {
            "task": task_name,
            "status": status,
            "reward": reward,
            "reason": sanitize_text(reason),
            "agent_elapsed_sec": round(agent_sec, 1) if agent_sec is not None else None,
            "total_elapsed_sec": round(total_sec, 1) if total_sec is not None else None,
            "timeout_cap_sec": timeout_cap,
            "timeout_pct_of_cap": round((agent_sec / timeout_cap) * 100.0, 1) if (agent_sec and timeout_cap > 0) else None,
            **sanitize_obj(tmeta),
        }
        rows.append(forensics)

        out_tdir = traj_root / task_name
        out_tdir.mkdir(parents=True, exist_ok=True)
        (out_tdir / "forensics.json").write_text(json.dumps(forensics, indent=2) + "\n", encoding="utf-8")
        if traj is not None:
            (out_tdir / "trajectory.json").write_text(json.dumps(sanitize_obj(traj), indent=2) + "\n", encoding="utf-8")
        (out_tdir / "trajectory.md").write_text(render_trajectory_markdown(task_name, forensics, traj), encoding="utf-8")
        if verifier_txt:
            (out_tdir / "verifier.txt").write_text(verifier_txt[:20000], encoding="utf-8")

    counts = {k: sum(1 for r in rows if r["status"] == k) for k in ("PASS", "PARTIAL", "FAIL", "TIMEOUT_AGENT", "TIMEOUT_VERIFIER", "INFRA_ERROR")}
    n = len(rows)
    pass_rate = round((counts["PASS"] / n * 100.0), 2) if n else 0.0
    turns_all = sorted(int(r["agent_turns"]) for r in rows if r.get("agent_turns") is not None)
    turns_pass = sorted(int(r["agent_turns"]) for r in rows if r["status"] == "PASS" and r.get("agent_turns") is not None)
    comp_toks_all = sorted(int(r["total_completion_tokens"]) for r in rows if r.get("total_completion_tokens") is not None)
    comp_toks_pass = sorted(int(r["total_completion_tokens"]) for r in rows if r["status"] == "PASS" and r.get("total_completion_tokens") is not None)
    step_limit_hits = (
        sum(1 for r in rows if max_turns_cap and int(r.get("agent_turns") or 0) >= int(max_turns_cap))
        if max_turns_cap
        else 0
    )

    def _med(vals: list[int]) -> int | None:
        return vals[len(vals) // 2] if vals else None

    efficiency = {
        "max_turns_cap": int(max_turns_cap) if max_turns_cap else None,
        "step_limit_hits": step_limit_hits,
        "median_turns_all": _med(turns_all),
        "mean_turns_all": round(sum(turns_all) / len(turns_all), 1) if turns_all else None,
        "median_turns_pass": _med(turns_pass),
        "total_completion_tokens": sum(comp_toks_all),
        "median_completion_tokens_all": _med(comp_toks_all),
        "median_completion_tokens_pass": _med(comp_toks_pass),
    }
    summary = {
        "run_id": manifest["run_id"],
        "label": manifest["label"],
        "model_id": manifest["model_id"],
        "quant": manifest.get("quant", ""),
        "runtime": manifest.get("runtime", ""),
        "hardware": manifest.get("hardware", ""),
        "dataset": manifest["dataset"],
        "agent": manifest["agent"],
        "timeouts": manifest["timeouts"],
        "efficiency": efficiency,
        "total_tasks": n,
        "counts": counts,
        "pass_rate_pct": pass_rate,
        "total_compactions": sum(int(r.get("compaction_count") or 0) for r in rows),
        "tasks": rows,
    }
    (run_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    # Render clean reproducible REPORT.md
    md = [
        f"# Terminal-Bench 4.1.1 Report — `{manifest['label']}`",
        "",
        f"- **Model:** `{manifest['model_id']}` (`{manifest.get('quant') or 'default'}`)",
        f"- **Runtime / Hardware:** `{manifest.get('runtime')}` on `{manifest.get('hardware')}`",
        f"- **Dataset:** `{manifest['dataset']['name']}@{manifest['dataset']['version']}` (`{manifest['dataset']['ref'][:19]}...`, subset `{manifest['dataset']['subset']}`)",
        f"- **Pi Compaction:** Window `{manifest['agent']['context_window']:,}` · Compact at **`{manifest['agent']['compact_at_tokens']:,}`** · Keep recent `{manifest['agent']['compaction_keep_recent_tokens']:,}`",
        f"- **Step / Safety Limits:** `max_turns={max_turns_cap or 'unlimited'}` · Safety Timeout `{timeout_cap/60:.0f} min` (`{timeout_cap:.0f}s`) · Step-limit hits: `{step_limit_hits}`",
        f"- **Reasoning Efficiency:** Median turns `{efficiency['median_turns_all']}` (PASS `{efficiency['median_turns_pass']}`) · Median output tokens `{efficiency['median_completion_tokens_all'] or 0:,}` (Total `{efficiency['total_completion_tokens']:,}`)",
        "- **Reproduce:** Run [`./reproduce.sh`](./reproduce.sh)",
        "",
        "## Score & Timeout Breakdown",
        "",
        f"| Total | PASS | PARTIAL | FAIL | TIMEOUT_AGENT (`{timeout_cap/60:.0f}m`) | TIMEOUT_VERIFIER | INFRA_ERROR | Pass Rate | Total Compactions |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        f"| **{n}** | **{counts['PASS']}** | {counts['PARTIAL']} | {counts['FAIL']} | **{counts['TIMEOUT_AGENT']}** | {counts['TIMEOUT_VERIFIER']} | {counts['INFRA_ERROR']} | **{pass_rate:.1f}%** | {summary['total_compactions']} |",
        "",
        "## Per-Task Trajectories & Timeout Forensics",
        "",
        "| Task | Status | Reward | Elapsed | Turns | Peak Ctx | Compactions | Timeout / Failure Point | Trajectory |",
        "|---|---|---:|---:|---:|---:|---:|---|---|",
    ]
    for r in rows:
        el = f"{r['agent_elapsed_sec']:.0f}s" if r["agent_elapsed_sec"] is not None else "—"
        note = ""
        if r["status"] == "TIMEOUT_AGENT":
            lt = r.get("last_tool_call") or {}
            loop_tag = " [LOOP]" if r.get("loop_detected_at_end") else " [PROGRESSING]"
            note = f"Turn {r['agent_turns']} @ {el} (`{lt.get('tool', 'none')}`){loop_tag}"
        elif r["status"] != "PASS":
            note = str(r.get("reason") or "")[:90]
        else:
            note = "Verified pass"
        md.append(
            f"| `{r['task']}` | **`{r['status']}`** | `{r['reward'] if r['reward'] is not None else '—'}` | {el} | "
            f"{r['agent_turns']} | {r['peak_context_tokens']:,} | {r['compaction_count']} | {note} | "
            f"[trace](trajectories/{r['task']}/trajectory.md) |"
        )
    md.append("")
    (run_dir / "REPORT.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"[SB-TB41-EXPORT] Exported {n} sanitized trajectories -> {run_dir / 'REPORT.md'} (PASS={counts['PASS']}/{n}, TIMEOUT_AGENT={counts['TIMEOUT_AGENT']})")


if __name__ == "__main__":
    main()
