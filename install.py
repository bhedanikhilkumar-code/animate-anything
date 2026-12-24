#!/usr/bin/env python3
"""Universal installer for the 6 animate-anything Agent Skills.

Works on Windows, macOS, and Linux with Python 3 standard library only.
Supports Antigravity, OpenCode, Pi, Kiro, Kilo Code, VS Code / GitHub Copilot,
Claude Code, Codex, Cursor, Windsurf, Gemini CLI, and the open agentskills.io
(.agents/skills) standard.
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path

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

    # Deduplicate resolved destination directories while preserving order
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


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Install the 6 animate-anything Agent Skills on any AI coding platform."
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

    print("\nDone! Start a new session (or reload your editor/agent) to load the skills.")
    if not args.uninstall:
        print(
            "Tip: Check rendering dependencies anytime with:\n"
            "  python3 skills/graph/scripts/render.py --check"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
