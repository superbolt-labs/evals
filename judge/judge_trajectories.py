#!/usr/bin/env python3
"""Local OpenAI-compatible LLM-as-a-Judge grader for SuperBolt Labs Terminal-Bench 4.1.1 trajectories.

Reads each task's sanitized `forensics.json`, `trajectory.md`, and `verifier.txt` from a run directory,
grades it against `judge/rubric.md` at temperature=0.0, writes `trajectories/<task>/judge.json`,
produces `judge_summary.json`, and appends a Judge Verdict table to `REPORT.md`.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import json
import re
import urllib.request
from pathlib import Path
from typing import Any

JUDGE_DIR = Path(__file__).resolve().parent
RUBRIC_TEXT = (JUDGE_DIR / "rubric.md").read_text(encoding="utf-8")

SYSTEM_PROMPT = (
    "You are an impartial, rigorous Staff Systems Engineer acting as an LLM-as-a-Judge for autonomous "
    "terminal benchmark trajectories (Terminal-Bench 4.1.1). Follow the rubric below strictly. "
    "Return ONLY valid JSON matching the exact schema — no markdown fences, no commentary outside JSON.\n\n"
    + RUBRIC_TEXT
)


def call_judge(
    judge_url: str,
    judge_model: str,
    api_key: str,
    user_prompt: str,
    *,
    max_tokens: int = 12288,
) -> dict[str, Any]:
    url = judge_url.rstrip("/")
    if not url.endswith("/v1"):
        url = f"{url}/v1"

    last_err: Exception | None = None
    for attempt in range(2):
        payload: dict[str, Any] = {
            "model": judge_model,
            "temperature": 0.0,
            "max_tokens": max_tokens,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt if attempt == 0 else user_prompt[:18000]},
            ],
        }
        if attempt == 1:
            # On retry after reasoning exhaustion, cap reasoning effort so JSON always emits.
            payload["reasoning_effort"] = "low"
        req = urllib.request.Request(
            f"{url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
        )
        try:
            with urllib.request.urlopen(req, timeout=360) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            msg = data["choices"][0]["message"]
            content = str(msg.get("content") or "").strip()
            content = re.sub(r"<think>.*?</think>", "", content, flags=re.S).strip()
            m = re.search(r"\{.*\}", content, re.S)
            if not m:
                raise ValueError(
                    f"Judge did not return valid JSON (finish={data['choices'][0].get('finish_reason')}):\n{content[:400]}"
                )
            return json.loads(m.group(0))
        except Exception as exc:
            last_err = exc
    raise last_err if last_err is not None else RuntimeError("Judge call failed")


def compact_trace_for_judge(trace_md: str, max_chars: int = 36000) -> str:
    if len(trace_md) <= max_chars:
        return trace_md
    head = trace_md[: max_chars // 2]
    tail = trace_md[-(max_chars // 2) :]
    return f"{head}\n\n... [MIDDLE {len(trace_md) - max_chars:,} CHARS OMITTED FOR JUDGE BUDGET] ...\n\n{tail}"


def main() -> None:
    ap = argparse.ArgumentParser(description="Grade Terminal-Bench 4.1.1 trajectories using a local LLM-as-a-Judge.")
    ap.add_argument("--run-dir", required=True, help="Path to runs/terminal-bench-4.1/<run-id>")
    ap.add_argument("--judge-url", default="http://192.168.0.140:18088/v1", help="OpenAI-compatible local judge endpoint")
    ap.add_argument("--judge-model", default="DeepSeek-V4.1-Flash-1214", help="Judge model ID")
    ap.add_argument("--api-key", default="superbolt-local-key", help="Bearer key for local judge endpoint")
    ap.add_argument("--overwrite", action="store_true", help="Re-grade tasks that already have judge.json")
    ap.add_argument("--workers", type=int, default=4, help="Parallel judge requests (match Flare --max-concurrency)")
    args = ap.parse_args()

    run_dir = Path(args.run_dir).resolve()
    traj_root = run_dir / "trajectories"
    if not traj_root.is_dir():
        raise SystemExit(f"No trajectories/ directory found in {run_dir}. Run analyze_and_export.py first.")

    tdirs = sorted(p for p in traj_root.iterdir() if p.is_dir())

    def _grade_one(tdir: Path) -> dict[str, Any]:
        task = tdir.name
        out_p = tdir / "judge.json"
        forensics = json.loads((tdir / "forensics.json").read_text(encoding="utf-8"))
        if out_p.is_file() and not args.overwrite:
            existing = json.loads(out_p.read_text(encoding="utf-8"))
            if existing.get("failure_root_cause") != "judge_error" and existing.get("overall_score") is not None:
                return existing

        trace_md = (tdir / "trajectory.md").read_text(encoding="utf-8") if (tdir / "trajectory.md").is_file() else ""
        verifier_txt = (tdir / "verifier.txt").read_text(encoding="utf-8") if (tdir / "verifier.txt").is_file() else ""

        prompt = (
            f"### Task: `{task}`\n"
            f"### Automated Forensics\n```json\n{json.dumps(forensics, indent=2)}\n```\n\n"
            f"### Verifier Output (tail)\n```text\n{verifier_txt[-4000:]}\n```\n\n"
            f"### Full Agent Trajectory\n{compact_trace_for_judge(trace_md)}\n"
        )
        print(f"[SB-JUDGE] Grading {task} ({forensics['status']}) with {args.judge_model}...", flush=True)
        try:
            res = call_judge(args.judge_url, args.judge_model, args.api_key, prompt)
            verdict = {
                "task": task,
                "status": forensics["status"],
                "reward": forensics["reward"],
                "judge_model": args.judge_model,
                "judged_at_utc": dt.datetime.now(dt.UTC).isoformat(),
                **res,
            }
        except Exception as exc:
            verdict = {
                "task": task,
                "status": forensics["status"],
                "reward": forensics["reward"],
                "judge_model": args.judge_model,
                "error": str(exc),
                "overall_score": None,
                "failure_root_cause": "judge_error",
                "verdict_summary": f"Judge call failed: {exc}",
            }
        out_p.write_text(json.dumps(verdict, indent=2) + "\n", encoding="utf-8")
        return verdict

    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        verdicts = list(pool.map(_grade_one, tdirs))

    scores = [float(v["overall_score"]) for v in verdicts if isinstance(v.get("overall_score"), (int, float))]
    avg_score = round(sum(scores) / len(scores), 2) if scores else None
    cause_counts: dict[str, int] = {}
    for v in verdicts:
        c = str(v.get("failure_root_cause") or "unknown")
        cause_counts[c] = cause_counts.get(c, 0) + 1

    summary = {
        "judge_model": args.judge_model,
        "rubric_version": "v1.0",
        "graded_tasks": len(verdicts),
        "avg_overall_score": avg_score,
        "root_cause_breakdown": cause_counts,
        "verdicts": verdicts,
    }
    (run_dir / "judge_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    # Append / refresh LLM-as-a-Judge section in REPORT.md
    report_p = run_dir / "REPORT.md"
    if report_p.is_file():
        base = report_p.read_text(encoding="utf-8").split("\n## LLM-as-a-Judge Verdicts")[0].rstrip()
        jlines = [
            "",
            "",
            f"## LLM-as-a-Judge Verdicts (`{args.judge_model}` · Avg Score: `{avg_score}/5.0`)",
            "",
            "| Task | Status | Score | Root Cause | Timeout Progress | Judge Diagnosis |",
            "|---|---|---:|---|---:|---|",
        ]
        for v in verdicts:
            prog = f"{v['timeout_progress_estimate_pct']}%" if v.get("timeout_progress_estimate_pct") is not None else "—"
            diag = str(v.get("verdict_summary") or "").replace("\n", " ").replace("|", "/")[:160]
            jlines.append(
                f"| `{v['task']}` | `{v['status']}` | **`{v.get('overall_score', '—')}`** | "
                f"`{v.get('failure_root_cause', '—')}` | {prog} | {diag} |"
            )
        report_p.write_text(base + "\n".join(jlines) + "\n", encoding="utf-8")
    print(f"[SB-JUDGE] Graded {len(verdicts)} tasks (avg={avg_score}/5.0) -> {run_dir / 'judge_summary.json'}")


if __name__ == "__main__":
    main()
