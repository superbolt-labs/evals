#!/usr/bin/env python3
"""Reproducible Terminal-Bench 4.1.1 runner for SuperBolt Labs using Harbor 0.27+ and SuperBoltPi.

Features:
- Pinned Terminal-Bench 4.1.1 dataset SHA (`sha256:bdba8bc6...`, rev 6, 66 tasks / 63 CPU tasks)
- Configurable Pi auto-compaction threshold (`--context-window 262144 --compact-at 190000 --keep-recent 24000`)
- Hardware-speed-neutral step limit (`--max-turns 500`, matching Unsloth UD 3.5 protocol) paired with an 8h (`28800s`) wall-clock safety ceiling
- Disk-safe chunked execution with optional TB Docker image pruning between chunks
- Emits `manifest.json` + one-command `reproduce.sh` so anyone can validate results identically
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path
from typing import Any
from urllib.parse import urlparse, urlunparse

REPO_ROOT = Path(__file__).resolve().parents[2]
HARNESS_DIR = Path(__file__).resolve().parent

TB411_DATASET_NAME = "terminal-bench/terminal-bench"
TB411_DATASET_REF = "sha256:bdba8bc617c2c6564db8745ace4339142e1a2c72d134ac7573d806be98980aa6"
TB411_VERSION = "4.1.1"
TB4_GPU_TASKS = (
    "terminal-bench/fp8-rmsnorm-gemm",
    "terminal-bench/jax-speedrun-gpu",
    "terminal-bench/math-eval-grader",
)


def log(msg: str) -> None:
    print(f"[SB-TB41 {dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}", flush=True)


def detect_docker_bridge_ip(default: str = "172.17.0.1") -> str:
    try:
        res = subprocess.run(["ip", "-4", "addr", "show", "docker0"], capture_output=True, text=True, timeout=5)
        m = re.search(r"inet\s+(\d+\.\d+\.\d+\.\d+)/", res.stdout)
        if m:
            return m.group(1)
    except Exception:
        pass
    return default


def normalize_api_base(server_url: str, *, for_container: bool = True) -> str:
    url = server_url.strip().rstrip("/")
    if not url.endswith("/v1"):
        url = f"{url}/v1"
    if not for_container:
        return url
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    if host in ("127.0.0.1", "localhost", "0.0.0.0", "::1"):
        bridge = detect_docker_bridge_ip()
        netloc = f"{bridge}:{parsed.port}" if parsed.port else bridge
        return urlunparse((parsed.scheme, netloc, parsed.path, parsed.params, parsed.query, parsed.fragment))
    return url


def probe_served_model(server_url: str, api_key: str) -> tuple[str | None, list[str]]:
    url = f"{normalize_api_base(server_url, for_container=False)}/models"
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {api_key}"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        ids = [str(m["id"]) for m in (data.get("data") or []) if isinstance(m, dict) and m.get("id")]
        return (ids[0] if ids else None), ids
    except Exception as exc:
        log(f"WARNING: Could not probe {url}: {exc}")
        return None, []


def load_subset_tasks(subset: str) -> tuple[list[str] | None, list[str] | None]:
    if subset == "cpu":
        return None, list(TB4_GPU_TASKS)
    if subset == "all":
        return None, None
    p = Path(subset)
    if not p.is_file():
        p = HARNESS_DIR / "subsets" / f"{subset}.txt"
    if not p.is_file():
        raise FileNotFoundError(f"Subset file not found: {subset} (checked {p})")
    tasks = []
    for raw in p.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        tasks.append(line if "/" in line else f"terminal-bench/{line}")
    return tasks, None


def find_harbor_bin(configured: str) -> str:
    cand = shutil.which(configured)
    if cand:
        return cand
    fb = Path.home() / ".local/bin/harbor"
    if fb.is_file() and os.access(fb, os.X_OK):
        return str(fb)
    raise FileNotFoundError("harbor CLI not found in PATH or ~/.local/bin/harbor")


def prune_tb_images() -> int:
    """Prune unused digest-pulled harborframework/terminal-bench Docker images safely (never touches active containers)."""
    res = subprocess.run(
        ["docker", "images", "--filter", "reference=harborframework/terminal-bench", "-q"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    if res.returncode != 0 or not res.stdout.strip():
        return 0
    removed = 0
    for img_id in sorted(set(res.stdout.strip().splitlines())):
        if not img_id.strip():
            continue
        r = subprocess.run(["docker", "rmi", img_id], capture_output=True, text=True, timeout=60)
        if r.returncode == 0:
            removed += 1
    return removed


def build_reproduce_sh(args: argparse.Namespace, manifest: dict[str, Any]) -> str:
    lines = [
        "#!/usr/bin/env bash",
        "# Exact one-command reproduction script for this SuperBolt Labs Terminal-Bench 4.1.1 run.",
        "set -euo pipefail",
        "",
        'SERVER_URL="${SERVER_URL:-http://127.0.0.1:8040}"',
        f'MODEL_ID="${{MODEL_ID:-{manifest["model_id"]}}}"',
        "",
        "python harnesses/terminal-bench-4.1/run_tb41.py \\",
        '  --server "$SERVER_URL" \\',
        '  --model "$MODEL_ID" \\',
        f"  --label {shlex.quote(manifest['label'])} \\",
        f"  --subset {shlex.quote(args.subset)} \\",
        f"  --context-window {int(args.context_window)} \\",
        f"  --compact-at {int(args.compact_at)} \\",
        f"  --keep-recent {int(args.keep_recent)} \\",
        f"  --max-output-tokens {int(args.max_output_tokens)} \\",
        f"  --max-turns {int(args.max_turns)} \\",
        f"  --agent-timeout-sec {int(args.agent_timeout_sec)} \\",
        f"  --agent-timeout-multiplier {float(args.agent_timeout_multiplier):.2f} \\",
        f"  --pi-version {shlex.quote(args.pi_version)} \\",
        f"  --reasoning-effort {shlex.quote(args.reasoning_effort)} \\",
        f"  --n-concurrent {int(args.n_concurrent)}",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description="Run SuperBolt Terminal-Bench 4.1.1 with SuperBoltPi auto-compaction.")
    ap.add_argument("--server", required=True, help="OpenAI-compatible server URL (e.g. http://127.0.0.1:8040)")
    ap.add_argument("--model", default="", help="Model ID served by server (auto-probed from /v1/models if omitted)")
    ap.add_argument("--label", required=True, help="Short slug for this evaluation run (e.g. muse-glimmer-1.5-30b-sb-q8_0)")
    ap.add_argument("--hardware", default="DGX Spark GB10 (128 GiB, SM121a)", help="Serving hardware description")
    ap.add_argument("--quant", default="", help="Quantization format label (e.g. SB-Q8_0, SB-Q4_K_XL, NVFP4)")
    ap.add_argument("--runtime", default="llama.cpp (SM121a)", help="Inference engine label")
    ap.add_argument("--subset", default="stratified20", help="Subset name (stratified20, cpu, all) or task list file")
    ap.add_argument("--context-window", type=int, default=262144, help="Pi models.json contextWindow (default: 262144)")
    ap.add_argument("--compact-at", type=int, default=190000, help="Exact token threshold to trigger auto-compaction (default: 190000)")
    ap.add_argument("--keep-recent", type=int, default=24000, help="Recent tokens kept verbatim after compaction (default: 24000)")
    ap.add_argument("--max-output-tokens", type=int, default=32768, help="Per-turn maxTokens in Pi models.json (default: 32768)")
    ap.add_argument("--max-compactions", type=int, default=16, help="Max auto-compaction cycles per trial")
    ap.add_argument("--max-turns", type=int, default=500, help="Hard model-turn step limit per trial (default: 500 for TB 4.1.1; 0 disables)")
    ap.add_argument("--agent-timeout-sec", type=float, default=28800.0, help="Per-task wall-clock safety ceiling in seconds before multiplier (default: 28800 = 8h)")
    ap.add_argument("--agent-timeout-multiplier", type=float, default=1.0, help="Harbor agent_timeout_multiplier (default: 1.0 with 8h safety ceiling)")
    ap.add_argument("--pi-version", default="0.85.1", help="Pi CLI version installed inside task container (>=0.84.1,<0.86.0 for pi-mcp-adapter)")
    ap.add_argument("--reasoning-effort", default="xhigh", choices=["off", "minimal", "low", "medium", "high", "xhigh"])
    ap.add_argument("--n-concurrent", type=int, default=2, help="Concurrent Harbor trials (default: 2 for 256K KV safety)")
    ap.add_argument("--chunk-size", type=int, default=10, help="Tasks per Harbor chunk (for disk-safe Docker pruning)")
    ap.add_argument("--prune-images", action="store_true", help="Prune Terminal-Bench Docker images between chunks")
    ap.add_argument("--api-key", default="superbolt-local-key", help="Bearer key passed to local server")
    ap.add_argument("--harbor-bin", default="harbor", help="Path to harbor binary")
    ap.add_argument("--runs-dir", default=str(REPO_ROOT / "runs" / "terminal-bench-4.1"), help="Output runs root")
    ap.add_argument("--raw-jobs-dir", default=str(REPO_ROOT / "raw_jobs" / "terminal-bench-4.1"), help="Raw Harbor job logs root")
    ap.add_argument("--run-id", default="", help="Optional fixed run ID (for resuming)")
    ap.add_argument("--dry-run", action="store_true", help="Generate Harbor configs and validate without executing")
    args = ap.parse_args()

    reserve_tokens = args.context_window - args.compact_at
    if reserve_tokens < 8192:
        raise SystemExit(f"ERROR: --context-window ({args.context_window}) - --compact-at ({args.compact_at}) must be >= 8192")

    harbor_bin = find_harbor_bin(args.harbor_bin)
    probed_id, all_ids = probe_served_model(args.server, args.api_key)
    model_id = args.model.strip() or probed_id or args.label
    if probed_id and args.model and args.model not in all_ids:
        log(f"NOTE: Requested model '{args.model}' not in /v1/models {all_ids}; using '{args.model}' anyway.")

    tasks, excludes = load_subset_tasks(args.subset)
    ts = dt.datetime.now(dt.UTC).strftime("%Y%m%dT%H%M%SZ")
    run_id = args.run_id.strip() or f"{ts}_{args.label}"
    run_dir = Path(args.runs_dir) / run_id
    raw_dir = Path(args.raw_jobs_dir) / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    raw_dir.mkdir(parents=True, exist_ok=True)

    container_api_base = normalize_api_base(args.server, for_container=True)
    manifest: dict[str, Any] = {
        "schema_version": "superbolt-tb41-v1",
        "run_id": run_id,
        "started_at_utc": dt.datetime.now(dt.UTC).isoformat(),
        "label": args.label,
        "model_id": model_id,
        "quant": args.quant,
        "runtime": args.runtime,
        "hardware": args.hardware,
        "dataset": {
            "name": TB411_DATASET_NAME,
            "version": TB411_VERSION,
            "ref": TB411_DATASET_REF,
            "subset": args.subset,
            "task_count": len(tasks) if tasks is not None else (63 if excludes else 66),
            "tasks": tasks,
            "excluded_tasks": excludes,
        },
        "agent": {
            "harness": "SuperBoltPi (Harbor Pi subclass)",
            "pi_version": args.pi_version,
            "reasoning_effort": args.reasoning_effort,
            "context_window": args.context_window,
            "compact_at_tokens": args.compact_at,
            "compaction_reserve_tokens": reserve_tokens,
            "compaction_keep_recent_tokens": args.keep_recent,
            "max_output_tokens": args.max_output_tokens,
            "max_compactions": args.max_compactions,
            "max_turns": int(args.max_turns) if int(args.max_turns) > 0 else None,
        },
        "timeouts": {
            "limit_mode": "step_limit_with_safety_timeout" if int(args.max_turns) > 0 else "wall_clock_timeout",
            "max_turns": int(args.max_turns) if int(args.max_turns) > 0 else None,
            "base_agent_timeout_sec": args.agent_timeout_sec,
            "agent_timeout_multiplier": args.agent_timeout_multiplier,
            "agent_timeout_sec": round(args.agent_timeout_sec * args.agent_timeout_multiplier, 1),
            "agent_timeout_min": round((args.agent_timeout_sec * args.agent_timeout_multiplier) / 60.0, 1),
            "n_concurrent": args.n_concurrent,
        },
        "raw_jobs_dir": str(raw_dir.resolve()),
    }
    (run_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    repro_p = run_dir / "reproduce.sh"
    repro_p.write_text(build_reproduce_sh(args, manifest), encoding="utf-8")
    repro_p.chmod(0o755)

    # Split into disk-safe chunks if explicit task list is provided
    chunks: list[tuple[list[str] | None, list[str] | None]] = []
    if tasks is not None and args.chunk_size > 0:
        for i in range(0, len(tasks), args.chunk_size):
            chunks.append((tasks[i : i + args.chunk_size], None))
    else:
        chunks.append((tasks, excludes))

    env = dict(os.environ)
    env["OPENAI_API_KEY"] = args.api_key
    existing_pp = env.get("PYTHONPATH", "")
    h_str = str(HARNESS_DIR.resolve())
    if h_str not in existing_pp.split(os.pathsep):
        env["PYTHONPATH"] = f"{h_str}{os.pathsep}{existing_pp}" if existing_pp else h_str

    eff_timeout_sec = args.agent_timeout_sec * args.agent_timeout_multiplier
    turns_label = f"max_turns={int(args.max_turns)}" if int(args.max_turns) > 0 else "max_turns=unlimited"
    log(
        f"Starting TB {TB411_VERSION} run={run_id} | model={model_id} | subset={args.subset} "
        f"| ctx={args.context_window} compact_at={args.compact_at} (reserve={reserve_tokens}) "
        f"| {turns_label} | safety_timeout={eff_timeout_sec:.0f}s ({eff_timeout_sec/60:.0f}m) | chunks={len(chunks)}"
    )

    for ci, (chunk_tasks, chunk_excludes) in enumerate(chunks, start=1):
        job_name = f"chunk_{ci:02d}"
        if not args.dry_run and (raw_dir / job_name / "result.json").is_file():
            log(f"[Chunk {ci}/{len(chunks)}] Already completed ({raw_dir / job_name / 'result.json'}) — skipping.")
            continue
        if not args.dry_run:
            # Hard pre-chunk server liveness guard — never emit fake 18s Connection-Refused runs!
            live_id, _ = probe_served_model(args.server, args.api_key)
            if not live_id:
                raise SystemExit(
                    f"ERROR: Inference server {args.server} is unreachable before Chunk {ci}/{len(chunks)}! Aborting cleanly."
                )
        job_cfg: dict[str, Any] = {
            "job_name": job_name,
            "jobs_dir": str(raw_dir.resolve()),
            "n_attempts": 1,
            "n_concurrent_trials": args.n_concurrent,
            "timeout_multiplier": 1.0,
            "agent_timeout_multiplier": float(args.agent_timeout_multiplier),
            "agent_setup_timeout_multiplier": 2.0,
            "verifier_timeout_multiplier": 1.0,
            "quiet": False,
            "debug": False,
            "retry": {"max_retries": 1, "min_wait_sec": 5.0, "max_wait_sec": 30.0, "wait_multiplier": 2.0},
            "environment": {
                "type": "docker",
                "force_build": False,
                "delete": True,
            },
            "agents": [
                {
                    "name": None,
                    "import_path": "flare_pi_agent:SuperBoltPi",
                    "model_name": f"openai/{model_id}",
                    "base_url": container_api_base,
                    "model_api_key_name": "OPENAI_API_KEY",
                    "model_api_format": "openai_chat_completions",
                    "max_timeout_sec": float(args.agent_timeout_sec),
                    "kwargs": {
                        "version": args.pi_version,
                        "model_api": "openai-completions",
                        "context_window": int(args.context_window),
                        "max_output_tokens": int(args.max_output_tokens),
                        "compact_at_tokens": int(args.compact_at),
                        "compaction_reserve_tokens": int(reserve_tokens),
                        "compaction_keep_recent_tokens": int(args.keep_recent),
                        "max_compactions": int(args.max_compactions),
                        "reasoning_effort": args.reasoning_effort,
                        **({"max_turns": int(args.max_turns)} if int(args.max_turns) > 0 else {}),
                    },
                }
            ],
            "datasets": [
                {
                    "name": TB411_DATASET_NAME,
                    "ref": TB411_DATASET_REF,
                    "task_names": chunk_tasks,
                    "exclude_task_names": chunk_excludes,
                }
            ],
        }
        cfg_path = raw_dir / f"{job_name}_config.json"
        cfg_path.write_text(json.dumps(job_cfg, indent=2) + "\n", encoding="utf-8")

        cmd = [harbor_bin, "run", "-c", str(cfg_path), "--yes"]
        if args.dry_run:
            cmd.append("--dry-run")
        log(f"[Chunk {ci}/{len(chunks)}] Running: {' '.join(cmd)}")
        rc = subprocess.run(cmd, env=env).returncode
        log(f"[Chunk {ci}/{len(chunks)}] Harbor exited with rc={rc}")
        if args.prune_images and not args.dry_run:
            removed = prune_tb_images()
            log(f"[Chunk {ci}/{len(chunks)}] Pruned {removed} Terminal-Bench Docker images.")

    if not args.dry_run:
        log("Running timeout forensics & open-source trajectory exporter...")
        subprocess.run(
            [sys.executable, str(HARNESS_DIR / "analyze_and_export.py"), "--run-dir", str(run_dir)],
            check=True,
        )
        # Mandatory Factory Trace-Integrity Watchdog Audit
        _qf_src = Path("/home/lou/Development/quant-factory/src")
        if _qf_src.is_dir() and str(_qf_src) not in sys.path:
            sys.path.insert(0, str(_qf_src))
        from quant_factory.eval.trace_watchdog import audit_tb41_summary, write_trace_audit

        _summary_path = run_dir / "summary.json"
        if _summary_path.is_file():
            _sdoc = json.loads(_summary_path.read_text(encoding="utf-8"))
            _audit = audit_tb41_summary(_sdoc)
            write_trace_audit(_audit, run_dir)
            _sdoc["trace_audit"] = _audit.to_dict()
            _summary_path.write_text(json.dumps(_sdoc, indent=2) + "\n", encoding="utf-8")
            log(f"Trace-Integrity Watchdog: {_audit.verdict} (discrediting={_audit.discrediting_count}) -> {run_dir / 'TRACE_AUDIT.md'}")
    log(f"=== COMPLETE: {run_dir} ===")


if __name__ == "__main__":
    main()
