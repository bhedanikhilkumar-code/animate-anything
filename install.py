#!/usr/bin/env python3
"""Universal installer for the 6 animate-anything Agent Skills & MCP servers.

Works on Windows, macOS, and Linux with Python 3 standard library only.
Pure ASCII console output so it never hits cp1252 encoding errors on Windows.

Supports:
  - 6 Agent Skills (agentskills.io standard)
  - Local zero-dependency MCP server: `animate-anything` (~/.animate-anything/mcp_server.py)
  - Remote MCP server: `higgsfield` (https://mcp.higgsfield.ai/mcp, for /zachdfilms)
  - Automatic dependency setup: Playwright, Chromium (if needed), and imageio-ffmpeg
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path
from typing import Any

REPO_OWNER = "bhedanikhilkumar-code"
REPO_NAME = "animate-anything"
LOCAL_MCP_NAME = "animate-anything"
DEFAULT_MCP_NAME = "higgsfield"
DEFAULT_MCP_URL = "https://mcp.higgsfield.ai/mcp"

REPO_ROOT = Path(__file__).resolve().parent
SKILLS_SRC = REPO_ROOT / "skills"
SKILL_NAMES = [
    "breakdown",
    "graph",
    "map-route",
    "minimal-graphics",
    "stick-figure",
    "zachdfilms",
]

# Maps platform key -> (display name, global relative path, project relative path, detection hints)
PLATFORMS: dict[str, tuple[str, str, str, list[str]]] = {
    "agents": (
        "Universal (agentskills.io standard)",
        ".agents/skills",
        ".agents/skills",
        [".agents"],
    ),
    "antigravity": (
        "Google Antigravity",
        ".gemini/config/skills",
        ".agents/skills",
        [".gemini/config", ".gemini/antigravity"],
    ),
    "opencode": (
        "OpenCode",
        ".config/opencode/skills",
        ".opencode/skills",
        [".config/opencode"],
    ),
    "pi": (
        "Pi Coding Agent",
        ".pi/agent/skills",
        ".pi/skills",
        [".pi/agent", ".pi"],
    ),
    "kiro": (
        "Kiro (IDE & CLI)",
        ".kiro/skills",
        ".kiro/skills",
        [".kiro"],
    ),
    "kilo": (
        "Kilo Code",
        ".kilo/skills",
        ".kilo/skills",
        [".kilo", ".config/kilo"],
    ),
    "kilocode": (
        "Kilo Code (legacy path)",
        ".kilocode/skills",
        ".kilocode/skills",
        [".kilocode"],
    ),
    "copilot": (
        "VS Code / GitHub Copilot",
        ".copilot/skills",
        ".github/skills",
        [".copilot", ".vscode"],
    ),
    "claude": (
        "Claude Code",
        ".claude/skills",
        ".claude/skills",
        [".claude"],
    ),
    "codex": (
        "OpenAI Codex",
        ".codex/skills",
        ".agents/skills",
        [".codex"],
    ),
    "cursor": (
        "Cursor",
        ".cursor/skills",
        ".cursor/skills",
        [".cursor"],
    ),
    "windsurf": (
        "Windsurf",
        ".windsurf/skills",
        ".windsurf/skills",
        [".windsurf", ".codeium/windsurf"],
    ),
    "gemini": (
        "Gemini CLI",
        ".gemini/skills",
        ".gemini/skills",
        [".gemini"],
    ),
}

DETECT_COMMANDS = {
    "antigravity": ["agy"],
    "opencode": ["opencode"],
    "pi": ["pi"],
    "kiro": ["kiro", "kiro-cli"],
    "kilo": ["kilo"],
    "copilot": ["code", "gh"],
    "claude": ["claude"],
    "codex": ["codex"],
    "cursor": ["cursor"],
    "windsurf": ["windsurf"],
    "gemini": ["gemini"],
}

# MCP configuration specs per platform and scope.
# Format: (relative_path, fmt, container_key, remote_style, stdio_style, alt_jsonc_rel, note)
MCP_CONFIGS: dict[str, dict[str, tuple[str, str, str, str, str, str | None, str | None]]] = {
    "antigravity": {
        "global": (
            ".gemini/config/mcp_config.json",
            "json",
            "mcpServers",
            "serverUrl",
            "plain",
            None,
            "Open Plugins -> MCP Servers -> reload/authenticate 'higgsfield' if using /zachdfilms.",
        ),
    },
    "opencode": {
        "global": (
            ".config/opencode/opencode.json",
            "json",
            "mcp",
            "type_remote",
            "type_local_array",
            ".config/opencode/opencode.jsonc",
            "Run `opencode mcp list` (and `opencode mcp auth higgsfield` for /zachdfilms).",
        ),
        "project": (
            "opencode.json",
            "json",
            "mcp",
            "type_remote",
            "type_local_array",
            "opencode.jsonc",
            "Run `opencode mcp list` (and `opencode mcp auth higgsfield` for /zachdfilms).",
        ),
    },
    "pi": {
        "global": (
            ".pi/agent/mcp.json",
            "json",
            "mcpServers",
            "url",
            "plain",
            None,
            "Requires an MCP adapter extension (e.g. pi-mcp-adapter) to load mcp.json.",
        ),
        "project": (
            ".pi/mcp.json",
            "json",
            "mcpServers",
            "url",
            "plain",
            None,
            "Requires an MCP adapter extension (e.g. pi-mcp-adapter) to load mcp.json.",
        ),
    },
    "kiro": {
        "global": (
            ".kiro/settings/mcp.json",
            "json",
            "mcpServers",
            "url",
            "plain",
            None,
            "Reload Kiro to load 'animate-anything' (and sign in to 'higgsfield' for /zachdfilms).",
        ),
        "project": (
            ".kiro/settings/mcp.json",
            "json",
            "mcpServers",
            "url",
            "plain",
            None,
            "Reload Kiro to load 'animate-anything' (and sign in to 'higgsfield' for /zachdfilms).",
        ),
    },
    "kilo": {
        "global": (
            ".config/kilo/kilo.json",
            "json",
            "mcp",
            "type_remote",
            "type_local_array",
            ".config/kilo/kilo.jsonc",
            "Open Settings -> MCP Servers in Kilo Code to verify/connect.",
        ),
        "project": (
            "kilo.json",
            "json",
            "mcp",
            "type_remote",
            "type_local_array",
            "kilo.jsonc",
            "Open Settings -> MCP Servers in Kilo Code to verify/connect.",
        ),
    },
    "kilocode": {
        "project": (
            ".kilocode/mcp.json",
            "json",
            "mcpServers",
            "type_streamable",
            "plain",
            None,
            "Reload VS Code window and check Agent Behaviour -> MCP Servers.",
        ),
    },
    "copilot": {
        "global": (
            ".copilot/mcp-config.json",
            "json",
            "mcpServers",
            "type_http",
            "copilot_local",
            None,
            "Copilot CLI global config. For VS Code workspace use `--scope project`.",
        ),
        "project": (
            ".vscode/mcp.json",
            "json",
            "servers",
            "type_http",
            "type_stdio",
            None,
            "VS Code workspace MCP config. Run 'MCP: List Servers' to start.",
        ),
    },
    "claude": {
        "global": (
            ".claude.json",
            "json",
            "mcpServers",
            "type_http",
            "type_stdio",
            None,
            "Start Claude Code and run `/mcp` to verify (and sign in to 'higgsfield').",
        ),
        "project": (
            ".mcp.json",
            "json",
            "mcpServers",
            "type_http",
            "type_stdio",
            None,
            "Start Claude Code and run `/mcp` to verify (and sign in to 'higgsfield').",
        ),
    },
    "codex": {
        "global": (
            ".codex/config.toml",
            "toml",
            "mcp_servers",
            "url",
            "toml_stdio",
            None,
            "Run `codex mcp list` (and `codex mcp login higgsfield` for /zachdfilms).",
        ),
        "project": (
            ".codex/config.toml",
            "toml",
            "mcp_servers",
            "url",
            "toml_stdio",
            None,
            "Run `codex mcp list` (and `codex mcp login higgsfield` for /zachdfilms).",
        ),
    },
    "cursor": {
        "global": (
            ".cursor/mcp.json",
            "json",
            "mcpServers",
            "url",
            "plain",
            None,
            "Open Cursor Settings -> MCP to refresh & authenticate.",
        ),
        "project": (
            ".cursor/mcp.json",
            "json",
            "mcpServers",
            "url",
            "plain",
            None,
            "Open Cursor Settings -> MCP to refresh & authenticate.",
        ),
    },
    "windsurf": {
        "global": (
            ".codeium/windsurf/mcp_config.json",
            "json",
            "mcpServers",
            "serverUrl",
            "plain",
            None,
            "Open Windsurf MCP settings to refresh & authenticate.",
        ),
    },
    "gemini": {
        "global": (
            ".gemini/settings.json",
            "json",
            "mcpServers",
            "httpUrl",
            "plain",
            None,
            "Run `/mcp` in Gemini CLI to verify & authenticate.",
        ),
        "project": (
            ".gemini/settings.json",
            "json",
            "mcpServers",
            "httpUrl",
            "plain",
            None,
            "Run `/mcp` in Gemini CLI to verify & authenticate.",
        ),
    },
}


def _venv_python(venv_dir: Path) -> Path:
    if os.name == "nt":
        return venv_dir / "Scripts" / "python.exe"
    return venv_dir / "bin" / "python"


def _preferred_python(home: Path) -> str:
    venv_py = _venv_python(home / ".animate-skills")
    if venv_py.is_file():
        return str(venv_py)
    return sys.executable


def detect_platforms(home: Path) -> list[str]:
    found = ["agents"]  # Always include the cross-platform standard directory
    for key, (_, _, _, hints) in PLATFORMS.items():
        if key == "agents":
            continue
        if any((home / h).exists() for h in hints):
            found.append(key)
            continue
        if any(shutil.which(cmd) for cmd in DETECT_COMMANDS.get(key, [])):
            found.append(key)
    return found


def expand_target_keys(raw_targets: list[str], home: Path) -> list[str]:
    selected: list[str] = []
    for item in raw_targets:
        for part in item.split(","):
            name = part.strip().lower()
            if not name:
                continue
            if name == "all":
                selected.extend(PLATFORMS.keys())
            elif name == "detected":
                selected.extend(detect_platforms(home))
            elif name == "vscode":
                selected.append("copilot")
            elif name in PLATFORMS:
                selected.append(name)
            else:
                valid = ", ".join(sorted(list(PLATFORMS.keys()) + ["vscode", "detected", "all"]))
                raise SystemExit(f"Unknown target '{name}'. Valid targets: {valid}")
    return list(dict.fromkeys(selected))


def resolve_targets(
    raw_targets: list[str], scope: str, home: Path, project_dir: Path
) -> list[tuple[Path, list[str]]]:
    dest_map: dict[Path, list[str]] = {}
    base = home if scope == "global" else project_dir
    for key in expand_target_keys(raw_targets, home):
        label, global_rel, project_rel, _ = PLATFORMS[key]
        rel = global_rel if scope == "global" else project_rel
        dest = (base / rel).resolve()
        dest_map.setdefault(dest, []).append(label)
    return list(dest_map.items())


def install_skill(src: Path, dst: Path, use_symlink: bool, dry_run: bool) -> None:
    if dst.exists() or dst.is_symlink():
        if dry_run:
            print(f"    [replace] {dst}")
        else:
            if dst.is_symlink() or dst.is_file():
                dst.unlink()
            else:
                shutil.rmtree(dst)
    if dry_run:
        action = "symlink" if use_symlink else "copy"
        print(f"    [{action}] {dst} <- {src}")
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    if use_symlink:
        os.symlink(src, dst, target_is_directory=True)
    else:
        shutil.copytree(src, dst)
    print(f"    [installed] {dst}")


def remove_skill(dst: Path, dry_run: bool) -> None:
    if not (dst.exists() or dst.is_symlink()):
        return
    if dry_run:
        print(f"    [remove] {dst}")
        return
    if dst.is_symlink() or dst.is_file():
        dst.unlink()
    else:
        shutil.rmtree(dst)
    print(f"    [removed] {dst}")


def install_local_mcp_runtime(home: Path, dry_run: bool) -> Path:
    """Copy mcp_server.py, skills/, tools/, and LICENSE to ~/.animate-anything/."""
    dest = (home / ".animate-anything").resolve()
    server_src = REPO_ROOT / "mcp_server.py"
    if not server_src.is_file():
        raise SystemExit(f"Local MCP server not found at {server_src}")

    if dest == REPO_ROOT.resolve():
        print(f"\nLocal MCP runtime already in place: {dest}")
        return dest / "mcp_server.py"

    print(f"\nInstalling local MCP server runtime -> {dest}")
    if dry_run:
        print(f"  [copy] {dest / 'mcp_server.py'}")
        print(f"  [copy] {dest / 'skills'}")
        print(f"  [copy] {dest / 'tools'}")
        return dest / "mcp_server.py"

    dest.mkdir(parents=True, exist_ok=True)
    shutil.copy2(server_src, dest / "mcp_server.py")
    if (REPO_ROOT / "LICENSE").is_file():
        shutil.copy2(REPO_ROOT / "LICENSE", dest / "LICENSE")

    for sub in ("skills", "tools"):
        src_dir = REPO_ROOT / sub
        dst_dir = dest / sub
        if src_dir.is_dir():
            if dst_dir.exists():
                shutil.rmtree(dst_dir)
            shutil.copytree(
                src_dir,
                dst_dir,
                ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
            )
    print("  [OK] Local MCP server ready (7 tools, 6 resources, zero extra deps)")
    return dest / "mcp_server.py"


def _build_remote_entry(entry_style: str, url: str) -> dict[str, Any]:
    if entry_style == "serverUrl":
        return {"serverUrl": url}
    if entry_style == "httpUrl":
        return {"httpUrl": url}
    if entry_style == "type_http":
        return {"type": "http", "url": url}
    if entry_style == "type_remote":
        return {"type": "remote", "url": url}
    if entry_style == "type_streamable":
        return {"type": "streamable-http", "url": url}
    return {"url": url}


def _build_stdio_entry(entry_style: str, python_exe: str, server_path: str) -> dict[str, Any]:
    if entry_style == "type_local_array":
        return {"type": "local", "command": [python_exe, server_path]}
    if entry_style == "type_stdio":
        return {"type": "stdio", "command": python_exe, "args": [server_path]}
    if entry_style == "copilot_local":
        return {"type": "local", "command": python_exe, "args": [server_path], "tools": ["*"]}
    return {"command": python_exe, "args": [server_path]}


def _backup_once(path: Path) -> None:
    if not path.is_file():
        return
    bak = path.with_suffix(path.suffix + ".bak")
    if not bak.exists():
        shutil.copy2(path, bak)


def _upsert_json_servers(
    path: Path,
    container_key: str,
    entries: dict[str, dict[str, Any]],
    remove_names: list[str],
    dry_run: bool,
) -> str:
    data: dict[str, Any] = {}
    if path.is_file():
        raw = path.read_text(encoding="utf-8")
        if raw.strip():
            try:
                parsed = json.loads(raw)
            except json.JSONDecodeError as exc:
                snippet = json.dumps({container_key: entries}, indent=2) if entries else ""
                extra = f" Add manually:\n{snippet}" if snippet else ""
                return f"skipped (invalid JSON or JSONC comments: {exc}).{extra}"
            if not isinstance(parsed, dict):
                return "skipped (existing JSON root is not an object)"
            data = parsed

    if remove_names:
        container = data.get(container_key)
        if not isinstance(container, dict):
            return "not present"
        removed = [n for n in remove_names if n in container]
        if not removed:
            return "not present"
        if dry_run:
            return f"would remove {', '.join(removed)}"
        _backup_once(path)
        for n in removed:
            del container[n]
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        return f"removed {', '.join(removed)}"

    existing_container = data.get(container_key)
    if existing_container is None:
        container: dict[str, Any] = {}
        data[container_key] = container
    elif isinstance(existing_container, dict):
        container = existing_container
    else:
        return f"skipped (existing '{container_key}' field is not an object)"

    changed = [name for name, entry in entries.items() if container.get(name) != entry]
    if not changed:
        return "already configured"

    if dry_run:
        return f"would configure {', '.join(changed)}"

    _backup_once(path)
    for name, entry in entries.items():
        container[name] = entry
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return f"configured {', '.join(changed)}"


def _upsert_toml_servers(
    path: Path,
    remote_entry: tuple[str, str] | None,
    stdio_entry: tuple[str, str, str] | None,
    remove_names: list[str],
    dry_run: bool,
) -> str:
    text = path.read_text(encoding="utf-8") if path.is_file() else ""

    def section_re(name: str) -> re.Pattern[str]:
        return re.compile(rf"(?ms)^\[mcp_servers\.{re.escape(name)}\][ \t]*\r?\n(.*?)(?=^\[|\Z)")

    if remove_names:
        removed: list[str] = []
        new_text = text
        for name in remove_names:
            pat = section_re(name)
            if pat.search(new_text):
                removed.append(name)
                new_text = pat.sub("", new_text)
        if not removed:
            return "not present"
        if dry_run:
            return f"would remove {', '.join(removed)}"
        _backup_once(path)
        new_text = new_text.rstrip()
        if new_text:
            new_text += "\n"
        path.write_text(new_text, encoding="utf-8")
        return f"removed {', '.join(removed)}"

    desired_blocks: list[tuple[str, str]] = []
    if stdio_entry:
        sname, py_exe, srv_path = stdio_entry
        desired_blocks.append(
            (
                sname,
                f"[mcp_servers.{sname}]\n"
                f"command = {json.dumps(py_exe)}\n"
                f"args = [{json.dumps(srv_path)}]\n",
            )
        )
    if remote_entry:
        rname, rurl = remote_entry
        desired_blocks.append(
            (
                rname,
                f"[mcp_servers.{rname}]\n"
                f"url = {json.dumps(rurl)}\n",
            )
        )

    new_text = text
    changed: list[str] = []
    for name, block in desired_blocks:
        pat = section_re(name)
        m = pat.search(new_text)
        if m:
            if m.group(0).strip() == block.strip():
                continue
            new_text = new_text[: m.start()] + block + "\n" + new_text[m.end() :]
            changed.append(name)
        else:
            sep = "" if (not new_text or new_text.endswith("\n\n")) else ("\n" if new_text.endswith("\n") else "\n\n")
            new_text = f"{new_text}{sep}{block}"
            changed.append(name)

    if not changed:
        return "already configured"
    if dry_run:
        return f"would configure {', '.join(changed)}"

    _backup_once(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(new_text.rstrip() + "\n", encoding="utf-8")
    return f"configured {', '.join(changed)}"


def configure_mcp(
    raw_targets: list[str],
    scope: str,
    home: Path,
    project_dir: Path,
    include_local: bool,
    local_server_path: Path | None,
    include_higgsfield: bool,
    higgsfield_url: str,
    dry_run: bool,
    remove: bool = False,
) -> int:
    server_names: list[str] = []
    if include_local:
        server_names.append(LOCAL_MCP_NAME)
    if include_higgsfield:
        server_names.append(DEFAULT_MCP_NAME)
    if not server_names:
        return 0

    action = "Removing" if remove else "Configuring"
    print(f"\n{action} MCP server(s) [{', '.join(server_names)}] (scope={scope}):")

    base = home if scope == "global" else project_dir
    python_exe = _preferred_python(home)
    seen_paths: set[Path] = set()
    had_warning = False
    configured_count = 0

    for key in expand_target_keys(raw_targets, home):
        if key == "agents":
            continue
        spec = MCP_CONFIGS.get(key, {}).get(scope)
        label = PLATFORMS[key][0]
        if not spec:
            print(f"  - {label}: no {scope}-scoped MCP config file (skip)")
            continue
        rel, fmt, container_key, remote_style, stdio_style, alt_jsonc_rel, note = spec
        path = (base / rel).resolve()
        if path in seen_paths:
            continue
        seen_paths.add(path)

        json_entries: dict[str, dict[str, Any]] = {}
        if include_local and local_server_path:
            json_entries[LOCAL_MCP_NAME] = _build_stdio_entry(
                stdio_style, python_exe, str(local_server_path)
            )
        if include_higgsfield:
            json_entries[DEFAULT_MCP_NAME] = _build_remote_entry(remote_style, higgsfield_url)

        if alt_jsonc_rel and not path.is_file():
            alt_path = (base / alt_jsonc_rel).resolve()
            if alt_path.is_file():
                snippet = json.dumps({container_key: json_entries}, indent=2)
                print(
                    f"  [WARN] {label}: detected {alt_path} (JSONC). Leaving untouched to "
                    f"preserve comments. Add manually:\n{snippet}"
                )
                had_warning = True
                continue

        if fmt == "toml":
            status = _upsert_toml_servers(
                path,
                (DEFAULT_MCP_NAME, higgsfield_url) if include_higgsfield else None,
                (LOCAL_MCP_NAME, python_exe, str(local_server_path))
                if (include_local and local_server_path)
                else None,
                remove_names=server_names if remove else [],
                dry_run=dry_run,
            )
        else:
            status = _upsert_json_servers(
                path,
                container_key,
                json_entries,
                remove_names=server_names if remove else [],
                dry_run=dry_run,
            )

        tag = "[WARN]" if status.startswith("skipped") else "[OK]"
        print(f"  {tag} {label}: {path} -> {status}")
        if status.startswith("skipped"):
            had_warning = True
        else:
            configured_count += 1
            if note and not remove and ("configured" in status):
                print(f"      Next: {note}")

    if not remove and configured_count > 0:
        if include_local:
            print(
                "\nLocal 'animate-anything' MCP server works 100% free & offline "
                "(5 local skills + map planning + postprocess + zachdfilms title overlay)."
            )
        if include_higgsfield:
            print(
                "Note: Remote 'higgsfield' MCP uses OAuth sign-in inside your tool "
                "(no secrets are stored in config files)."
            )
    if had_warning:
        print("Some MCP configs were skipped cleanly - see messages above.")
    return 0


def print_table() -> None:
    print(f"{'Target':<11} {'Global Skills':<26} {'Project Skills':<18} {'MCP Config (global / project)'}")
    print("-" * 112)
    for key, (_, g_rel, p_rel, _) in PLATFORMS.items():
        m = MCP_CONFIGS.get(key, {})
        mg = f"~/{m['global'][0]}" if "global" in m else "-"
        mp = f"./{m['project'][0]}" if "project" in m else "-"
        print(f"{key:<11} ~/{g_rel:<24} ./{p_rel:<16} {mg} | {mp}")


def _run_dep_check(python_exe: str, check_script: Path) -> dict[str, Any]:
    proc = subprocess.run(
        [python_exe, str(check_script), "--check"],
        capture_output=True,
        text=True,
    )
    raw = (proc.stdout or "").strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {
            "ready": False,
            "playwright": False,
            "browser": None,
            "ffmpeg": None,
            "error": proc.stderr.strip() or raw,
        }


def setup_dependencies(dry_run: bool) -> int:
    """Check and install Playwright, Chromium (if needed), and imageio-ffmpeg."""
    check_script = SKILLS_SRC / "graph" / "scripts" / "render.py"
    if not check_script.is_file():
        print(f"Error: Check script not found at {check_script}", file=sys.stderr)
        return 1

    venv_dir = Path.home() / ".animate-skills"
    venv_py = _venv_python(venv_dir)
    python_exe = str(venv_py) if venv_py.is_file() else sys.executable

    print(f"\nChecking rendering dependencies using {python_exe}...")
    info = _run_dep_check(python_exe, check_script)
    print(json.dumps(info, indent=2))
    if info.get("ready"):
        print("All rendering dependencies are already ready!")
        return 0

    pip_pkgs: list[str] = []
    if not info.get("playwright"):
        pip_pkgs.append("playwright")
    if not info.get("ffmpeg"):
        pip_pkgs.append("imageio-ffmpeg")
    need_chromium = not info.get("browser")

    if dry_run:
        if pip_pkgs:
            print(f"[dry-run] Would run: {python_exe} -m pip install {' '.join(pip_pkgs)}")
        if need_chromium:
            print(f"[dry-run] Would run: {python_exe} -m playwright install chromium")
        return 0

    if pip_pkgs:
        cmd = [python_exe, "-m", "pip", "install", *pip_pkgs]
        print(f"\nInstalling Python packages: {' '.join(pip_pkgs)}...")
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            combined = f"{proc.stdout}\n{proc.stderr}".lower()
            if "externally-managed" in combined or "pep 668" in combined:
                print(
                    f"System Python is externally managed; creating private venv at {venv_dir}..."
                )
                subprocess.run([sys.executable, "-m", "venv", str(venv_dir)], check=True)
                python_exe = str(venv_py)
                subprocess.run(
                    [python_exe, "-m", "pip", "install", "playwright", "imageio-ffmpeg"],
                    check=True,
                )
                need_chromium = True
            else:
                print(proc.stdout)
                print(proc.stderr, file=sys.stderr)
                return proc.returncode

    if need_chromium:
        print("\nInstalling headless Chromium via Playwright (one-time ~150 MB download)...")
        subprocess.run([python_exe, "-m", "playwright", "install", "chromium"], check=True)

    print("\nRe-checking rendering dependencies...")
    final_info = _run_dep_check(python_exe, check_script)
    print(json.dumps(final_info, indent=2))
    if final_info.get("ready"):
        print("Success! Rendering environment is ready.")
        if python_exe == str(venv_py):
            print(f"Tip: Use {python_exe} when running skill scripts manually.")
        return 0
    print("Some dependencies still need attention. See 'fix' above.", file=sys.stderr)
    return 1


def update_from_github(args: argparse.Namespace) -> int:
    """Download the latest archive from GitHub and run its install.py (no git required)."""
    branch = os.environ.get("ANIMATE_ANYTHING_BRANCH", "main")
    url = f"https://github.com/{REPO_OWNER}/{REPO_NAME}/archive/refs/heads/{branch}.zip"
    print(f"Downloading latest {REPO_OWNER}/{REPO_NAME} ({branch})...")

    if args.dry_run:
        print(f"[dry-run] Would download {url} and reinstall selected targets.")
        return 0

    forward: list[str] = []
    for t in args.target:
        forward.extend(["--target", t])
    forward.extend(["--scope", args.scope])
    if args.scope == "project":
        forward.extend(["--project-dir", str(args.project_dir.resolve())])
    for flag in (
        "full",
        "setup_deps",
        "setup_mcp",
        "mcp_only",
        "skills_only",
        "no_deps",
        "no_mcp",
        "no_local_mcp",
        "no_higgsfield",
        "remove_mcp",
    ):
        if getattr(args, flag, False):
            forward.append(f"--{flag.replace('_', '-')}")
    if args.mcp_url != DEFAULT_MCP_URL:
        forward.extend(["--mcp-url", args.mcp_url])

    with tempfile.TemporaryDirectory(prefix="animate-anything-update-") as tmp:
        tmp_path = Path(tmp)
        zip_path = tmp_path / "repo.zip"
        urllib.request.urlretrieve(url, zip_path)
        with zipfile.ZipFile(zip_path) as zf:
            zf.extractall(tmp_path)
        extracted = tmp_path / f"{REPO_NAME}-{branch}"
        installer = extracted / "install.py"
        if not installer.is_file():
            raise SystemExit(f"Expected install.py not found in downloaded archive: {extracted}")
        return subprocess.run([sys.executable, str(installer), *forward]).returncode


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Install, update, configure dependencies, and set up both the local "
            "animate-anything MCP server and Higgsfield remote MCP server."
        )
    )
    parser.add_argument(
        "-t",
        "--target",
        action="append",
        default=[],
        help=(
            "Target platform(s), comma-separated or repeatable. "
            "Use 'all', 'detected' (default), 'agents', 'antigravity', 'opencode', "
            "'pi', 'kiro', 'kilo', 'kilocode', 'copilot'/'vscode', 'claude', "
            "'codex', 'cursor', 'windsurf', or 'gemini'."
        ),
    )
    parser.add_argument(
        "--scope",
        choices=["global", "project"],
        default="global",
        help="Install into user home (global, default) or a workspace folder (project).",
    )
    parser.add_argument(
        "--project-dir",
        type=Path,
        default=Path.cwd(),
        help="Workspace directory when using --scope project (default: current directory).",
    )
    parser.add_argument(
        "--symlink",
        action="store_true",
        help="Create symlinks pointing to this repo instead of copying files.",
    )
    parser.add_argument(
        "--full",
        action="store_true",
        help="Full setup: install 6 skills + Playwright/Chromium/ffmpeg + local & Higgsfield MCP.",
    )
    parser.add_argument(
        "--skills-only",
        action="store_true",
        help="Only install the 6 skill folders (skip deps and MCP setup).",
    )
    parser.add_argument(
        "--setup-deps",
        action="store_true",
        help="Check and install Playwright, Chromium (if needed), and imageio-ffmpeg.",
    )
    parser.add_argument(
        "--no-deps",
        action="store_true",
        help="Skip dependency installation (overrides --full).",
    )
    parser.add_argument(
        "--setup-mcp",
        action="store_true",
        help=(
            "Configure both the local 'animate-anything' MCP server and remote "
            "'higgsfield' MCP server safely (preserves existing entries + creates .bak)."
        ),
    )
    parser.add_argument(
        "--no-mcp",
        action="store_true",
        help="Skip MCP configuration (overrides --full).",
    )
    parser.add_argument(
        "--no-local-mcp",
        action="store_true",
        help="Skip the local 'animate-anything' stdio MCP server.",
    )
    parser.add_argument(
        "--no-higgsfield",
        action="store_true",
        help="Skip the remote 'higgsfield' MCP server.",
    )
    parser.add_argument(
        "--mcp-only",
        action="store_true",
        help="Only configure (or remove) MCP without installing/removing skill folders.",
    )
    parser.add_argument(
        "--remove-mcp",
        action="store_true",
        help="Remove animate-anything & higgsfield MCP entries from selected configs.",
    )
    parser.add_argument(
        "--mcp-url",
        default=DEFAULT_MCP_URL,
        help=f"Custom Higgsfield MCP endpoint URL (default: {DEFAULT_MCP_URL}).",
    )
    parser.add_argument(
        "--update",
        action="store_true",
        help="Download the latest version from GitHub and reinstall (no git required).",
    )
    parser.add_argument(
        "--uninstall",
        action="store_true",
        help="Remove the 6 skills from the selected target directories.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be changed without modifying any files.",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all supported platforms, skill directories, and MCP config paths.",
    )
    args = parser.parse_args()

    if args.list:
        print_table()
        return 0

    if args.update:
        return update_from_github(args)

    raw_targets = args.target if args.target else ["detected"]
    home = Path.home()
    project_dir = args.project_dir.resolve()

    do_skills = not args.mcp_only
    do_deps = (args.setup_deps or args.full) and not (args.skills_only or args.mcp_only or args.no_deps or args.uninstall)
    do_mcp = (args.setup_mcp or args.full or args.mcp_only) and not (args.skills_only or args.no_mcp or args.remove_mcp or args.uninstall)
    do_remove_mcp = args.remove_mcp
    include_local = not args.no_local_mcp
    include_higgsfield = not args.no_higgsfield

    if do_skills:
        if not SKILLS_SRC.is_dir():
            raise SystemExit(f"Skills directory not found: {SKILLS_SRC}")
        targets = resolve_targets(raw_targets, args.scope, home, project_dir)
        mode = "Uninstalling" if args.uninstall else "Installing"
        print(f"{mode} 6 animate-anything skills (scope={args.scope}):")
        for dest, labels in targets:
            print(f"\n  Target: {dest}")
            print(f"  For:    {', '.join(labels)}")
            for name in SKILL_NAMES:
                src = SKILLS_SRC / name
                if not src.is_dir():
                    raise SystemExit(f"Missing skill folder: {src}")
                dst = dest / name
                if args.uninstall:
                    remove_skill(dst, args.dry_run)
                else:
                    install_skill(src, dst, args.symlink, args.dry_run)

    dep_status = 0
    if do_deps:
        dep_status = setup_dependencies(args.dry_run)

    if do_remove_mcp:
        configure_mcp(
            raw_targets,
            args.scope,
            home,
            project_dir,
            include_local=include_local,
            local_server_path=None,
            include_higgsfield=include_higgsfield,
            higgsfield_url=args.mcp_url,
            dry_run=args.dry_run,
            remove=True,
        )
    elif do_mcp:
        local_server_path: Path | None = None
        if include_local:
            local_server_path = install_local_mcp_runtime(home, dry_run=args.dry_run)
        configure_mcp(
            raw_targets,
            args.scope,
            home,
            project_dir,
            include_local=include_local,
            local_server_path=local_server_path,
            include_higgsfield=include_higgsfield,
            higgsfield_url=args.mcp_url,
            dry_run=args.dry_run,
            remove=False,
        )

    print("\nDone! Start a new session (or reload your editor/agent) to load changes.")
    if not args.uninstall and not do_deps and not do_mcp and not do_remove_mcp:
        print(
            "Tip: Run with `--full` to install skills + Playwright/Chromium/ffmpeg + "
            "both MCP servers (local animate-anything + Higgsfield) in one command."
        )
    return dep_status


if __name__ == "__main__":
    sys.exit(main())
