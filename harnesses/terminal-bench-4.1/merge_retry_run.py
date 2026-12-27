#!/usr/bin/env python3
"""Merge a targeted TB 4.1.1 retry run (e.g., 3x timeout / infra-fix subset) into a base full63 run.

Preserves all original completed tasks untouched, overlays retried tasks with full provenance
(`retry_run_id`, `timeout_cap_sec`), copies sanitized trajectories, regenerates `summary.json`,
`REPORT.md`, `trace_audit.json`, and `TRACE_AUDIT.md`.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import sys
from pathlib import Path
from typing import Any


def main() -> int:
    ap = argparse.ArgumentParser(description="Merge a TB 4.1.1 retry run into a base run directory.")
    ap.add_argument("--base-run-dir", type=Path, required=True)
    ap.add_argument("--retry-run-dir", type=Path, required=True)
    args = ap.parse_args()

    base_dir = args.base_run_dir.resolve()
    retry_dir = args.retry_run_dir.resolve()

    base_summary_p = base_dir / "summary.json"
    retry_summary_p = retry_dir / "summary.json"
    if not base_summary_p.is_file() or not retry_summary_p.is_file():
        raise SystemExit(f"Missing summary.json in {base_dir} or {retry_dir}")

    base = json.loads(base_summary_p.read_text(encoding="utf-8"))
    retry = json.loads(retry_summary_p.read_text(encoding="utf-8"))

    retry_id = str(retry.get("run_id") or retry_dir.name)
    retry_cap_sec = float((retry.get("timeouts") or {}).get("agent_timeout_sec") or 13500.0)
    retry_pi_ver = str((retry.get("agent") or {}).get("pi_version") or "0.85.1")

    base_by_task: dict[str, dict[str, Any]] = {
        str(t["task"]): dict(t) for t in (base.get("tasks") or []) if isinstance(t, dict) and t.get("task")
    }
    replaced: list[str] = []
    for rt in retry.get("tasks") or []:
        if not isinstance(rt, dict) or not rt.get("task"):
            continue
        tname = str(rt["task"])
        prev_status = base_by_task.get(tname, {}).get("status", "NONE")
        entry = dict(rt)
        entry["retried_from_status"] = prev_status
        entry["retry_run_id"] = retry_id
        entry["retry_pi_version"] = retry_pi_ver
        base_by_task[tname] = entry
        replaced.append(tname)

        src_tdir = retry_dir / "trajectories" / tname
        dst_tdir = base_dir / "trajectories" / tname
        if src_tdir.is_dir():
            if dst_tdir.exists():
                shutil.rmtree(dst_tdir)
            shutil.copytree(src_tdir, dst_tdir)

    rows = [base_by_task[k] for k in sorted(base_by_task)]
    counts = {
        k: sum(1 for r in rows if r.get("status") == k)
        for k in ("PASS", "PARTIAL", "FAIL", "TIMEOUT_AGENT", "TIMEOUT_VERIFIER", "INFRA_ERROR")
    }
    n = len(rows)
    pass_rate = round((counts["PASS"] / n * 100.0), 2) if n else 0.0

    base["total_tasks"] = n
    base["counts"] = counts
    base["pass_rate_pct"] = pass_rate
    base["total_compactions"] = sum(int(r.get("compaction_count") or 0) for r in rows)
    base["tasks"] = rows

    merges = list(base.get("retry_merges") or [])
    merges.append(
        {
            "merged_at_utc": dt.datetime.now(dt.UTC).isoformat(),
            "retry_run_id": retry_id,
            "retry_timeout_sec": retry_cap_sec,
            "retry_pi_version": retry_pi_ver,
            "tasks_merged": sorted(replaced),
        }
    )
    base["retry_merges"] = merges

    # Re-run mandatory Trace-Integrity Watchdog audit
    qf_src = Path("/home/lou/Development/quant-factory/src")
    if qf_src.is_dir() and str(qf_src) not in sys.path:
        sys.path.insert(0, str(qf_src))
    from quant_factory.eval.trace_watchdog import audit_tb41_summary, write_trace_audit

    audit = audit_tb41_summary(base)
    write_trace_audit(audit, base_dir)
    base["trace_audit"] = audit.to_dict()
    base_summary_p.write_text(json.dumps(base, indent=2) + "\n", encoding="utf-8")

    # Regenerate clean REPORT.md reflecting merged tasks and 3x retry provenance
    base_cap_sec = float((base.get("timeouts") or {}).get("agent_timeout_sec") or 4500.0)
    md = [
        f"# Terminal-Bench 4.1.1 Report — `{base['label']}`",
        "",
        f"- **Model:** `{base['model_id']}` (`{base.get('quant') or 'default'}`)",
        f"- **Runtime / Hardware:** `{base.get('runtime')}` on `{base.get('hardware')}`",
        f"- **Dataset:** `{base['dataset']['name']}@{base['dataset']['version']}` (`{base['dataset']['ref'][:19]}...`, subset `{base['dataset']['subset']}`)",
        f"- **Pi Compaction:** Window `{base['agent']['context_window']:,}` · Compact at **`{base['agent']['compact_at_tokens']:,}`** · Keep recent `{base['agent']['compaction_keep_recent_tokens']:,}`",
        f"- **Timeout Cap:** `{base_cap_sec/60:.0f} min` base (`{retry_cap_sec/60:.0f} min` / 3× hardware-normalized cap for {len(replaced)} retried timeout/infra tasks via `{retry_id}`, Pi `{retry_pi_ver}`)",
        "- **Reproduce:** Run [`./reproduce.sh`](./reproduce.sh)",
        "",
        "## Score & Timeout Breakdown",
        "",
        f"| Total | PASS | PARTIAL | FAIL | TIMEOUT_AGENT | TIMEOUT_VERIFIER | INFRA_ERROR | Pass Rate | Total Compactions |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        f"| **{n}** | **{counts['PASS']}** | {counts['PARTIAL']} | {counts['FAIL']} | **{counts['TIMEOUT_AGENT']}** | {counts['TIMEOUT_VERIFIER']} | {counts['INFRA_ERROR']} | **{pass_rate:.1f}%** | {base['total_compactions']} |",
        "",
        "## Per-Task Trajectories & Timeout Forensics",
        "",
        "| Task | Status | Reward | Elapsed | Cap | Turns | Peak Ctx | Compactions | Timeout / Failure Point | Trajectory |",
        "|---|---|---:|---:|---:|---:|---:|---:|---|---|",
    ]
    for r in rows:
        el = f"{r['agent_elapsed_sec']:.0f}s" if r.get("agent_elapsed_sec") is not None else "—"
        cap = f"{float(r.get('timeout_cap_sec') or base_cap_sec)/60:.0f}m"
        note = ""
        if r.get("status") == "TIMEOUT_AGENT":
            lt = r.get("last_tool_call") or {}
            loop_tag = " [LOOP]" if r.get("loop_detected_at_end") else " [PROGRESSING]"
            note = f"Turn {r.get('agent_turns', 0)} @ {el} (`{lt.get('tool', 'none')}`){loop_tag}"
        elif r.get("status") != "PASS":
            note = str(r.get("reason") or "")[:120]
        if r.get("retry_run_id"):
            note = (note + f" [retried 3× from {r.get('retried_from_status')}]").strip()
        rew = f"{r['reward']:.2f}" if r.get("reward") is not None else "—"
        tname = str(r["task"])
        md.append(
            f"| `{tname}` | **{r['status']}** | {rew} | {el} | {cap} | {r.get('agent_turns', 0)} | "
            f"{int(r.get('peak_context_tokens') or 0):,} | {int(r.get('compaction_count') or 0)} | {note} | "
            f"[trace](./trajectories/{tname}/trajectory.md) |"
        )
    (base_dir / "REPORT.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    print(
        json.dumps(
            {
                "merged_tasks": len(replaced),
                "total_tasks": n,
                "counts": counts,
                "pass_rate_pct": pass_rate,
                "trace_audit_verdict": audit.verdict,
                "discrediting_count": audit.discrediting_count,
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
