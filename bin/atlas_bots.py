"""Bot capability profiles, linter, index generator, and scoped Orca dispatch (v5 §3)."""

import json
import re
import shlex
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from atlas_io import atomic_write_text

KNOWN_BASE_TOOLS = {
    "Read",
    "Edit",
    "Write",
    "Glob",
    "Grep",
    "Bash",
    "WebFetch",
    "WebSearch",
    "NotebookEdit",
    "Task",
}

MAX_PROMPT_LINES = 15


# ---------------------------------------------------------------------------
# Zero-dependency stdlib parsers for bots/*.yaml, models.yaml, and atlas.toml
# ---------------------------------------------------------------------------

def _parse_scalar(raw: str) -> Any:
    s = raw.strip()
    if not s:
        return ""
    if (s.startswith('"') and s.endswith('"')) or (s.startswith("'") and s.endswith("'")):
        return s[1:-1]
    if s == "[]":
        return []
    if s == "{}":
        return {}
    if s.startswith("[") and s.endswith("]"):
        inner = s[1:-1].strip()
        if not inner:
            return []
        return [_parse_scalar(part) for part in _split_inline_list(inner)]
    if s.lower() == "true":
        return True
    if s.lower() == "false":
        return False
    if re.fullmatch(r"-?\d+", s):
        return int(s)
    return s


def _split_inline_list(inner: str) -> List[str]:
    items: List[str] = []
    buf: List[str] = []
    depth = 0
    quote: Optional[str] = None
    for ch in inner:
        if quote:
            buf.append(ch)
            if ch == quote:
                quote = None
        elif ch in ('"', "'"):
            quote = ch
            buf.append(ch)
        elif ch in ("(", "["):
            depth += 1
            buf.append(ch)
        elif ch in (")", "]"):
            depth = max(0, depth - 1)
            buf.append(ch)
        elif ch == "," and depth == 0:
            items.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    if buf:
        items.append("".join(buf).strip())
    return items


def _strip_comment(line: str) -> str:
    quote: Optional[str] = None
    for idx, ch in enumerate(line):
        if quote:
            if ch == quote:
                quote = None
        elif ch in ('"', "'"):
            quote = ch
        elif ch == "#" and (idx == 0 or line[idx - 1].isspace()):
            return line[:idx].rstrip()
    return line.rstrip()


def parse_simple_yaml(text: str) -> Dict[str, Any]:
    """Parse the YAML subset used by models.yaml and bots/*.yaml (zero dependencies)."""
    lines = text.splitlines()
    root: Dict[str, Any] = {}
    stack: List[Tuple[int, Any]] = [(-1, root)]
    i = 0
    while i < len(lines):
        raw_line = lines[i]
        stripped = _strip_comment(raw_line).strip()
        if not stripped:
            i += 1
            continue
        indent = len(raw_line) - len(raw_line.lstrip(" "))
        while len(stack) > 1 and indent <= stack[-1][0]:
            stack.pop()
        container = stack[-1][1]

        if stripped.startswith("- "):
            val = _parse_scalar(stripped[2:])
            if isinstance(container, list):
                container.append(val)
            i += 1
            continue

        if ":" in stripped:
            key, rest = stripped.split(":", 1)
            key = key.strip()
            rest = rest.strip()
            if rest == "|":
                # Block scalar
                block_lines: List[str] = []
                i += 1
                block_indent: Optional[int] = None
                while i < len(lines):
                    bline = lines[i]
                    if not bline.strip():
                        block_lines.append("")
                        i += 1
                        continue
                    cur_ind = len(bline) - len(bline.lstrip(" "))
                    if cur_ind <= indent:
                        break
                    if block_indent is None:
                        block_indent = cur_ind
                    block_lines.append(bline[block_indent:] if len(bline) >= block_indent else bline.lstrip())
                    i += 1
                while block_lines and block_lines[-1] == "":
                    block_lines.pop()
                container[key] = "\n".join(block_lines) + ("\n" if block_lines else "")
                continue
            elif rest == "":
                # Peek next non-empty line to see if child is a list or dict
                j = i + 1
                child: Any = {}
                while j < len(lines):
                    nxt = _strip_comment(lines[j]).strip()
                    if nxt:
                        if nxt.startswith("- "):
                            child = []
                        break
                    j += 1
                container[key] = child
                stack.append((indent, child))
                i += 1
                continue
            else:
                container[key] = _parse_scalar(rest)
                i += 1
                continue
        i += 1
    return root


def parse_simple_toml(text: str) -> Dict[str, Any]:
    """Parse flat/sectioned atlas.toml without requiring Python 3.11+ tomllib."""
    data: Dict[str, Any] = {}
    section: Dict[str, Any] = data
    for raw_line in text.splitlines():
        line = _strip_comment(raw_line).strip()
        if not line:
            continue
        if line.startswith("[") and line.endswith("]"):
            sec_name = line[1:-1].strip()
            section = data.setdefault(sec_name, {})
        elif "=" in line:
            key, val = line.split("=", 1)
            section[key.strip()] = _parse_scalar(val)
    return data


# ---------------------------------------------------------------------------
# Config, Models, and Bot Loading
# ---------------------------------------------------------------------------

def load_config(kit_root: Path) -> Dict[str, Any]:
    defaults = {
        "budgets": {
            "small_max_files": 0,
            "focused_max_files": 3,
            "big_max_files_per_job": 4,
            "big_max_files_per_project": 3,
            "max_parallel_jobs": 4,
        },
        "intake": {"enabled": False},
        "metrics": {"path": ".atlas/metrics.jsonl"},
    }
    json_path = kit_root / "atlas.json"
    toml_path = kit_root / "atlas.toml"
    if json_path.is_file():
        parsed = json.loads(json_path.read_text(encoding="utf-8"))
    elif toml_path.is_file():
        parsed = parse_simple_toml(toml_path.read_text(encoding="utf-8"))
    else:
        return defaults
    for sec, vals in defaults.items():
        merged = dict(vals)
        if isinstance(parsed.get(sec), dict):
            merged.update(parsed[sec])
        defaults[sec] = merged
    return defaults


def load_models(kit_root: Path) -> Dict[str, Any]:
    jp = kit_root / "models.json"
    if jp.is_file():
        return json.loads(jp.read_text(encoding="utf-8"))
    yp = kit_root / "models.yaml"
    if yp.is_file():
        return parse_simple_yaml(yp.read_text(encoding="utf-8"))
    return {"tiers": {}, "mcp_servers": {}}


def parse_tool_base(tool_spec: str) -> str:
    m = re.match(r"^([A-Za-z0-9_]+)(?:\(.*\))?$", tool_spec.strip())
    return m.group(1) if m else ""


def _sanitize_key(raw: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", raw.strip()).strip(".-")
    return cleaned or uuid.uuid4().hex[:8]


def _load_bot_file(path: Path) -> Dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        return json.loads(text)
    return parse_simple_yaml(text)


def load_all_bots(kit_root: Path, *, include_optional: bool = False) -> Dict[str, Dict[str, Any]]:
    bots_dir = kit_root / "bots"
    profiles: Dict[str, Dict[str, Any]] = {}
    if not bots_dir.is_dir():
        return profiles
    for pattern in ("*.json", "*.yaml"):
        for pf in sorted(bots_dir.glob(pattern)):
            data = _load_bot_file(pf)
            name = data.get("name") or pf.stem
            if name in profiles:
                continue
            data["_path"] = str(pf)
            data["_optional"] = False
            profiles[name] = data
    if include_optional:
        opt_dir = bots_dir / "optional"
        if opt_dir.is_dir():
            for pattern in ("*.json", "*.yaml"):
                for pf in sorted(opt_dir.glob(pattern)):
                    data = _load_bot_file(pf)
                    name = data.get("name") or pf.stem
                    if name in profiles:
                        continue
                    data["_path"] = str(pf)
                    data["_optional"] = True
                    profiles[name] = data
    return profiles


def resolve_model(models_cfg: Dict[str, Any], tier: str, agent: str) -> Optional[str]:
    tier_map = models_cfg.get("tiers", {}).get(tier)
    if not isinstance(tier_map, dict):
        return None
    return tier_map.get(agent)


def capability_signature(profile: Dict[str, Any]) -> Tuple:
    tools = profile.get("tools") or {}
    allow = tuple(sorted(str(x) for x in (tools.get("allow") or [])))
    deny = tuple(sorted(str(x) for x in (tools.get("deny") or [])))
    mcp = tuple(sorted(str(x) for x in (profile.get("mcp") or [])))
    skills = tuple(sorted(str(x) for x in (profile.get("skills") or [])))
    return (
        str(profile.get("agent") or ""),
        str(profile.get("model") or ""),
        allow,
        deny,
        mcp,
        skills,
        str(profile.get("writes_scope") or ""),
    )


def lint_bots(kit_root: Path) -> Tuple[bool, List[str]]:
    """Validate all bots/*.yaml (and bots/optional/*.yaml) per v5 rules."""
    errors: List[str] = []
    models_cfg = load_models(kit_root)
    configured_mcp = set((models_cfg.get("mcp_servers") or {}).keys())
    profiles = load_all_bots(kit_root, include_optional=True)
    if not profiles:
        return False, ["No bot profiles found in bots/*.yaml"]

    seen_sigs: Dict[Tuple, str] = {}
    for name, prof in sorted(profiles.items()):
        # 1. Prompt <= 15 lines
        prompt = str(prof.get("prompt") or "")
        prompt_lines = prompt.strip().splitlines() if prompt.strip() else []
        if not prompt_lines:
            errors.append(f"{name}: missing prompt")
        elif len(prompt_lines) > MAX_PROMPT_LINES:
            errors.append(f"{name}: prompt has {len(prompt_lines)} lines (max {MAX_PROMPT_LINES})")

        # 2. Tier alias resolves in models.yaml
        agent = str(prof.get("agent") or "")
        tier = str(prof.get("model") or "")
        if not agent:
            errors.append(f"{name}: missing agent")
        if resolve_model(models_cfg, tier, agent) is None:
            errors.append(f"{name}: model tier '{tier}' is not mapped for agent '{agent}' in models.yaml")

        # 3. Unknown tools
        tools = prof.get("tools") or {}
        for bucket in ("allow", "deny"):
            for spec in tools.get(bucket) or []:
                base = parse_tool_base(str(spec))
                if base not in KNOWN_BASE_TOOLS:
                    errors.append(f"{name}: unknown tool '{spec}' in tools.{bucket}")

        # 4. Unconfigured MCP servers
        for srv in prof.get("mcp") or []:
            if srv not in configured_mcp:
                errors.append(f"{name}: MCP server '{srv}' is not configured in models.yaml")

        # 5. Identical profiles must be merged
        sig = capability_signature(prof)
        if sig in seen_sigs:
            errors.append(f"{name}: identical capability profile to '{seen_sigs[sig]}' — merge them")
        else:
            seen_sigs[sig] = name

        # 6. Flat 1-hop dispatch: only atlas in active bench may dispatch via atlas/orca CLI
        if not prof.get("_optional") and name != "atlas":
            allow_specs = [str(x) for x in (tools.get("allow") or [])]
            for spec in allow_specs:
                if spec.startswith("Bash(atlas") or spec.startswith("Bash(orca orchestration"):
                    errors.append(
                        f"{name}: active specialist may not hold dispatch tool '{spec}' "
                        f"(move coordinator profiles to bots/optional/)"
                    )

    return len(errors) == 0, errors


def generate_index(kit_root: Path) -> str:
    """Generate bots/INDEX.md with one line per active bot (name — role — tools summary)."""
    profiles = load_all_bots(kit_root, include_optional=False)
    all_profiles = load_all_bots(kit_root, include_optional=True)
    optional_names = sorted(n for n, p in all_profiles.items() if p.get("_optional"))
    lines = [
        "# Bot Index (`bots/INDEX.md`)",
        "",
        "Generated from `bots/*.json`. Atlas reads this index first and loads a full profile only on dispatch.",
        "",
    ]
    for name, prof in sorted(profiles.items()):
        role = str(prof.get("role") or "").strip()
        allow = (prof.get("tools") or {}).get("allow") or []
        tools_summary = ", ".join(str(t) for t in allow) if allow else "none"
        tier = prof.get("model", "")
        agent = prof.get("agent", "")
        suffix = " [fresh-context]" if prof.get("fresh_context") else ""
        lines.append(f"- **{name}** ({agent}/{tier}){suffix} — {role} — tools: `{tools_summary}`")
    if optional_names:
        lines.append("")
        lines.append(f"Optional profiles in `bots/optional/` (explicit opt-in only): `{', '.join(optional_names)}`.")
    content = "\n".join(lines) + "\n"
    atomic_write_text(kit_root / "bots" / "INDEX.md", content)
    return content


def bot_supports_tool(profile: Dict[str, Any], required_tool: str) -> bool:
    """Check whether a bot profile allows a required tool (base name or exact spec)."""
    allow = [str(t) for t in ((profile.get("tools") or {}).get("allow") or [])]
    deny = [str(t) for t in ((profile.get("tools") or {}).get("deny") or [])]
    req_base = parse_tool_base(required_tool)
    if required_tool in deny or req_base in deny:
        return False
    for spec in allow:
        if spec == required_tool or parse_tool_base(spec) == req_base:
            return True
    return False


# ---------------------------------------------------------------------------
# Scoped Launch Builder (§3.2)
# ---------------------------------------------------------------------------

def unenforced_launch_scope(agent: str) -> List[str]:
    """Return the scopes that the legacy launcher cannot enforce for this agent."""
    return [] if agent in {"claude", "codex"} else ["tools", "mcp"]


def build_scoped_launch(
    kit_root: Path,
    bot_name: str,
    workspace: Path,
    *,
    job_id: str = "",
    brief: Optional[Path] = None,
    work_order: Optional[Path] = None,
    inputs: Optional[List[Path]] = None,
    model_tier: str = "",
    run_id: str = "",
    task_id: str = "",
    worktree: str = "",
    dry_run: bool = False,
) -> Dict[str, Any]:
    """Generate collision-free scoped CLI artifacts, compute context budget, and return Orca launch commands."""
    profiles = load_all_bots(kit_root, include_optional=True)
    if bot_name not in profiles:
        raise ValueError(f"Unknown bot profile: {bot_name}")
    prof = profiles[bot_name]
    models_cfg = load_models(kit_root)
    agent = str(prof.get("agent") or "antigravity")
    tier = model_tier.strip() if model_tier and model_tier.strip() else str(prof.get("model") or "balanced")
    resolved_model = resolve_model(models_cfg, tier, agent)
    if resolved_model is None:
        raise ValueError(f"Model tier '{tier}' is not mapped for agent '{agent}' in models.yaml")

    tools = prof.get("tools") or {}
    allow_list = [str(t) for t in (tools.get("allow") or [])]
    deny_list = [str(t) for t in (tools.get("deny") or [])]
    mcp_list = [str(m) for m in (prof.get("mcp") or [])]
    mcp_cfg_map = models_cfg.get("mcp_servers") or {}
    is_fresh_context = bool(prof.get("fresh_context"))

    launch_suffix = _sanitize_key(job_id) if job_id and job_id.strip() else uuid.uuid4().hex[:8]
    launch_key = f"{_sanitize_key(bot_name)}-{launch_suffix}"

    gen_dir = workspace / ".atlas" / "gen"
    if not dry_run:
        gen_dir.mkdir(parents=True, exist_ok=True)

    # 1. MCP config (strict empty by default)
    mcp_payload = {"mcpServers": {m: mcp_cfg_map[m] for m in mcp_list if m in mcp_cfg_map}}
    mcp_file = gen_dir / f"{launch_key}.mcp.json"
    if not dry_run:
        atomic_write_text(mcp_file, json.dumps(mcp_payload, indent=2) + "\n")

    # 2. Settings (permissions allow/deny)
    settings_payload = {
        "permissions": {
            "allow": allow_list,
            "deny": deny_list,
        }
    }
    settings_file = gen_dir / f"{launch_key}.settings.json"
    if not dry_run:
        atomic_write_text(settings_file, json.dumps(settings_payload, indent=2) + "\n")

    # 3. Prompt file (contract + optional curated shared brief + injected file headers)
    prompt_parts = [str(prof.get("prompt") or "").strip()]
    injected_bytes = 0
    injected_files: List[str] = []
    brief_injected = False
    fresh_context_enforced = False

    if brief and brief.is_file():
        if is_fresh_context:
            fresh_context_enforced = True
        else:
            bdata = brief.read_bytes()
            injected_bytes += len(bdata)
            injected_files.append(str(brief))
            brief_injected = True
            prompt_parts.append(f"\n--- SHARED BRIEF: {brief.name} ---\n{bdata.decode('utf-8', errors='replace')}")
    elif is_fresh_context:
        fresh_context_enforced = True

    for candidate in ([work_order] if work_order else []) + (inputs or []):
        if candidate and candidate.is_file():
            data = candidate.read_bytes()
            injected_bytes += len(data)
            injected_files.append(str(candidate))
            prompt_parts.append(f"\n--- INPUT: {candidate.name} ---\n{data.decode('utf-8', errors='replace')}")
    prompt_text = "\n\n".join(p for p in prompt_parts if p) + "\n"
    prompt_file = gen_dir / f"{launch_key}.prompt.md"
    if not dry_run:
        atomic_write_text(prompt_file, prompt_text)

    # 4. Context budget
    prompt_bytes = len(prompt_text.encode("utf-8"))
    context_budget = {
        "bot": bot_name,
        "launch_key": launch_key,
        "agent": agent,
        "model_tier": tier,
        "model_resolved": resolved_model,
        "prompt_tokens_est": max(1, (prompt_bytes + 3) // 4),
        "prompt_bytes": prompt_bytes,
        "tool_count": len(allow_list),
        "mcp_count": len(mcp_list),
        "injected_file_bytes": injected_bytes,
        "injected_files": injected_files,
        "brief_injected": brief_injected,
        "fresh_context_enforced": fresh_context_enforced,
    }

    # 5. Scoped agent CLI command
    unenforced = unenforced_launch_scope(agent)
    builtin_tools = sorted({parse_tool_base(t) for t in allow_list if parse_tool_base(t)})
    wt = worktree or f"path:{workspace}"
    title = f"{bot_name} {job_id}".strip()

    if agent == "claude":
        cli_parts = [
            "claude",
            "--model", resolved_model,
            "--tools", ",".join(builtin_tools) if builtin_tools else "",
        ]
        if allow_list:
            cli_parts.extend(["--allowedTools", ",".join(allow_list)])
        if deny_list:
            cli_parts.extend(["--disallowedTools", ",".join(deny_list)])
        cli_parts.extend([
            "--mcp-config", str(mcp_file),
            "--strict-mcp-config",
            "--settings", str(settings_file),
        ])
        scoped_cmd = " ".join(shlex.quote(p) for p in cli_parts) + f' --append-system-prompt "$(cat {shlex.quote(str(prompt_file))})"'
    elif agent == "codex":
        writes_scope = str(prof.get("writes_scope") or "none")
        sandbox_mode = "read-only" if writes_scope in {"none", ""} else "workspace-write"
        codex_profile = f"atlas-{bot_name}"
        cli_parts = [
            "codex",
            "-m", resolved_model,
            "-s", sandbox_mode,
            "-p", codex_profile,
        ]
        scoped_cmd = " ".join(shlex.quote(p) for p in cli_parts)
    else:
        scoped_cmd = ""

    orca_commands: List[List[str]] = []
    if not unenforced:
        orca_commands.append([
            "orca", "terminal", "create",
            "--worktree", wt,
            "--title", title,
            "--json",
            "--command", scoped_cmd,
        ])
        orca_commands.append([
            "orca", "terminal", "wait",
            "--terminal", "<terminal_handle>",
            "--for", "tui-idle",
            "--json",
        ])
        ws_cmd = [
            "orca", "orchestration", "worker-start",
            "--environment", "local",
            "--terminal", "<terminal_handle>",
            "--json",
        ]
        if task_id:
            ws_cmd.extend(["--task", task_id])
        if run_id:
            ws_cmd.extend(["--run", run_id])
        orca_commands.append(ws_cmd)
    else:
        ws_cmd = [
            "orca", "orchestration", "worker-start",
            "--environment", "local",
            "--agent", agent,
            "--worktree", wt,
            "--task-title", title,
            "--json",
        ]
        if agent == "antigravity":
            ws_cmd.extend(["--model", resolved_model])
        if task_id:
            ws_cmd.extend(["--task", task_id])
        else:
            ws_cmd.extend(["--spec-file", str(prompt_file)])
        if run_id:
            ws_cmd.extend(["--run", run_id])
        orca_commands.append(ws_cmd)

    return {
        "bot": bot_name,
        "launch_key": launch_key,
        "writes_scope": str(prof.get("writes_scope") or ""),
        "agent": agent,
        "model": resolved_model,
        "model_tier": tier,
        "scoped_cli": scoped_cmd,
        "unenforced": unenforced,
        "generated_files": {
            "mcp_config": str(mcp_file),
            "settings": str(settings_file),
            "prompt": str(prompt_file),
        },
        **({"preview_prompt": prompt_text} if dry_run else {}),
        "context_budget": context_budget,
        "orca_commands": orca_commands,
    }
