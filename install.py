#!/usr/bin/env python3
"""Universal installer for the 6 animate-anything Agent Skills & Higgsfield MCP.

Works on Windows, macOS, and Linux with Python 3 standard library only.
Supports Antigravity, OpenCode, Pi, Kiro, Kilo Code, VS Code / GitHub Copilot,
Claude Code, Codex, Cursor, Windsurf, Gemini CLI, and the open agentskills.io
(.agents/skills) standard.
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
# Format: (relative_path, fmt, container_key, entry_style, alt_jsonc_rel, note)
# fmt: "json" or "toml"
# entry_style:
#   "serverUrl"       -> {"serverUrl": url}
#   "url"             -> {"url": url}
#   "httpUrl"         -> {"httpUrl": url}
#   "type_http"       -> {"type": "http", "url": url}
#   "type_remote"     -> {"type": "remote", "url": url}
#   "type_streamable" -> {"type": "streamable-http", "url": url}
MCP_CONFIGS: dict[str, dict[str, tuple[str, str, str, str, str | None, str | None]]] = {
    "antigravity": {
        "global": (
            ".gemini/config/mcp_config.json",
            "json",
            "mcpServers",
            "serverUrl",
            None,
            "Open Plugins → MCP Servers → Authenticate next to 'higgsfield'.",
        ),
    },
    "opencode": {
        "global": (
            ".config/opencode/opencode.json",
            "json",
            "mcp",
            "type_remote",
            ".config/opencode/opencode.jsonc",
            "Run `opencode mcp auth higgsfield` (or authenticate inside OpenCode).",
        ),
        "project": (
            "opencode.json",
            "json",
            "mcp",
            "type_remote",
            "opencode.jsonc",
            "Run `opencode mcp auth higgsfield` (or authenticate inside OpenCode).",
        ),
    },
    "pi": {
        "global": (
            ".pi/agent/mcp.json",
            "json",
            "mcpServers",
            "url",
            None,
            "Requires an MCP adapter extension (e.g. pi-mcp-adapter) to load mcp.json.",
        ),
        "project": (
            ".pi/mcp.json",
            "json",
            "mcpServers",
            "url",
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
            None,
            "Reload Kiro and sign in to Higgsfield when prompted.",
        ),
        "project": (
            ".kiro/settings/mcp.json",
            "json",
            "mcpServers",
            "url",
            None,
            "Reload Kiro and sign in to Higgsfield when prompted.",
        ),
    },
    "kilo": {
        "global": (
            ".config/kilo/kilo.json",
            "json",
            "mcp",
            "type_remote",
            ".config/kilo/kilo.jsonc",
            "Open Settings → MCP Servers in Kilo Code to connect/authenticate.",
        ),
        "project": (
            "kilo.json",
            "json",
            "mcp",
            "type_remote",
            "kilo.jsonc",
            "Open Settings → MCP Servers in Kilo Code to connect/authenticate.",
        ),
    },
    "kilocode": {
        "project": (
            ".kilocode/mcp.json",
            "json",
            "mcpServers",
            "type_streamable",
            None,
            "Reload VS Code window and check Agent Behaviour → MCP Servers.",
        ),
    },
    "copilot": {
        "global": (
            ".copilot/mcp-config.json",
            "json",
            "mcpServers",
            "type_http",
            None,
            "Copilot CLI global config. For VS Code workspace use `--scope project`.",
        ),
        "project": (
            ".vscode/mcp.json",
            "json",
            "servers",
            "type_http",
            None,
            "VS Code workspace MCP config. Run 'MCP: List Servers' to start & sign in.",
        ),
    },
    "claude": {
        "global": (
            ".claude.json",
            "json",
            "mcpServers",
            "type_http",
            None,
            "Start Claude Code and run `/mcp` to authenticate Higgsfield.",
        ),
        "project": (
            ".mcp.json",
            "json",
            "mcpServers",
            "type_http",
            None,
            "Start Claude Code and run `/mcp` to authenticate Higgsfield.",
        ),
    },
    "codex": {
        "global": (
            ".codex/config.toml",
            "toml",
            "mcp_servers",
            "url",
            None,
            "Run `codex mcp login higgsfield` (or authenticate inside Codex).",
        ),
        "project": (
            ".codex/config.toml",
            "toml",
            "mcp_servers",
            "url",
            None,
            "Run `codex mcp login higgsfield` (or authenticate inside Codex).",
        ),
    },
    "cursor": {
        "global": (
            ".cursor/mcp.json",
            "json",
            "mcpServers",
            "url",
            None,
            "Open Cursor Settings → MCP and click Connect/Authenticate.",
        ),
        "project": (
            ".cursor/mcp.json",
            "json",
            "mcpServers",
            "url",
            None,
            "Open Cursor Settings → MCP and click Connect/Authenticate.",
        ),
    },
    "windsurf": {
        "global": (
            ".codeium/windsurf/mcp_config.json",
            "json",
            "mcpServers",
            "serverUrl",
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
            None,
            "Run `/mcp` in Gemini CLI to verify & authenticate.",
        ),
        "project": (
            ".gemini/settings.json",
            "json",
            "mcpServers",
            "httpUrl",
            None,
            "Run `/mcp` in Gemini CLI to verify & authenticate.",
        ),
    },
}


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


def _build_mcp_entry(entry_style: str, url: str) -> dict[str, Any]:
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


def _backup_once(path: Path) -> Path | None:
    if not path.is_file():
        return None
    bak = path.with_suffix(path.suffix + ".bak")
    if not bak.exists():
        shutil.copy2(path, bak)
        return bak
    return None


def _upsert_json_mcp(
    path: Path,
    container_key: str,
    server_name: str,
    entry: dict[str, Any],
    dry_run: bool,
    remove: bool = False,
) -> str:
    data: dict[str, Any] = {}
    if path.is_file():
        raw = path.read_text(encoding="utf-8")
        if raw.strip():
            try:
                parsed = json.loads(raw)
            except json.JSONDecodeError as exc:
                snippet = json.dumps({container_key: {server_name: entry}}, indent=2)
                return (
                    f"skipped (invalid JSON or JSONC comments: {exc}). "
                    f"Add manually:\n{snippet}"
                )
            if not isinstance(parsed, dict):
                return "skipped (existing JSON root is not an object)"
            data = parsed

    if remove:
        container = data.get(container_key)
        if not isinstance(container, dict) or server_name not in container:
            return "not present"
        if dry_run:
            return f"would remove '{server_name}' from {container_key}"
        _backup_once(path)
        del container[server_name]
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        return f"removed '{server_name}'"

    existing_container = data.get(container_key)
    if existing_container is None:
        container = {}
        data[container_key] = container
    elif isinstance(existing_container, dict):
        container = existing_container
    else:
        return f"skipped (existing '{container_key}' field is not an object)"

    if container.get(server_name) == entry:
        return "already configured"

    if dry_run:
        return f"would set {container_key}.{server_name} = {json.dumps(entry)}"

    _backup_once(path)
    container[server_name] = entry
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return "configured"


def _upsert_toml_mcp(
    path: Path,
    server_name: str,
    url: str,
    dry_run: bool,
    remove: bool = False,
) -> str:
    section_header = f"[mcp_servers.{server_name}]"
    escaped_url = json.dumps(url)  # safely escapes quotes/backslashes for TOML basic string
    text = path.read_text(encoding="utf-8") if path.is_file() else ""

    # Match the target table header through the line before the next [table] header
    pattern = re.compile(
        rf"(?ms)^\[mcp_servers\.{re.escape(server_name)}\][ \t]*\r?\n(.*?)(?=^\[|\Z)"
    )
    match = pattern.search(text)

    if remove:
        if not match:
            return "not present"
        if dry_run:
            return f"would remove {section_header}"
        _backup_once(path)
        new_text = (text[: match.start()] + text[match.end() :]).rstrip()
        if new_text:
            new_text += "\n"
        path.write_text(new_text, encoding="utf-8")
        return f"removed '{server_name}'"

    desired_block = f"{section_header}\nurl = {escaped_url}\n"
    if match:
        body = match.group(1)
        url_re = re.compile(r"(?m)^url\s*=\s*.*$")
        if url_re.search(body):
            new_body = url_re.sub(f"url = {escaped_url}", body, count=1)
        else:
            new_body = f"url = {escaped_url}\n" + body
        if new_body == body:
            return "already configured"
        new_text = text[: match.start(1)] + new_body + text[match.end(1) :]
    else:
        sep = "" if (not text or text.endswith("\n\n")) else ("\n" if text.endswith("\n") else "\n\n")
        new_text = f"{text}{sep}{desired_block}"

    if dry_run:
        return f"would write {section_header} with url = {escaped_url}"

    _backup_once(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(new_text, encoding="utf-8")
    return "configured"


def configure_mcp(
    raw_targets: list[str],
    scope: str,
    home: Path,
    project_dir: Path,
    server_name: str,
    url: str,
    dry_run: bool,
    remove: bool = False,
) -> int:
    action = "Removing" if remove else "Configuring"
    print(f"\n{action} '{server_name}' MCP server ({url}, scope={scope}):")
    base = home if scope == "global" else project_dir
    seen_paths: set[Path] = set()
    had_warning = False
    configured_count = 0

    for key in expand_target_keys(raw_targets, home):
        if key == "agents":
            continue
        spec_map = MCP_CONFIGS.get(key, {})
        spec = spec_map.get(scope)
        label = PLATFORMS[key][0]
        if not spec:
            print(f"  - {label}: no {scope}-scoped MCP config file (skip)")
            continue
        rel, fmt, container_key, entry_style, alt_jsonc_rel, note = spec
        path = (base / rel).resolve()
        if path in seen_paths:
            continue
        seen_paths.add(path)

        if alt_jsonc_rel and not path.is_file():
            alt_path = (base / alt_jsonc_rel).resolve()
            if alt_path.is_file():
                snippet = json.dumps(
                    {container_key: {server_name: _build_mcp_entry(entry_style, url)}}, indent=2
                )
                print(
                    f"  ! {label}: detected {alt_path} (JSONC). Leaving untouched to preserve "
                    f"comments. Add manually:\n{snippet}"
                )
                had_warning = True
                continue

        if fmt == "toml":
            status = _upsert_toml_mcp(path, server_name, url, dry_run=dry_run, remove=remove)
        else:
            entry = _build_mcp_entry(entry_style, url)
            status = _upsert_json_mcp(
                path, container_key, server_name, entry, dry_run=dry_run, remove=remove
            )

        prefix = "!" if status.startswith("skipped") else "✓"
        print(f"  {prefix} {label}: {path} -> {status}")
        if status.startswith("skipped"):
            had_warning = True
        else:
            configured_count += 1
            if note and not remove and status in ("configured", "already configured"):
                print(f"      Next: {note}")

    if not remove and configured_count > 0:
        print(
            "\nNote: Remote MCP servers use OAuth/account sign-in inside your tool "
            "(no secrets are stored in config files)."
        )
    if had_warning:
        print("Some MCP configs were skipped cleanly — see messages above.")
    return 0


def print_table() -> None:
    print(f"{'Target':<11} {'Global Skills':<26} {'Project Skills':<18} {'MCP Config (global / project)'}")
    print("-" * 112)
    for key, (_, g_rel, p_rel, _) in PLATFORMS.items():
        m = MCP_CONFIGS.get(key, {})
        mg = f"~/{m['global'][0]}" if "global" in m else "—"
        mp = f"./{m['project'][0]}" if "project" in m else "—"
        print(f"{key:<11} ~/{g_rel:<24} ./{p_rel:<16} {mg} | {mp}")


def _venv_python(venv_dir: Path) -> Path:
    if os.name == "nt":
        return venv_dir / "Scripts" / "python.exe"
    return venv_dir / "bin" / "python"


def _run_dep_check(python_exe: str, check_script: Path) -> dict:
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
    if args.setup_deps:
        forward.append("--setup-deps")
    if args.setup_mcp:
        forward.append("--setup-mcp")
    if args.mcp_only:
        forward.append("--mcp-only")
    if args.remove_mcp:
        forward.append("--remove-mcp")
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
            "Install, update, configure dependencies, and set up Higgsfield MCP "
            "for the 6 animate-anything Agent Skills."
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
        "--setup-deps",
        action="store_true",
        help="Check and install Playwright, Chromium (if needed), and imageio-ffmpeg.",
    )
    parser.add_argument(
        "--setup-mcp",
        action="store_true",
        help=(
            "Auto-configure the Higgsfield remote MCP server (for /zachdfilms) in each "
            "selected platform's config file safely (preserves existing servers + creates .bak)."
        ),
    )
    parser.add_argument(
        "--mcp-only",
        action="store_true",
        help="Only configure (or remove) MCP without installing/removing skill folders.",
    )
    parser.add_argument(
        "--remove-mcp",
        action="store_true",
        help="Remove the Higgsfield MCP entry from the selected platform config file(s).",
    )
    parser.add_argument(
        "--mcp-url",
        default=DEFAULT_MCP_URL,
        help=f"Custom MCP endpoint URL (default: {DEFAULT_MCP_URL}).",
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

    if not args.mcp_only:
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
    if args.setup_deps and not args.uninstall and not args.mcp_only:
        dep_status = setup_dependencies(args.dry_run)

    if args.remove_mcp:
        configure_mcp(
            raw_targets,
            args.scope,
            home,
            project_dir,
            DEFAULT_MCP_NAME,
            args.mcp_url,
            dry_run=args.dry_run,
            remove=True,
        )
    elif args.setup_mcp or (args.mcp_only and not args.uninstall):
        configure_mcp(
            raw_targets,
            args.scope,
            home,
            project_dir,
            DEFAULT_MCP_NAME,
            args.mcp_url,
            dry_run=args.dry_run,
            remove=False,
        )

    print("\nDone! Start a new session (or reload your editor/agent) to load changes.")
    if not args.uninstall and not args.mcp_only and not args.setup_deps:
        print(
            "Tip: Check rendering dependencies with `python3 ~/.agents/skills/graph/scripts/render.py --check`\n"
            "     or add `--setup-deps` (Playwright/Chromium/ffmpeg) and `--setup-mcp` (Higgsfield MCP)."
        )
    return dep_status


if __name__ == "__main__":
    sys.exit(main())
