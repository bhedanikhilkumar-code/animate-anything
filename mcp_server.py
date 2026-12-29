#!/usr/bin/env python3
"""Zero-dependency local MCP server (stdio JSON-RPC 2.0) for animate-anything.

Exposes all 6 animation skills and post-processing tools to ANY MCP-compatible
client (Antigravity, OpenCode, Pi, Kiro, Kilo Code, VS Code, GitHub Copilot,
Claude Code, Codex, Cursor, Windsurf, Gemini CLI, etc.).

Requires Python 3.8+ standard library only.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

SERVER_NAME = "animate-anything"
SERVER_VERSION = "2.0.0"
DEFAULT_PROTOCOL_VERSION = "2024-11-05"

ROOT = Path(__file__).resolve().parent
SKILLS_DIR = ROOT / "skills"
POSTPROCESS_SCRIPT = ROOT / "tools" / "postprocess.py"

SKILL_META: dict[str, dict[str, Any]] = {
    "zachdfilms": {
        "command": "/zachdfilms",
        "example": "/zachdfilms What if Earth had rings like Saturn?",
        "needs_higgsfield": True,
        "renders_locally": False,
    },
    "minimal-graphics": {
        "command": "/minimal-graphics",
        "example": "/minimal-graphics how an idea goes viral",
        "needs_higgsfield": False,
        "renders_locally": True,
    },
    "stick-figure": {
        "command": "/stick-figure",
        "example": "/stick-figure why do cats knock things off tables?",
        "needs_higgsfield": False,
        "renders_locally": True,
    },
    "breakdown": {
        "command": "/breakdown",
        "example": "/breakdown a smartphone",
        "needs_higgsfield": False,
        "renders_locally": True,
    },
    "map-route": {
        "command": "/map-route",
        "example": "/map-route Times Square to Empire State",
        "needs_higgsfield": False,
        "renders_locally": True,
    },
    "graph": {
        "command": "/graph",
        "example": "/graph Mar 200K, Apr 650K, Nov 1.5M",
        "needs_higgsfield": False,
        "renders_locally": True,
    },
}


def _log(msg: str) -> None:
    print(f"[{SERVER_NAME}] {msg}", file=sys.stderr, flush=True)


def _python_exe() -> str:
    """Prefer ~/.animate-skills venv Python if present (PEP 668 support)."""
    venv_dir = Path.home() / ".animate-skills"
    venv_py = (
        venv_dir / "Scripts" / "python.exe"
        if os.name == "nt"
        else venv_dir / "bin" / "python"
    )
    if venv_py.is_file():
        return str(venv_py)
    return sys.executable


def _parse_frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---\n"):
        return {}
    parts = text.split("---\n", 2)
    if len(parts) < 3:
        return {}
    out: dict[str, str] = {}
    for line in parts[1].splitlines():
        m = re.match(r"^([a-zA-Z0-9_-]+):\s*(.+)$", line)
        if m:
            out[m.group(1)] = m.group(2).strip()
    return out


def _run_py(script: Path, args: list[str], cwd: str | None = None, timeout: int = 300) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [_python_exe(), str(script), *args],
        cwd=cwd or os.getcwd(),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )


def _text_result(text: str, is_error: bool = False) -> dict[str, Any]:
    return {
        "content": [{"type": "text", "text": text}],
        "isError": is_error,
    }


def _json_result(payload: Any, is_error: bool = False) -> dict[str, Any]:
    return _text_result(json.dumps(payload, indent=2, ensure_ascii=False), is_error=is_error)


def tool_list_skills(_args: dict[str, Any]) -> dict[str, Any]:
    skills = []
    for name, meta in SKILL_META.items():
        skill_md = SKILLS_DIR / name / "SKILL.md"
        desc = ""
        if skill_md.is_file():
            fm = _parse_frontmatter(skill_md.read_text(encoding="utf-8"))
            desc = fm.get("description", "")
        examples_dir = SKILLS_DIR / name / "examples"
        examples = sorted(p.name for p in examples_dir.glob("*.json")) if examples_dir.is_dir() else []
        skills.append(
            {
                "name": name,
                "command": meta["command"],
                "description": desc,
                "example": meta["example"],
                "needs_higgsfield_mcp": meta["needs_higgsfield"],
                "renders_locally": meta["renders_locally"],
                "example_files": examples,
                "path": str(SKILLS_DIR / name),
            }
        )
    return _json_result({"skills": skills})


def tool_get_skill_guide(args: dict[str, Any]) -> dict[str, Any]:
    name = str(args.get("skill", "")).strip().lower().lstrip("/")
    if name not in SKILL_META:
        return _text_result(
            f"Unknown skill '{name}'. Valid skills: {', '.join(SKILL_META.keys())}",
            is_error=True,
        )
    skill_dir = SKILLS_DIR / name
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return _text_result(f"SKILL.md missing at {skill_md}", is_error=True)

    guide = skill_md.read_text(encoding="utf-8").replace("<SKILL_DIR>", str(skill_dir))
    include_examples = bool(args.get("include_examples", True))
    examples_payload: dict[str, Any] = {}
    if include_examples:
        ex_dir = skill_dir / "examples"
        if ex_dir.is_dir():
            for f in sorted(ex_dir.glob("*.json"))[:3]:
                try:
                    examples_payload[f.name] = json.loads(f.read_text(encoding="utf-8"))
                except Exception:
                    pass

    return _json_result(
        {
            "skill": name,
            "skill_dir": str(skill_dir),
            "guide": guide,
            "examples": examples_payload,
        }
    )


def tool_check_environment(_args: dict[str, Any]) -> dict[str, Any]:
    check_script = SKILLS_DIR / "graph" / "scripts" / "render.py"
    if not check_script.is_file():
        return _text_result(f"Missing render script: {check_script}", is_error=True)
    proc = _run_py(check_script, ["--check"], timeout=60)
    raw = (proc.stdout or "").strip()
    try:
        info = json.loads(raw)
    except json.JSONDecodeError:
        return _text_result(proc.stderr.strip() or raw or "Environment check failed", is_error=True)
    info["python_executable"] = _python_exe()
    info["server_root"] = str(ROOT)
    return _json_result(info, is_error=False)


def tool_render_animation(args: dict[str, Any]) -> dict[str, Any]:
    skill = str(args.get("skill", "")).strip().lower().lstrip("/")
    renderable = [k for k, v in SKILL_META.items() if v["renders_locally"]]
    if skill not in renderable:
        return _text_result(
            f"Skill '{skill}' cannot be rendered with render_animation. "
            f"Choose one of: {', '.join(renderable)} (use finish_zachdfilms for zachdfilms).",
            is_error=True,
        )
    script = SKILLS_DIR / skill / "scripts" / "render.py"
    if not script.is_file():
        return _text_result(f"Render script not found: {script}", is_error=True)

    spec_arg = args.get("spec")
    if spec_arg is None:
        return _text_result("Missing required argument 'spec' (file path or JSON object/string).", is_error=True)

    out_path = str(args.get("out", "")).strip()
    if not out_path:
        return _text_result("Missing required argument 'out' (output .mp4/.png/.html path).", is_error=True)

    tmp_file: Path | None = None
    try:
        if isinstance(spec_arg, dict):
            fd, tmp_name = tempfile.mkstemp(prefix=f"{skill}-", suffix=".json")
            os.close(fd)
            tmp_file = Path(tmp_name)
            tmp_file.write_text(json.dumps(spec_arg, indent=2, ensure_ascii=False), encoding="utf-8")
            spec_str = str(tmp_file)
        else:
            spec_str = str(spec_arg).strip()
            if spec_str.startswith("{"):
                fd, tmp_name = tempfile.mkstemp(prefix=f"{skill}-", suffix=".json")
                os.close(fd)
                tmp_file = Path(tmp_name)
                tmp_file.write_text(spec_str, encoding="utf-8")
                spec_str = str(tmp_file)

        cmd_args = [spec_str, "--out", out_path]
        if args.get("still") is not None and str(args["still"]).strip() != "":
            cmd_args.extend(["--still", str(args["still"]).strip()])
        if args.get("html"):
            cmd_args.extend(["--html", str(args["html"]).strip()])
        if args.get("size"):
            cmd_args.extend(["--size", str(args["size"]).strip()])
        if args.get("fps") is not None:
            cmd_args.extend(["--fps", str(int(args["fps"]))])
        if args.get("no_gpu"):
            cmd_args.append("--no-gpu")

        proc = _run_py(script, cmd_args, timeout=300)
        if proc.returncode != 0:
            err = (proc.stderr or proc.stdout or "Render failed").strip()
            return _text_result(err, is_error=True)
        return _json_result(
            {
                "ok": True,
                "skill": skill,
                "out": str(Path(out_path).resolve()),
                "output": (proc.stdout or "").strip(),
            }
        )
    finally:
        if tmp_file and tmp_file.exists():
            tmp_file.unlink(missing_ok=True)


def tool_plan_map_route(args: dict[str, Any]) -> dict[str, Any]:
    origin = str(args.get("origin", "")).strip()
    destination = str(args.get("destination", "")).strip()
    out_json = str(args.get("out", "")).strip()
    if not origin or not destination or not out_json:
        return _text_result("Required arguments: 'origin', 'destination', 'out'.", is_error=True)

    script = SKILLS_DIR / "map-route" / "scripts" / "route.py"
    if not script.is_file():
        return _text_result(f"Missing route script: {script}", is_error=True)

    cmd_args = [origin, destination, "--out", out_json]
    mode = str(args.get("mode", "")).strip()
    if mode:
        cmd_args.extend(["--mode", mode])
    labels = args.get("labels")
    if isinstance(labels, list) and len(labels) == 2:
        cmd_args.extend(["--labels", str(labels[0]), str(labels[1])])

    proc = _run_py(script, cmd_args, timeout=120)
    if proc.returncode != 0:
        return _text_result((proc.stderr or proc.stdout or "Route lookup failed").strip(), is_error=True)
    return _json_result(
        {
            "ok": True,
            "out": str(Path(out_json).resolve()),
            "output": (proc.stdout or "").strip(),
        }
    )


def tool_postprocess_video(args: dict[str, Any]) -> dict[str, Any]:
    inp = str(args.get("input", "")).strip()
    out = str(args.get("out", "")).strip()
    if not inp or not out:
        return _text_result("Required arguments: 'input', 'out'.", is_error=True)
    if not POSTPROCESS_SCRIPT.is_file():
        return _text_result(f"Missing postprocess script: {POSTPROCESS_SCRIPT}", is_error=True)

    cmd_args = [inp, "--out", out]
    for flag in ("ratio", "size", "fit", "bg_color", "audio", "voiceover", "srt"):
        val = args.get(flag)
        if val is not None and str(val).strip() != "":
            cmd_args.extend([f"--{flag.replace('_', '-')}", str(val).strip()])
    if args.get("volume") is not None:
        cmd_args.extend(["--volume", str(args["volume"])])
    if args.get("fade_out") is not None:
        cmd_args.extend(["--fade-out", str(args["fade_out"])])

    proc = _run_py(POSTPROCESS_SCRIPT, cmd_args, timeout=300)
    if proc.returncode != 0:
        return _text_result((proc.stderr or proc.stdout or "Post-processing failed").strip(), is_error=True)
    return _json_result(
        {
            "ok": True,
            "out": str(Path(out).resolve()),
            "output": (proc.stdout or "").strip(),
        }
    )


def tool_finish_zachdfilms(args: dict[str, Any]) -> dict[str, Any]:
    clip = str(args.get("clip", "")).strip()
    title = str(args.get("title", "")).strip()
    out = str(args.get("out", "")).strip()
    if not clip or not title or not out:
        return _text_result("Required arguments: 'clip', 'title', 'out'.", is_error=True)
    script = SKILLS_DIR / "zachdfilms" / "scripts" / "finish.py"
    if not script.is_file():
        return _text_result(f"Missing finish script: {script}", is_error=True)

    proc = _run_py(script, ["--clip", clip, "--title", title, "--out", out], timeout=180)
    if proc.returncode != 0:
        return _text_result((proc.stderr or proc.stdout or "finish.py failed").strip(), is_error=True)
    return _json_result(
        {
            "ok": True,
            "out": str(Path(out).resolve()),
            "output": (proc.stdout or "").strip(),
        }
    )


TOOLS: list[dict[str, Any]] = [
    {
        "name": "list_skills",
        "description": "List all 6 animate-anything skills with descriptions, examples, and requirements.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "get_skill_guide",
        "description": "Read the full SKILL.md workflow instructions and example JSON specs for one skill.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "skill": {
                    "type": "string",
                    "enum": list(SKILL_META.keys()),
                    "description": "Skill name (lowercase).",
                },
                "include_examples": {"type": "boolean", "default": True},
            },
            "required": ["skill"],
        },
    },
    {
        "name": "check_environment",
        "description": "Check whether Python, Playwright, Chromium/Chrome, and ffmpeg are ready for rendering.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "render_animation",
        "description": "Render an animation spec (graph, minimal-graphics, stick-figure, breakdown, or map-route) to MP4, PNG still, or HTML.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "skill": {
                    "type": "string",
                    "enum": ["graph", "minimal-graphics", "stick-figure", "breakdown", "map-route"],
                },
                "spec": {
                    "description": "Path to a spec JSON file, inline JSON string, or spec JSON object.",
                },
                "out": {"type": "string", "description": "Output .mp4 or .png file path."},
                "still": {"type": "string", "description": "Render single frame at seconds (or 'end') as PNG."},
                "html": {"type": "string", "description": "Optional standalone HTML animation path."},
                "size": {"type": "string", "description": "Optional WIDTHxHEIGHT (e.g. 1080x1920, 1920x1080)."},
                "fps": {"type": "integer", "description": "Optional frames per second."},
                "no_gpu": {"type": "boolean", "description": "Use software WebGL if 3D renders black."},
            },
            "required": ["skill", "spec", "out"],
        },
    },
    {
        "name": "plan_map_route",
        "description": "Look up two real places and generate a map-route spec JSON via OpenStreetMap/OSRM.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "origin": {"type": "string"},
                "destination": {"type": "string"},
                "out": {"type": "string", "description": "Output JSON spec path."},
                "mode": {"type": "string", "enum": ["walk", "drive", "bike"]},
                "labels": {"type": "array", "items": {"type": "string"}, "minItems": 2, "maxItems": 2},
            },
            "required": ["origin", "destination", "out"],
        },
    },
    {
        "name": "postprocess_video",
        "description": "Reframe any MP4 (9:16, 16:9, 1:1, 4:5), mix background music or voiceover, and burn in SRT captions.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "input": {"type": "string"},
                "out": {"type": "string"},
                "ratio": {"type": "string", "enum": ["9:16", "16:9", "1:1", "4:5"]},
                "size": {"type": "string"},
                "fit": {"type": "string", "enum": ["blur", "pad", "crop"]},
                "bg_color": {"type": "string"},
                "audio": {"type": "string"},
                "volume": {"type": "number"},
                "fade_out": {"type": "number"},
                "voiceover": {"type": "string"},
                "srt": {"type": "string"},
            },
            "required": ["input", "out"],
        },
    },
    {
        "name": "finish_zachdfilms",
        "description": "Overlay the white-and-yellow explainer title onto a generated 3D clip using ffmpeg.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "clip": {"type": "string", "description": "Input raw 3D MP4 clip."},
                "title": {"type": "string", "description": "Two lines separated by '|', e.g. 'What if the Moon|disappeared?'"},
                "out": {"type": "string", "description": "Output MP4 path."},
            },
            "required": ["clip", "title", "out"],
        },
    },
]

TOOL_HANDLERS = {
    "list_skills": tool_list_skills,
    "get_skill_guide": tool_get_skill_guide,
    "check_environment": tool_check_environment,
    "render_animation": tool_render_animation,
    "plan_map_route": tool_plan_map_route,
    "postprocess_video": tool_postprocess_video,
    "finish_zachdfilms": tool_finish_zachdfilms,
}


def handle_request(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = req.get("method", "")
    params = req.get("params") or {}

    # Notifications have no id and expect no reply
    if req_id is None:
        return None

    def ok(result: Any) -> dict[str, Any]:
        return {"jsonrpc": "2.0", "id": req_id, "result": result}

    def err(code: int, message: str) -> dict[str, Any]:
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}

    if method == "initialize":
        proto = str(params.get("protocolVersion") or DEFAULT_PROTOCOL_VERSION)
        return ok(
            {
                "protocolVersion": proto,
                "capabilities": {"tools": {}, "resources": {}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            }
        )
    if method == "ping":
        return ok({})
    if method == "tools/list":
        return ok({"tools": TOOLS})
    if method == "tools/call":
        tname = str(params.get("name", ""))
        targs = params.get("arguments") or {}
        handler = TOOL_HANDLERS.get(tname)
        if not handler:
            return err(-32601, f"Unknown tool: {tname}")
        try:
            return ok(handler(targs))
        except Exception as exc:
            return ok(_text_result(f"Tool error ({tname}): {exc}", is_error=True))
    if method == "resources/list":
        resources = []
        for name in SKILL_META:
            p = SKILLS_DIR / name / "SKILL.md"
            if p.is_file():
                resources.append(
                    {
                        "uri": f"animate://skills/{name}/SKILL.md",
                        "name": f"{name} SKILL.md",
                        "mimeType": "text/markdown",
                    }
                )
        return ok({"resources": resources})
    if method == "resources/read":
        uri = str(params.get("uri", ""))
        m = re.fullmatch(r"animate://skills/([a-z0-9-]+)/SKILL\.md", uri)
        if not m or m.group(1) not in SKILL_META:
            return err(-32002, f"Resource not found: {uri}")
        p = SKILLS_DIR / m.group(1) / "SKILL.md"
        if not p.is_file():
            return err(-32002, f"Resource file missing: {uri}")
        return ok(
            {
                "contents": [
                    {
                        "uri": uri,
                        "mimeType": "text/markdown",
                        "text": p.read_text(encoding="utf-8"),
                    }
                ]
            }
        )
    return err(-32601, f"Method not found: {method}")


def main() -> int:
    # Ensure UTF-8 stdio on Windows consoles too
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError as exc:
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
            continue
        resp = handle_request(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
