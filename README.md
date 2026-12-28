# 6 Universal AI Agent Skills to Animate Anything

[![CI](https://github.com/bhedanikhilkumar-code/animate-anything/actions/workflows/ci.yml/badge.svg)](https://github.com/bhedanikhilkumar-code/animate-anything/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/bhedanikhilkumar-code/animate-anything)](https://github.com/bhedanikhilkumar-code/animate-anything/releases/latest)
[![Website](https://img.shields.io/badge/Live%20Site-GitHub%20Pages-ff6b6b)](https://bhedanikhilkumar-code.github.io/animate-anything/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Works across **Antigravity, OpenCode, Pi, Kiro, Kilo Code, VS Code, GitHub Copilot, Claude Code, OpenAI Codex, Cursor, Windsurf, Gemini CLI**, and any agent that supports the open [`agentskills.io`](https://agentskills.io) `SKILL.md` standard (or can run Python 3).

Type a slash command (or ask in plain language) and get a finished vertical video (`1080×1920` MP4), made for real: drawn on your computer from your numbers, real maps and real 3D, or generated with Seedance 2.5.

| Type this | You get | Preview |
|---|---|---|
| `/zachdfilms What if Earth had rings like Saturn?` | A 3D animated what-if explainer: a photoreal CGI shot with the question in big type. Needs the [Higgsfield](https://higgsfield.ai) MCP server with credits (about 80 per 5-second 1080p shot), or your own 3D clip. | <img src="docs/previews/zachdfilms.gif" width="150"> |
| `/minimal-graphics how an idea goes viral` | Your idea explained with simple shapes, moving dots and clean animation. | <img src="docs/previews/minimal-graphics.gif" width="150"> |
| `/stick-figure why do cats knock things off tables?` | A cartoon explainer acted out by stick figures, pets and props, with speech bubbles. | <img src="docs/previews/stick-figure.gif" width="150"> |
| `/breakdown` + a product photo or name | Your product turning in 3D, pulling apart, every piece labelled. | <img src="docs/previews/breakdown.gif" width="150"> |
| `/map-route Times Square to Empire State` | A real 3D map with the route drawing itself between two pins. | <img src="docs/previews/map-route.gif" width="150"> |
| `/graph Mar 200K, Apr 650K, Nov 1.5M` | Your numbers as a chart that builds itself on screen. | <img src="docs/previews/graph.gif" width="150"> |

## Quick Start (One Command — No Git Required)

Pick your platform and paste **one command**:

### macOS / Linux / Git Bash

```bash
curl -fsSL https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-install.sh | bash
```

Want to install into **all** supported AI tools at once?

```bash
curl -fsSL https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-install.sh | bash -s -- --target all
```

### Windows (PowerShell)

```powershell
irm https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-install.ps1 | iex
```

To install into **all** supported AI tools at once:

```powershell
& ([scriptblock]::Create((irm https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-install.ps1))) --target all
```

### No Terminal? Paste This Into Your AI Agent

```text
Download https://github.com/bhedanikhilkumar-code/animate-anything/archive/refs/heads/main.zip, extract it, run `python3 install.py` (or `py install.py` on Windows) to install all six animation skills, and then run `python3 skills/graph/scripts/render.py --check`.
```

### After Installing

1. **Start a new session** (or reload your editor/agent).
2. Type a lowercase command like `/graph Mar 200K, Apr 650K, Nov 1.5M` — or ask in plain words: *"Use the graph skill to animate: TikTok 46K, YouTube 69K, Instagram 86K"*.
3. The first time you make a video, your agent checks Python 3 and offers to install Playwright (records the animation in a headless browser) and `ffmpeg` (encodes the MP4).

> **Specific tool / Deps / MCP in one command?**
> - Pick exact tools: `--target antigravity,opencode,pi,kiro,kilo,copilot,claude,codex,cursor,windsurf,gemini`
> - Auto-install Playwright, Chromium & `ffmpeg`: add `--setup-deps`
> - Auto-configure **Higgsfield MCP** (for `/zachdfilms` only): add `--setup-mcp` — or run MCP setup alone:
>   `curl -fsSL https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-install.sh | bash -s -- --mcp-only --setup-mcp --target all`
> - Update later (no Git needed): `python3 install.py --update --target all`
>
> See [docs/PLATFORMS.md](docs/PLATFORMS.md) for every folder path and MCP config.

## Full Guides & Documentation

- **[Multi-Platform Setup Guide](docs/PLATFORMS.md)** — Exact global/project folders, Higgsfield MCP setup, and tips for every tool.
- **[Complete Workflow Guide](docs/WORKFLOW_GUIDE.md)** — Prerequisites, step-by-step workflow, and styling tips (sourced from [nilominihan.com/3d](https://nilominihan.com/3d) and [mavgpt.ai/resources/claude-animation-skills](https://mavgpt.ai/resources/claude-animation-skills)).
- **[100 More Animations to Make](docs/100-ANIMATION-IDEAS.md)** — Ready-to-paste prompts across all six skills.
- **[Bonus Prompts](docs/BONUS-PROMPTS.md)** — Photo animations, 3D brand styles, 6 logo reveals, spreadsheet charts, and the 3D fingertip zoom film.
- **[Troubleshooting](docs/TROUBLESHOOTING.md)** — Common mistakes and quick fixes.
- **[Post-Processing Helper (`tools/postprocess.py`)](tools/postprocess.py)** — Reframe to `16:9` / `1:1` / `4:5`, mix music or voiceover, and burn in SRT captions.
- **[AGENTS.md](AGENTS.md)** — Open-standard instructions read automatically by coding agents.

## How They Work

Each skill is a self-contained folder (`SKILL.md`, `scripts/`, `assets/`, `examples/`). Your agent turns your request into a small JSON spec (your numbers, two places, product parts, or cartoon beats), checks a still frame, and runs `scripts/render.py` in a headless browser to output a `1080×1920` MP4 in your current folder.

Nothing leaves your computer except map searches and routes (OpenStreetMap community servers) for `/map-route`, Three.js CDN for `/breakdown`, and the prompt you generate on Higgsfield for `/zachdfilms`.

**Requirements:** Python 3.8+, Google Chrome (or Edge / Chromium), Playwright, and `ffmpeg`. Check anytime with:

```bash
python3 ~/.agents/skills/graph/scripts/render.py --check
```

## Contributing & Developers

Want to inspect the code, clone the repository, add new skills, improve templates, or help with Windows/CI/agent support? See **[CONTRIBUTING.md](CONTRIBUTING.md)** for the full developer setup (`git clone`, `--symlink` dev installs, roadmap, and PR checklist).

## Credits and Licenses

- Original skills & code: MIT License — Copyright (c) 2026 Maverick Maltin ([maverickmaltin/claude-animate-skills](https://github.com/maverickmaltin/claude-animate-skills), see [LICENSE](LICENSE)).
- Guide references: [nilominihan.com/3d](https://nilominihan.com/3d) and [mavgpt.ai/resources/claude-animation-skills](https://mavgpt.ai/resources/claude-animation-skills).
- Cross-platform packaging, one-command installers (`quick-install.sh`, `quick-install.ps1`, `install.py`), `AGENTS.md`, `CONTRIBUTING.md`, and `docs/PLATFORMS.md` added in this repository.
- `/map-route`: map data © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors (ODbL), vector tiles by [OpenFreeMap](https://openfreemap.org) (OpenMapTiles schema), routes by [OSRM](https://project-osrm.org) on the [FOSSGIS](https://routing.openstreetmap.de) servers, places by Nominatim and Photon, drawn with [MapLibre GL JS](https://maplibre.org) (BSD-3). The attribution line stays on every video.
- `/breakdown`: [three.js](https://threejs.org) (MIT).
- Fonts: Inter and Nunito from Google Fonts, and Archivo Black (bundled with `/zachdfilms`), all under the SIL Open Font License.
- `/zachdfilms` generates with Seedance 2.5 through Higgsfield, on your own Higgsfield account. It is named after the 3D what-if explainer style it imitates and is not affiliated with any creator.
