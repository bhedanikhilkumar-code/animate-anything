#!/usr/bin/env python3
"""Universal installer for the 6 animate-anything Agent Skills.

Works on Windows, macOS, and Linux with Python 3 standard library only.
Supports Antigravity, OpenCode, Pi, Kiro, Kilo Code, VS Code / GitHub Copilot,
Claude Code, Codex, Cursor, Windsurf, Gemini CLI, and the open agentskills.io
(.agents/skills) standard.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

REPO_OWNER = "bhedanikhilkumar-code"
REPO_NAME = "animate-anything"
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
        [".kilo"],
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


def resolve_targets(
    raw_targets: list[str], scope: str, home: Path, project_dir: Path
) -> list[tuple[Path, list[str]]]:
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

    dest_map: dict[Path, list[str]] = {}
    base = home if scope == "global" else project_dir
    for key in dict.fromkeys(selected):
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


def print_table() -> None:
    print(f"{'Target':<12} {'Platform':<36} {'Global':<26} {'Project'}")
    print("-" * 96)
    for key, (label, g_rel, p_rel, _) in PLATFORMS.items():
        print(f"{key:<12} {label:<36} ~/{g_rel:<24} ./{p_rel}")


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
        return {"ready": False, "playwright": False, "browser": None, "ffmpeg": None, "error": proc.stderr.strip() or raw}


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
        description="Install, update, or configure dependencies for the 6 animate-anything Agent Skills."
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
        help="List all supported platforms and their skill directories.",
    )
    args = parser.parse_args()

    if args.list:
        print_table()
        return 0

    if args.update:
        return update_from_github(args)

    if not SKILLS_SRC.is_dir():
        raise SystemExit(f"Skills directory not found: {SKILLS_SRC}")

    raw_targets = args.target if args.target else ["detected"]
    home = Path.home()
    project_dir = args.project_dir.resolve()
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
    if args.setup_deps and not args.uninstall:
        dep_status = setup_dependencies(args.dry_run)

    print("\nDone! Start a new session (or reload your editor/agent) to load the skills.")
    if not args.uninstall and not args.setup_deps:
        print(
            "Tip: Check rendering dependencies anytime with:\n"
            "  python3 ~/.agents/skills/graph/scripts/render.py --check\n"
            "Or install missing Playwright/Chromium/ffmpeg automatically with --setup-deps."
        )
    return dep_status


if __name__ == "__main__":
    sys.exit(main())
