# AGENTS.md — Universal Agent Instructions

This repository ships **6 cross-platform Agent Skills** that follow the open [`agentskills.io`](https://agentskills.io) `SKILL.md` standard. They work across **Antigravity, OpenCode, Pi, Kiro, Kilo Code, VS Code, GitHub Copilot, Claude Code, OpenAI Codex, Cursor, Windsurf, Gemini CLI**, and any agent that can read `SKILL.md` files and run Python 3.

## Skills in this repository

| Skill | Folder | Purpose |
| --- | --- | --- |
| `/zachdfilms` | `skills/zachdfilms/` | Photoreal 3D what-if explainer video (via Higgsfield MCP `https://mcp.higgsfield.ai/mcp` + `ffmpeg` title overlay) |
| `/minimal-graphics` | `skills/minimal-graphics/` | Clean shapes & moving dots explainer (`1080x1920` MP4) |
| `/stick-figure` | `skills/stick-figure/` | Cartoon explainer acted out by stick figures (`1080x1920` MP4) |
| `/breakdown` | `skills/breakdown/` | 3D exploding product view with labels (`1080x1920` MP4, Three.js) |
| `/map-route` | `skills/map-route/` | Real 3D OpenStreetMap route animation (`1080x1920` MP4, internet required) |
| `/graph` | `skills/graph/` | Self-building animated chart from numbers/CSV (`1080x1920` MP4) |

## How to run a skill from this repo

1. Read `skills/<name>/SKILL.md`.
2. Wherever `<SKILL_DIR>` appears, substitute the absolute path to `skills/<name>/`.
3. Save generated JSON specs, check PNGs, and MP4 outputs in the user's working directory (not inside the skill folder).
4. Check rendering prerequisites once with:
   ```bash
   python3 skills/graph/scripts/render.py --check
   ```
5. Five skills (`/minimal-graphics`, `/stick-figure`, `/breakdown`, `/map-route`, `/graph`) render locally via Python 3 + Playwright/Chrome + `ffmpeg` (free).
6. `/zachdfilms` requires the Higgsfield MCP server (`https://mcp.higgsfield.ai/mcp`) or a user-supplied 3D clip, then composites the title with `skills/zachdfilms/scripts/finish.py`.

## Installing across platforms

```bash
# Full setup (6 skills + Playwright/Chromium/ffmpeg + local & Higgsfield MCP)
python3 install.py --full

# MCP only (local animate-anything MCP server + Higgsfield MCP)
python3 install.py --mcp-only --setup-mcp

# Install into every supported platform globally
python3 install.py --full --target all

# Install into a specific project workspace
python3 install.py --scope project --project-dir /path/to/repo --full --target all
```

## Local MCP server

This repository also ships a zero-dependency stdio MCP server at `mcp_server.py` (deployed to `~/.animate-anything/mcp_server.py` by `install.py --setup-mcp` / `--full`), exposing 7 tools: `list_skills`, `get_skill_guide`, `check_environment`, `render_animation`, `plan_map_route`, `postprocess_video`, and `finish_zachdfilms`.

See [docs/PLATFORMS.md](docs/PLATFORMS.md) for the exact folder path and MCP setup for every supported tool.
