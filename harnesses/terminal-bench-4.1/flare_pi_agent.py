"""SuperBoltPi: Harbor Pi agent subclass with exact `--compact-at` threshold control,
proactive mid-loop steering compaction, automatic post-compaction resume, recovery from
length/empty-thinking/raw-JSON-toolcall stops, and V8 heap OOM protection.

Compaction fires automatically whenever:
    contextTokens > contextWindow - compaction_reserve_tokens
where `compaction_reserve_tokens = contextWindow - compact_at_tokens` when `compact_at_tokens` is set.
"""

from __future__ import annotations

import json
import shlex
from typing import Any, override

from harbor.agents.installed.pi import (
    _REMOTE_PI_CONFIG_DIR,
    Pi,
    PiOptions,
)
from harbor.environments.base import BaseEnvironment
from harbor.models.agent.context import AgentContext
from pydantic import Field, model_validator

_SETTINGS_FILENAME = "settings.json"
_AUTO_COMPACT_EXTENSION_DIR = _REMOTE_PI_CONFIG_DIR / "extensions"
_AUTO_COMPACT_EXTENSION_FILENAME = "superbolt-auto-compact.ts"
_STDOUT_FILTER_FILENAME = "drop-message-updates.cjs"

# Drop streaming `message_update` chunks synchronously inside Node stdout before Pi's
# `takeOverStdout()` chains unbounded Promise closures on low-RAM containers.
_DROP_MESSAGE_UPDATES_CJS = """\
if (process.env.NODE_OPTIONS) {
  process.env.NODE_OPTIONS = process.env.NODE_OPTIONS
    .replace(/--require\\s+\\S*drop-message-updates\\.cjs/g, "")
    .trim();
}
if (process.argv.includes("--mode") && process.argv.includes("json")) {
  const origWrite = process.stdout.write.bind(process.stdout);
  process.stdout.write = function (chunk, encoding, cb) {
    if (typeof chunk === "string" && chunk.startsWith('{"type":"message_update"')) {
      const callback = typeof encoding === "function" ? encoding : cb;
      if (typeof callback === "function") {
        callback();
      }
      return true;
    }
    return origWrite(chunk, encoding, cb);
  };
}
"""


class SuperBoltPiOptions(PiOptions):
    compact_at_tokens: int | None = Field(
        default=None,
        ge=16384,
        description=(
            "Exact context token threshold at which auto-compaction triggers. "
            "When set alongside context_window, computes compaction_reserve_tokens = context_window - compact_at_tokens."
        ),
    )
    compaction_reserve_tokens: int = Field(
        default=72144,
        ge=8192,
        description="Free-token headroom below contextWindow at which proactive compaction fires.",
    )
    compaction_keep_recent_tokens: int = Field(
        default=24000,
        ge=4096,
        description="Recent tokens preserved verbatim after Pi compacts older history.",
    )
    max_compactions: int = Field(
        default=16,
        ge=0,
        description="Maximum auto-compaction cycles per trial (safety cap).",
    )
    max_length_continuations: int = Field(
        default=10,
        ge=0,
        description="Maximum follow-up continuations for length/empty-thinking/raw-JSON-toolcall recoveries.",
    )

    @model_validator(mode="after")
    def _derive_reserve_from_compact_at(self) -> SuperBoltPiOptions:
        if self.compact_at_tokens is not None and self.context_window:
            computed = int(self.context_window) - int(self.compact_at_tokens)
            if computed < 8192:
                raise ValueError(
                    f"compact_at_tokens ({self.compact_at_tokens}) leaves less than 8192 reserve tokens "
                    f"for context_window ({self.context_window})"
                )
            self.compaction_reserve_tokens = computed
        return self


def build_auto_compact_extension_ts(
    *,
    reserve_tokens: int,
    max_compactions: int,
    max_length_continuations: int,
    max_turns: int | None = None,
) -> str:
    max_turns_val = int(max_turns) if max_turns is not None else 0
    return f"""export default function (pi: any) {{
  const reserveTokens = {int(reserve_tokens)};
  const maxCompactions = {int(max_compactions)};
  const maxLengthContinuations = {int(max_length_continuations)};
  const maxTurns = {max_turns_val};

  let compactionCount = 0;
  let lengthContinuations = 0;
  let completedTurns = 0;
  let queuedContinuation = false;
  let turnsSinceSteer = 999;

  pi.on("agent_start", () => {{
    queuedContinuation = false;
  }});

  pi.on("turn_start", () => {{
    queuedContinuation = false;
  }});

  // 1. Proactive mid-loop steering compaction when context > (contextWindow - reserveTokens).
  pi.on("turn_end", async (event: any, ctx: any) => {{
    completedTurns += 1;
    if (maxTurns > 0 && completedTurns >= maxTurns) {{
      return;
    }}
    if (compactionCount >= maxCompactions) {{
      return;
    }}
    const msg = event?.message;
    if (!msg || msg.role !== "assistant" || msg.stopReason !== "toolUse") {{
      return;
    }}
    turnsSinceSteer += 1;
    if (turnsSinceSteer < 3) {{
      return;
    }}
    const usage = ctx.getContextUsage?.();
    const tokens = usage?.tokens ?? msg.usage?.totalTokens ?? null;
    const windowSize = usage?.contextWindow ?? 0;
    if (tokens !== null && windowSize > 0 && tokens > windowSize - reserveTokens) {{
      turnsSinceSteer = 0;
      await pi.sendUserMessage(
        "Context reached the configured compaction threshold. Pause tool calls for THIS turn only and reply with a concise 1-sentence progress checkpoint (no tool calls) so automatic context compaction can run; you will immediately be resumed to finish the task.",
        {{ deliverAs: "steer" }},
      );
    }}
  }});

  // 2. Automatically resume tool execution immediately after Pi finishes compaction.
  pi.on("session_compact", async (event: any) => {{
    compactionCount += 1;
    turnsSinceSteer = 999;
    if (maxTurns > 0 && completedTurns >= maxTurns) {{
      return;
    }}
    if (event?.willRetry || queuedContinuation || compactionCount > maxCompactions) {{
      return;
    }}
    queuedContinuation = true;
    await pi.sendUserMessage(
      "Context compaction is COMPLETE and KV cache space has been freed. Ignore the earlier pre-compaction pause/checkpoint request—do NOT output another progress checkpoint. Immediately resume calling tools to finish and verify the task.",
      {{ deliverAs: "followUp" }},
    );
  }});

  // 3. Recover from premature non-completion stops (length cap, empty thinking, raw JSON tool call, false checkpoint).
  pi.on("agent_end", async (event: any) => {{
    if (queuedContinuation || (maxTurns > 0 && completedTurns >= maxTurns)) {{
      return;
    }}
    const messages = event?.messages ?? [];
    let lastAssistant: any = null;
    for (let i = messages.length - 1; i >= 0; i--) {{
      if (messages[i]?.role === "assistant") {{
        lastAssistant = messages[i];
        break;
      }}
    }}
    if (!lastAssistant || lengthContinuations >= maxLengthContinuations) {{
      return;
    }}
    if (lastAssistant.stopReason === "length") {{
      lengthContinuations += 1;
      queuedContinuation = true;
      await pi.sendUserMessage(
        "[superbolt-recovery:length] Your previous turn hit the per-turn output token limit before issuing a tool call. Keep reasoning concise and execute the next concrete tool call now.",
        {{ deliverAs: "followUp" }},
      );
      return;
    }}
    if (lastAssistant.stopReason !== "stop") {{
      return;
    }}
    const blocks = Array.isArray(lastAssistant.content) ? lastAssistant.content : [];
    if (blocks.some((b: any) => b?.type === "toolCall")) {{
      return;
    }}
    const textParts = blocks
      .filter((b: any) => b?.type === "text" && typeof b.text === "string")
      .map((b: any) => b.text)
      .join(" ")
      .trim();

    if (textParts.length === 0) {{
      lengthContinuations += 1;
      queuedContinuation = true;
      await pi.sendUserMessage(
        "[superbolt-recovery:empty-thinking] Your previous turn produced internal reasoning only with no visible reply or tool call. Keep reasoning brief and invoke the next concrete tool call (or provide your final summary if verified).",
        {{ deliverAs: "followUp" }},
      );
      return;
    }}

    const stripped = textParts.replace(/^```(?:json)?\\s*/i, "").replace(/\\s*```$/, "").trim();
    if (/^\\{{\\s*"(?:name|tool)"\\s*:\\s*"(?:bash|read|write|edit|grep|find|ls)"/i.test(stripped)) {{
      lengthContinuations += 1;
      queuedContinuation = true;
      await pi.sendUserMessage(
        "[superbolt-recovery:raw-json-toolcall] Your previous turn printed a tool call as plain JSON text instead of invoking the structured tool interface. Call the tool directly using the tool-call interface now.",
        {{ deliverAs: "followUp" }},
      );
      return;
    }}

    if (compactionCount > 0 && /^(progress\\s+)?checkpoint\\b/i.test(textParts) && turnsSinceSteer >= 3) {{
      lengthContinuations += 1;
      queuedContinuation = true;
      await pi.sendUserMessage(
        "[superbolt-recovery:false-checkpoint] Compaction is already complete—do not pause for a checkpoint. Continue calling tools until the task is completely finished and verified.",
        {{ deliverAs: "followUp" }},
      );
    }}
  }});
}}
"""


class SuperBoltPi(Pi):
    """Harbor `pi` agent with exact `--compact-at` auto-compaction, auto-resume, and recovery."""

    options_model = SuperBoltPiOptions
    options: SuperBoltPiOptions

    async def _write_superbolt_pi_config(self, environment: BaseEnvironment) -> None:
        await self._ensure_config_dir(environment)

        settings = {
            "compaction": {
                "enabled": True,
                "reserveTokens": int(self.options.compaction_reserve_tokens),
                "keepRecentTokens": int(self.options.compaction_keep_recent_tokens),
            }
        }
        await self._upload_config_text(
            environment,
            content=json.dumps(settings, indent=2) + "\n",
            remote_path=(_REMOTE_PI_CONFIG_DIR / _SETTINGS_FILENAME).as_posix(),
            filename=_SETTINGS_FILENAME,
        )

        ext_dir_q = shlex.quote(_AUTO_COMPACT_EXTENSION_DIR.as_posix())
        await self.exec_as_root(environment, command=f"mkdir -p {ext_dir_q} && chmod -R a+rX /tmp/harbor-pi-agent || true")
        ext_src = build_auto_compact_extension_ts(
            reserve_tokens=self.options.compaction_reserve_tokens,
            max_compactions=self.options.max_compactions,
            max_length_continuations=self.options.max_length_continuations,
            max_turns=self.options.max_turns,
        )
        await self._upload_config_text(
            environment,
            content=ext_src,
            remote_path=(_AUTO_COMPACT_EXTENSION_DIR / _AUTO_COMPACT_EXTENSION_FILENAME).as_posix(),
            filename=_AUTO_COMPACT_EXTENSION_FILENAME,
        )
        await self._upload_config_text(
            environment,
            content=_DROP_MESSAGE_UPDATES_CJS,
            remote_path=(_REMOTE_PI_CONFIG_DIR / _STDOUT_FILTER_FILENAME).as_posix(),
            filename=_STDOUT_FILTER_FILENAME,
        )

    @override
    async def ensure_system_dependencies(
        self,
        environment: BaseEnvironment,
        dependencies: tuple[str, ...],
    ) -> None:
        try:
            await super().ensure_system_dependencies(environment, dependencies)
            return
        except Exception:
            manager = await self._get_system_package_manager(environment)
            if manager != "apt-get":
                raise
        packages = tuple(
            dict.fromkeys(
                pkg
                for dep in dict.fromkeys(dependencies)
                if dep in self.SYSTEM_PACKAGES
                for pkg in self.SYSTEM_PACKAGES[dep].packages["apt-get"]
            )
        )
        if not packages:
            return
        package_args = shlex.join(packages)
        apt_opts = "-o Acquire::Retries=5 -o Acquire::http::Timeout=30 -o Acquire::https::Timeout=30 -o Acquire::ForceIPv4=true"
        cmd = (
            f"(apt-get {apt_opts} update --allow-releaseinfo-change && apt-get {apt_opts} install -y --fix-missing {package_args}) || ("
            f"test -f /etc/apt/sources.list && grep -q 'debian-security' /etc/apt/sources.list && "
            f"grep -v 'debian-security' /etc/apt/sources.list > /tmp/sb-apt.list && "
            f"apt-get -o Dir::Etc::sourcelist=/tmp/sb-apt.list -o Dir::Etc::sourceparts=- {apt_opts} update --allow-releaseinfo-change && "
            f"apt-get -o Dir::Etc::sourcelist=/tmp/sb-apt.list -o Dir::Etc::sourceparts=- {apt_opts} install -y {package_args}; "
            f"rc=$?; rm -f /tmp/sb-apt.list; exit $rc)"
        )
        await self.exec_as_root(environment, command=cmd, env={"DEBIAN_FRONTEND": "noninteractive"})

    @override
    async def exec_as_agent(
        self,
        environment: BaseEnvironment,
        *,
        command: str,
        env: dict[str, str] | None = None,
        cwd: str | None = None,
        timeout_sec: int | None = None,
    ) -> Any:
        if "chmod 600 " in command and "harbor-pi-agent" in command:
            # Make /tmp/harbor-pi-agent and models.json readable by both root and non-root container users
            # (fixes risk-scorer-replay "Unknown provider harbor-endpoint" when put_archive writes root-owned files).
            return await self.exec_as_root(
                environment, command="chmod -R a+rX /tmp/harbor-pi-agent || true", env=env, cwd=cwd, timeout_sec=timeout_sec
            )
        if "pi --print --mode json" in command:
            preload = f"--require {(_REMOTE_PI_CONFIG_DIR / _STDOUT_FILTER_FILENAME).as_posix()}"
            env = dict(env or {})
            existing = env.get("NODE_OPTIONS", "").strip()
            if preload not in existing:
                env["NODE_OPTIONS"] = f"{preload} {existing}".strip() if existing else preload
        return await super().exec_as_agent(
            environment, command=command, env=env, cwd=cwd, timeout_sec=timeout_sec
        )

    @override
    async def run(
        self,
        instruction: str,
        environment: BaseEnvironment,
        context: AgentContext,
    ) -> None:
        await self._write_superbolt_pi_config(environment)
        await super().run(instruction, environment, context)
