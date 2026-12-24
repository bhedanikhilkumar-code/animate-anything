# 6 Universal AI Agent Skills to Animate Anything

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

## Universal Install (Any Platform)

### Option 1: One-command installer (Windows, macOS, Linux)

```bash
git clone https://github.com/bhedanikhilkumar-code/animate-anything.git
cd animate-anything

# Install into ~/.agents/skills/ + every detected tool
python3 install.py

# Or install into ALL supported platforms (Antigravity, OpenCode, Pi, Kiro,
# Kilo Code, VS Code / GitHub Copilot, Claude Code, Codex, Cursor, Windsurf, Gemini CLI)
python3 install.py --target all

# Or target specific tools
python3 install.py --target antigravity,opencode,pi,kiro,kilo,copilot,claude

# Or install into a project workspace (.agents/skills, .github/skills, .kiro/skills, etc.)
python3 install.py --scope project --project-dir /path/to/your-project --target all
```

On Windows, use `py install.py ...`. On macOS/Linux/Git Bash, `bash install.sh ...` also works. Add `--symlink` to link instead of copying, `--dry-run` to preview, `--list` to see every path, or `--uninstall` to remove.

### Option 2: Paste into any AI coding agent

```text
Clone https://github.com/bhedanikhilkumar-code/animate-anything and run `python3 install.py` (or `--target <platform>`) to install all six animation skills into your skills directory. Then run `python3 skills/graph/scripts/render.py --check`.
```

### Option 3: Manual install

Download [animate-skills-all.zip](https://github.com/maverickmaltin/claude-animate-skills/releases/latest/download/animate-skills-all.zip) (upstream) or copy the 6 folders in `skills/` into your platform's skills folder:

- **Universal (`agentskills.io`):** `~/.agents/skills/` (or `.agents/skills/`)
- **Antigravity:** `~/.gemini/config/skills/` (or `.agents/skills/`)
- **OpenCode:** `~/.config/opencode/skills/` (or `.opencode/skills/`)
- **Pi:** `~/.pi/agent/skills/` (or `.pi/skills/`)
- **Kiro:** `~/.kiro/skills/` (or `.kiro/skills/`)
- **Kilo Code:** `~/.kilo/skills/` (legacy: `~/.kilocode/skills/`)
- **VS Code / GitHub Copilot:** `~/.copilot/skills/` (or `.github/skills/`)
- **Claude Code:** `~/.claude/skills/` (or `.claude/skills/`)
- **Codex:** `~/.codex/skills/` (or `.agents/skills/`)
- **Cursor / Windsurf / Gemini CLI:** `~/.cursor/skills/`, `~/.windsurf/skills/`, `~/.gemini/skills/`

Start a new session and type `/graph`, `/map-route`, ... (or ask naturally: *"Use the graph skill to animate..."*). The command names are lowercase: `/zachdfilms`, `/minimal-graphics`, `/stick-figure`, `/breakdown`, `/map-route`, `/graph`.

The first time you render, your agent checks Python 3 and, if missing, offers to install Playwright (records the animation in a headless browser) and ffmpeg (encodes the MP4).

## Full Guides & Documentation

- **[Multi-Platform Setup Guide](docs/PLATFORMS.md)** — Exact global/project folders, MCP config for every tool, and non-`SKILL.md` usage.
- **[Complete Workflow Guide](docs/WORKFLOW_GUIDE.md)** — Prerequisites, Higgsfield MCP setup, step-by-step workflow, and styling tips (sourced from [nilominihan.com/3d](https://nilominihan.com/3d) and [mavgpt.ai/resources/claude-animation-skills](https://mavgpt.ai/resources/claude-animation-skills)).
- **[100 More Animations to Make](docs/100-ANIMATION-IDEAS.md)** — Ready-to-paste prompts across all six skills.
- **[Bonus Prompts](docs/BONUS-PROMPTS.md)** — Photo animations, 3D brand styles, 6 logo reveals, spreadsheet charts, and the 3D fingertip zoom film.
- **[Troubleshooting](docs/TROUBLESHOOTING.md)** — Common mistakes and quick fixes.
- **[AGENTS.md](AGENTS.md)** — Open-standard instructions read automatically by coding agents.

## How they work

Each folder is a standard **Agent Skill**: a `SKILL.md` with instructions, `scripts/` it runs, `assets/` (the animation page, or a font), and `examples/`. The agent turns your request into a small JSON spec (your numbers, your two places, the parts of your product, the beats of the cartoon), checks a frame, and `scripts/render.py` opens the skill's animation page in a headless browser, records it frame by frame, and encodes the MP4. Paths are resolved relative to each script, so nothing is tied to any single vendor or IDE.

Nothing leaves your computer except map searches and routes (OpenStreetMap community servers) for `/map-route`, Three.js CDN for `/breakdown`, and the prompt you generate on Higgsfield for `/zachdfilms`.

You can also run them directly from any terminal (no AI agent required):

```bash
python3 skills/graph/scripts/render.py skills/graph/examples/instagram-followers.json --out followers.mp4
python3 skills/map-route/scripts/route.py "Eiffel Tower, Paris" "Louvre, Paris" --labels "Eiffel Tower" "Louvre" --mode walk --out map.json
python3 skills/map-route/scripts/render.py map.json --out map.mp4
```

Requirements: Python 3.8+, Google Chrome (or `python3 -m playwright install chromium`), `pip install playwright`, and ffmpeg (`brew install ffmpeg` on macOS, or `pip install imageio-ffmpeg`). Check anytime with:

```bash
python3 skills/graph/scripts/render.py --check
```

## Credits and licenses

- Original skills & code: MIT License — Copyright (c) 2026 Maverick Maltin ([maverickmaltin/claude-animate-skills](https://github.com/maverickmaltin/claude-animate-skills), see [LICENSE](LICENSE)).
- Guide references: [nilominihan.com/3d](https://nilominihan.com/3d) and [mavgpt.ai/resources/claude-animation-skills](https://mavgpt.ai/resources/claude-animation-skills).
- Cross-platform packaging (`install.py`, `install.sh`, `AGENTS.md`, `docs/PLATFORMS.md`, and platform-neutral `SKILL.md` updates) added in this repository.
- `/map-route`: map data © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors (ODbL), vector tiles by [OpenFreeMap](https://openfreemap.org) (OpenMapTiles schema), routes by [OSRM](https://project-osrm.org) on the [FOSSGIS](https://routing.openstreetmap.de) servers, places by Nominatim and Photon, drawn with [MapLibre GL JS](https://maplibre.org) (BSD-3). The attribution line stays on every video.
- `/breakdown`: [three.js](https://threejs.org) (MIT).
- Fonts: Inter and Nunito from Google Fonts, and Archivo Black (bundled with `/zachdfilms`), all under the SIL Open Font License.
- `/zachdfilms` generates with Seedance 2.5 through Higgsfield, on your own Higgsfield account. It is named after the 3D what-if explainer style it imitates and is not affiliated with any creator.
