# Complete Workflow Guide: 6 Universal Agent Skills to Animate Anything

This guide collects the full setup instructions, step-by-step workflow, and usage tips from:

- **Nilo Minihan:** [nilominihan.com/3d](https://nilominihan.com/3d)
- **Maverick Maltin (original author):** [mavgpt.ai/resources/claude-animation-skills](https://mavgpt.ai/resources/claude-animation-skills)
- **Upstream repository:** [github.com/maverickmaltin/claude-animate-skills](https://github.com/maverickmaltin/claude-animate-skills)
- **Multi-platform setup matrix:** [PLATFORMS.md](PLATFORMS.md)

These skills work across **Antigravity, OpenCode, Pi, Kiro, Kilo Code, VS Code, GitHub Copilot, Claude Code, Codex, Cursor, Windsurf, Gemini CLI**, and any local agent with Python 3. Each skill creates a finished **vertical video (`1080×1920` MP4, about 5 to 7 seconds long)**, ready for Reels and TikTok.

---

## 01. What You Need

1. **Any local AI coding agent or terminal** with shell access: Antigravity, OpenCode, Pi, Kiro, Kilo Code, VS Code / GitHub Copilot, Claude Code, Codex, Cursor, Windsurf, Gemini CLI, or a plain terminal.
   - Cloud-only chats without a browser or shell usually cannot encode MP4s (the skills can still output an interactive HTML animation page as a fallback).
2. **Python 3 and Google Chrome (or Edge / Chromium).**
   - The first time you make a video, your agent checks your computer and offers to install anything missing: **Playwright** (records the animation in a headless browser) and **ffmpeg** (encodes the MP4).
   - Check manually anytime: `python3 skills/graph/scripts/render.py --check`.
3. **For `/zachdfilms` only:** a **Higgsfield account with credits**, connected via MCP (`https://mcp.higgsfield.ai/mcp`).
   - Uses Seedance 2.5 through Higgsfield (~**80 credits per 5-second 1080p shot**).
   - **No Higgsfield?** Generate the 3D clip in another AI video tool (e.g., Gemini), then pass it to `skills/zachdfilms/scripts/finish.py` to add the title overlay.
   - The other five skills (`/minimal-graphics`, `/stick-figure`, `/breakdown`, `/map-route`, `/graph`) are **100% free to run**.
4. **Internet connection** for `/map-route` (OpenStreetMap places & OSRM routes) and `/breakdown` (Three.js CDN).

---

## 02. Install All Six Skills (One Command — Any Platform)

### Option A: macOS / Linux / Git Bash

```bash
# Install into ~/.agents/skills/ + every detected platform
curl -fsSL https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-install.sh | bash

# Or install into ALL supported platforms globally
curl -fsSL https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-install.sh | bash -s -- --target all
```

### Option B: Windows (PowerShell)

```powershell
irm https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-install.ps1 | iex
```

*(For `--target all`, specific platforms, project-level installs, and folder paths, see [PLATFORMS.md](PLATFORMS.md). For developer `git clone` setup, see [CONTRIBUTING.md](../CONTRIBUTING.md).)*

### Option C: Let your agent install them

Paste this into any coding agent:

```text
Download https://github.com/bhedanikhilkumar-code/animate-anything/archive/refs/heads/main.zip, extract it, run `python3 install.py` (or `py install.py` on Windows) so all six animation skills are installed in your skills directory, and then run `python3 skills/graph/scripts/render.py --check`.
```

Start a **new session** and confirm all six appear (lowercase):
`/zachdfilms`, `/minimal-graphics`, `/stick-figure`, `/breakdown`, `/map-route`, `/graph`.

*(On agents without slash commands, ask in natural language, e.g., `"Use the graph skill to animate..."`.)*

---

## 03. Connect Higgsfield MCP (One Command — for `/zachdfilms` only)

The easiest way to configure **Higgsfield MCP** (`https://mcp.higgsfield.ai/mcp`) safely across all your tools (preserves existing servers + makes `.bak` backups):

```bash
# macOS / Linux / Git Bash (MCP only)
curl -fsSL https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-install.sh | bash -s -- --mcp-only --setup-mcp

# Or install Skills + Playwright/Chromium/ffmpeg + Higgsfield MCP together:
curl -fsSL https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-install.sh | bash -s -- --target all --setup-deps --setup-mcp
```

*(Windows PowerShell: `& ([scriptblock]::Create((irm https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-install.ps1))) --mcp-only --setup-mcp` — see [PLATFORMS.md](PLATFORMS.md) for every config file written and manual setup.)*

Then reload your tool and sign in once inside it (e.g., `/mcp`, `opencode mcp auth higgsfield`, `codex mcp login higgsfield`, or Plugins → MCP Servers → Authenticate).

> **Tip:** Want to know the cost first? Ask *"How many credits will this use?"* before generating.

---

## 04. Step-by-Step Workflow

1. Trigger the lowercase skill command (or ask naturally to use the skill) with your idea.
2. Most animations finish in **under a minute** (`/zachdfilms` takes a few minutes while Higgsfield renders the 3D shot).
3. Your agent writes a small **JSON spec** (numbers, route, product parts, or cartoon beats), checks a still frame PNG, runs `scripts/render.py` in a headless browser, and encodes the MP4.
4. Both the **MP4** and its **JSON settings file** are saved in your current working folder, so you can ask for tweaks in plain words and re-render.

### Quick Reference Table

| Command | Example to Type | What You Get | Extra Needs |
| --- | --- | --- | --- |
| `/zachdfilms` | `/zachdfilms What if a mosquito bites you?` | Photoreal 3D what-if explainer with the question in big type | Higgsfield MCP + credits (~80/shot) or own clip |
| `/minimal-graphics` | `/minimal-graphics how compound interest works` | Simple shapes, moving dots, and clean animation | Nothing extra |
| `/stick-figure` | `/stick-figure why are yawns contagious?` | Cartoon explainer acted out by stick figures with speech bubbles | Nothing extra |
| `/breakdown` | `/breakdown` + photo of your phone (or product name) | Product turning in 3D, pulling apart with every piece labeled | Internet |
| `/map-route` | `/map-route The Spire to St Stephen's Green, Dublin` | Real 3D map with the route drawing itself between two pins | Internet |
| `/graph` | `/graph TikTok 46K, YouTube 69K, Instagram 86K` | Chart that builds itself on screen | Nothing extra |

### Styling Tip

Add one line on how it should look and the skill follows it:

- `"dark background"`
- `"in my brand orange #FF5A1F"`
- `"make it 6 seconds"`

---

## 05. Running the Scripts Manually (No AI Agent Needed)

```bash
python3 skills/graph/scripts/render.py skills/graph/examples/instagram-followers.json --out followers.mp4
python3 skills/map-route/scripts/route.py "Eiffel Tower, Paris" "Louvre, Paris" --labels "Eiffel Tower" "Louvre" --mode walk --out map.json
python3 skills/map-route/scripts/render.py map.json --out map.mp4
```

See each skill's `SKILL.md` and `examples/` folder for full JSON options.

---

## 06. Optional Post-Processing (Aspect Ratios, Music, Voiceover & Captions)

Most skills export silent `9:16` (`1080×1920`) MP4s. Use [`tools/postprocess.py`](../tools/postprocess.py) to convert any video for YouTube (`16:9`), Square (`1:1`), or Instagram Feed (`4:5`), mix background music or voiceover, and burn in SRT captions:

```bash
# Reframe vertical 9:16 video to YouTube 16:9 with blurred background
python3 tools/postprocess.py graph-demo.mp4 --ratio 16:9 --fit blur --out graph-youtube.mp4

# Mix background music with gentle fade-out
python3 tools/postprocess.py graph-demo.mp4 --audio music.mp3 --volume 0.3 --fade-out 1.0 --out graph-music.mp4

# Add voiceover + auto-ducked background music + SRT captions
python3 tools/postprocess.py graph-demo.mp4 \
  --audio music.mp3 --voiceover voice.mp3 --srt captions.srt \
  --ratio 4:5 --out graph-final.mp4
```

*(Also supports `--fit pad --bg-color #111111`, `--fit crop`, custom `--size WxH`, `--check`, and `--dry-run`.)*
