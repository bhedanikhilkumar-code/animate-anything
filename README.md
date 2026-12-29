# 6 Universal AI Agent Skills + MCP Server to Animate Anything

[![CI](https://github.com/bhedanikhilkumar-code/animate-anything/actions/workflows/ci.yml/badge.svg)](https://github.com/bhedanikhilkumar-code/animate-anything/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/bhedanikhilkumar-code/animate-anything)](https://github.com/bhedanikhilkumar-code/animate-anything/releases/latest)
[![Website](https://img.shields.io/badge/Live%20Site-GitHub%20Pages-ff6b6b)](https://bhedanikhilkumar-code.github.io/animate-anything/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Works across **Antigravity, OpenCode, Pi, Kiro, Kilo Code, VS Code, GitHub Copilot, Claude Code, OpenAI Codex, Cursor, Windsurf, Gemini CLI**, and any agent that supports the open [`agentskills.io`](https://agentskills.io) `SKILL.md` standard **or MCP (Model Context Protocol)**.

Type a slash command (or call an MCP tool) and get a finished vertical video (`1080x1920` MP4), made for real: drawn on your computer from your numbers, real maps and real 3D, or generated with Seedance 2.5.

| Type this | You get | Preview |
|---|---|---|
| `/zachdfilms What if Earth had rings like Saturn?` | A 3D animated what-if explainer: a photoreal CGI shot with the question in big type. Needs the [Higgsfield](https://higgsfield.ai) MCP server with credits (about 80 per 5-second 1080p shot), or your own 3D clip. | <img src="docs/previews/zachdfilms.gif" width="150"> |
| `/minimal-graphics how an idea goes viral` | Your idea explained with simple shapes, moving dots and clean animation. | <img src="docs/previews/minimal-graphics.gif" width="150"> |
| `/stick-figure why do cats knock things off tables?` | A cartoon explainer acted out by stick figures, pets and props, with speech bubbles. | <img src="docs/previews/stick-figure.gif" width="150"> |
| `/breakdown` + a product photo or name | Your product turning in 3D, pulling apart, every piece labelled. | <img src="docs/previews/breakdown.gif" width="150"> |
| `/map-route Times Square to Empire State` | A real 3D map with the route drawing itself between two pins. | <img src="docs/previews/map-route.gif" width="150"> |
| `/graph Mar 200K, Apr 650K, Nov 1.5M` | Your numbers as a chart that builds itself on screen. | <img src="docs/previews/graph.gif" width="150"> |

## Quick Start (One Command — Zero Flags, No Git Required)

This single command installs **everything**: all **6 skills** + **Playwright/Chromium/`ffmpeg`** + the local **`animate-anything` MCP server** + **Higgsfield MCP** across your detected AI tools.

### macOS / Linux / Git Bash

```bash
curl -fsSL https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-install.sh | bash
```

### Windows (PowerShell)

```powershell
irm https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-install.ps1 | iex
```

### Want ONLY MCP Setup? (Zero Flags)

```bash
# macOS / Linux / Git Bash
curl -fsSL https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-mcp.sh | bash
```

```powershell
# Windows (PowerShell)
irm https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-mcp.ps1 | iex
```

### No Terminal? Paste This Into Your AI Agent

```text
Download https://github.com/bhedanikhilkumar-code/animate-anything/archive/refs/heads/main.zip, extract it, and run `python3 install.py --full` (or `py install.py --full` on Windows) to install all six animation skills, rendering dependencies, and both MCP servers (local animate-anything + Higgsfield).
```

> **Optional flags:** Add `-s -- --target all` (configure every supported tool), `--skills-only`, `--no-deps`, `--no-mcp`, `--no-higgsfield`, `--no-local-mcp`, or `--remove-mcp`. On Windows, pass flags via `& ([scriptblock]::Create((irm ...))) --target all`.
>
> **After installing:** Reload/restart your tool. The local **`animate-anything` MCP server** works immediately (free & offline). If you use `/zachdfilms`, sign in once to **Higgsfield** inside your tool (e.g., `/mcp` or Plugins -> MCP Servers -> Authenticate).

## Built-in Local MCP Server (`mcp_server.py`)

This repo is also a **zero-dependency Python stdio MCP server** (`~/.animate-anything/mcp_server.py`) exposing **7 tools** and **6 `SKILL.md` resources** to any MCP client:

| MCP Tool | What It Does |
|---|---|
| `list_skills` | Lists all 6 animation skills with descriptions, examples & requirements |
| `get_skill_guide` | Returns the full `SKILL.md` instructions and example JSON specs |
| `check_environment` | Checks Python, Playwright, Chromium/Chrome & `ffmpeg` readiness |
| `render_animation` | Renders `graph`, `minimal-graphics`, `stick-figure`, `breakdown`, or `map-route` to MP4/PNG/HTML |
| `plan_map_route` | Geocodes two real places and writes a route JSON via OpenStreetMap/OSRM |
| `postprocess_video` | Reframes to `9:16` / `16:9` / `1:1` / `4:5`, mixes music/voiceover, burns SRT captions |
| `finish_zachdfilms` | Overlays the explainer title on a generated 3D clip using `ffmpeg` |

## Full Guides & Documentation

- **[Multi-Platform Setup Guide](docs/PLATFORMS.md)** — Exact global/project skill & MCP config paths for all 12+ tools.
- **[Complete Workflow Guide](docs/WORKFLOW_GUIDE.md)** — Prerequisites, step-by-step workflow, styling tips & post-processing.
- **[100 More Animations to Make](docs/100-ANIMATION-IDEAS.md)** — Ready-to-paste prompts across all six skills.
- **[Bonus Prompts](docs/BONUS-PROMPTS.md)** — Photo animations, 3D brand styles, 6 logo reveals, spreadsheet charts, and the 3D fingertip zoom film.
- **[Troubleshooting](docs/TROUBLESHOOTING.md)** — Common mistakes and quick fixes.
- **[Post-Processing Helper (`tools/postprocess.py`)](tools/postprocess.py)** — Reframe to `16:9` / `1:1` / `4:5`, mix music or voiceover, and burn in SRT captions.
- **[AGENTS.md](AGENTS.md)** — Open-standard instructions read automatically by coding agents.

## How They Work

Each skill is a self-contained folder (`SKILL.md`, `scripts/`, `assets/`, `examples/`). Whether triggered via slash commands, natural language, or MCP tool calls, the agent turns your request into a small JSON spec, checks a still frame, and runs `scripts/render.py` in a headless browser to output a `1080x1920` MP4 in your current folder.

Nothing leaves your computer except map searches and routes (OpenStreetMap community servers) for `/map-route`, Three.js CDN for `/breakdown`, and the prompt you generate on Higgsfield for `/zachdfilms`.

**Requirements:** Python 3.8+, Google Chrome (or Edge / Chromium), Playwright, and `ffmpeg`. Check anytime with:

```bash
python3 ~/.agents/skills/graph/scripts/render.py --check
```

## Contributing & Developers

Want to inspect the code, add new skills, improve templates, or help with Windows/CI/agent support? See **[CONTRIBUTING.md](CONTRIBUTING.md)** for the full developer setup (`git clone`, `--symlink` dev installs, roadmap, and PR checklist).

## Credits and Licenses

- Original skills & code: MIT License — Copyright (c) 2026 Maverick Maltin ([maverickmaltin/claude-animate-skills](https://github.com/maverickmaltin/claude-animate-skills), see [LICENSE](LICENSE)).
- Guide references: [nilominihan.com/3d](https://nilominihan.com/3d) and [mavgpt.ai/resources/claude-animation-skills](https://mavgpt.ai/resources/claude-animation-skills).
- Cross-platform packaging, local stdio MCP server (`mcp_server.py`), one-command installers (`quick-install.sh`, `quick-install.ps1`, `quick-mcp.sh`, `quick-mcp.ps1`, `install.py`), `AGENTS.md`, `CONTRIBUTING.md`, and `docs/PLATFORMS.md` added in this repository.
- `/map-route`: map data © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors (ODbL), vector tiles by [OpenFreeMap](https://openfreemap.org) (OpenMapTiles schema), routes by [OSRM](https://project-osrm.org) on the [FOSSGIS](https://routing.openstreetmap.de) servers, places by Nominatim and Photon, drawn with [MapLibre GL JS](https://maplibre.org) (BSD-3). The attribution line stays on every video.
- `/breakdown`: [three.js](https://threejs.org) (MIT).
- Fonts: Inter and Nunito from Google Fonts, and Archivo Black (bundled with `/zachdfilms`), all under the SIL Open Font License.
- `/zachdfilms` generates with Seedance 2.5 through Higgsfield, on your own Higgsfield account. It is named after the 3D what-if explainer style it imitates and is not affiliated with any creator.
