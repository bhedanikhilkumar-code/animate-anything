# Contributing to `animate-anything`

Thank you for helping make **animate-anything** better for everyone across all AI coding platforms! This guide is for **developers and contributors**. If you just want to install and use the skills, see the one-command Quick Start in [README.md](README.md).

---

## 1. Developer Setup (`git clone`)

```bash
# 1. Fork the repository on GitHub, then clone your fork
git clone https://github.com/<your-username>/animate-anything.git
cd animate-anything

# 2. Add upstream remote (optional, to stay in sync)
git remote add upstream https://github.com/bhedanikhilkumar-code/animate-anything.git

# 3. Create a feature branch
git checkout -b feat/my-improvement

# 4. Link skills into your local agent(s) so edits apply immediately
python3 install.py --target detected --symlink
# (or target all platforms: python3 install.py --target all --symlink)
```

> **Windows:** Replace `python3` with `py` (symlinks may require Developer Mode or running as Administrator; omit `--symlink` to copy instead).

To stay up to date with `upstream/main`:

```bash
git fetch upstream
git rebase upstream/main
```

---

## 2. Repository Architecture

```text
animate-anything/
├── AGENTS.md                 # Open-standard instructions read by AI coding agents
├── README.md                 # Normal-user Quick Start & overview (keep jargon-free!)
├── CONTRIBUTING.md           # You are here — dev setup, standards & roadmap
├── LICENSE                   # MIT License (copyright Maverick Maltin preserved)
├── install.py                # Cross-platform installer (Python 3 stdlib only)
├── install.sh                # Unix wrapper for install.py
├── quick-install.sh          # One-command macOS/Linux installer (no git needed)
├── quick-install.ps1         # One-command Windows PowerShell installer (no git needed)
├── docs/
│   ├── PLATFORMS.md          # Multi-platform paths, triggers & MCP configs
│   ├── WORKFLOW_GUIDE.md     # End-to-end user setup & usage workflow
│   ├── 100-ANIMATION-IDEAS.md# 100 ready-to-paste prompts across the 6 skills
│   ├── BONUS-PROMPTS.md      # Standalone prompt packs
│   ├── TROUBLESHOOTING.md    # Common mistakes & fixes
│   └── previews/             # Preview GIFs for README
└── skills/
    ├── breakdown/            # 3D exploding product explainer (Three.js)
    ├── graph/                # Animated bar/line charts
    ├── map-route/            # Real 3D map route (OpenStreetMap + OSRM + MapLibre)
    ├── minimal-graphics/     # Clean shape & dot motion explainers
    ├── stick-figure/         # Cartoon stick-figure explainers
    └── zachdfilms/           # 3D what-if explainer (Higgsfield MCP + ffmpeg overlay)
```

Each skill folder follows the open **[Agent Skills (`agentskills.io`)](https://agentskills.io)** format:

- `SKILL.md` — YAML frontmatter (`name`, `description`, `license`) + step-by-step agent instructions.
- `scripts/` — Self-contained Python 3 scripts (must resolve paths via `__file__`, never hardcoded folders).
- `assets/` — HTML animation templates and bundled fonts (with license files like `OFL.txt`).
- `examples/` — Valid JSON specs that double as smoke-test inputs.

---

## 3. Core Design Rules (Keep It Universal)

1. **No platform lock-in:** Do not use vendor-only variables like `${CLAUDE_SKILL_DIR}`. Always use `<SKILL_DIR>` in `SKILL.md` and explain that it resolves to the directory containing `SKILL.md`.
2. **Keep `install.py` zero-dependency:** Use Python 3 standard library only so it runs anywhere with zero `pip install`.
3. **Keep `README.md` beginner-friendly:** Put one-command setup and visual previews in `README.md`; put `git`, dev flags, architecture, and contributor workflows here in `CONTRIBUTING.md`.
4. **Never break offline/free skills:** `/minimal-graphics`, `/stick-figure`, `/breakdown`, `/map-route`, and `/graph` must remain free to run without paid API keys.
5. **Respect licenses & attribution:** Preserve the MIT copyright notice (`Maverick Maltin`) in `LICENSE`, keep OpenStreetMap attribution visible on `/map-route` videos, and include license files (e.g., `OFL.txt`) for any bundled fonts or assets.
6. **Clean cross-platform paths:** Use `pathlib.Path` in Python and support macOS, Linux, and Windows (`py` vs `python3`).

---

## 4. High-Impact Improvements Developers Can Help Build

Here are the best areas to collaborate on and open Issues or Pull Requests:

### A. New Animation Skills & Formats
- **New `skills/<name>/` packs:** Turn popular bonus concepts from [`docs/BONUS-PROMPTS.md`](docs/BONUS-PROMPTS.md) into full, deterministic skills (e.g., `/logo-reveal`, `/particles`, `/bar-chart-race`, `/receipt-print`, `/coin-rain`, `/kinetic-text`).
- **Multiple aspect ratios:** Add clean presets for `16:9` (YouTube), `1:1` (square), and `4:5` (feed posts) alongside the default `1080×1920` vertical format.
- **Audio & captions:** Optional background music mixing, sound-effect cues, TTS voiceover sync, and burned-in animated subtitles via `ffmpeg`.

### B. Automated Quality, Testing & CI
- **GitHub Actions workflow (`.github/workflows/ci.yml`):**
  - Run `python3 -m py_compile` on `install.py` and every `skills/*/scripts/*.py`.
  - Validate every `examples/*.json` file against valid JSON and expected schema keys.
  - Validate every `SKILL.md` frontmatter (`name`, `description`, lowercase folder match, no vendor-only `${CLAUDE_SKILL_DIR}` leaks).
  - Run `install.py` smoke tests (`--target all`, `--scope project`, `--symlink`, `--uninstall`) on `ubuntu-latest`, `macos-latest`, and `windows-latest`.
  - Check `quick-install.sh` with `shellcheck`.
- **Visual regression snapshots:** Render `--still end` frames from `examples/*.json` in CI so template edits can be visually inspected in PRs.

### C. Better Cross-Platform & Installer Experience
- **Auto-update command:** Add `python3 install.py --update` to pull the latest release cleanly for normal users.
- **One-command dependency bootstrap:** Add an optional `--setup-deps` flag that checks/installs `playwright`, Chromium, and `imageio-ffmpeg` safely (supporting `venv` on externally-managed Linux Python installs).
- **Support new AI agents:** Keep `PLATFORMS` in `install.py` and [`docs/PLATFORMS.md`](docs/PLATFORMS.md) up to date as new coding agents adopt `agentskills.io` (e.g., Zed, Amp, Roo Code, Cline, Continue, Goose, etc.).
- **Windows polish:** Improve font fallback, subprocess encoding (`utf-8`), and headless GPU/SwiftShader handling in `render.py` on Windows.

### D. Rendering Performance & Reliability
- **Offline Three.js / MapLibre option:** Optionally bundle or cache frontend libraries so `/breakdown` can render reliably offline and faster inside restricted networks.
- **Faster video encoding:** Support optional parallel frame capture or hardware acceleration (`h264_videotoolbox` / `nvenc`) when available, falling back cleanly to `libx264`.
- **Better error messages:** Print actionable fixes when Nominatim/OSRM rate-limits `/map-route`, when Chrome fails to launch, or when `ffmpeg` is missing.

### E. Pluggable Backends for `/zachdfilms`
- Add clean helper scripts/adapters for alternative AI video generators (so users without Higgsfield credits can still automate clip generation + title compositing cleanly).

### F. Documentation & Community Examples
- Add real-world `examples/*.json` specs and preview GIFs for edge cases (long labels, negative numbers, dark/light themes, multi-language text/UTF-8 fonts like Devanagari/Arabic/CJK).
- Translate guides or create short walkthrough videos for beginners.

---

## 5. Testing Checklist Before Opening a PR

Run these checks locally before submitting your pull request:

```bash
# 1. Python syntax check
python3 -m py_compile install.py skills/*/scripts/*.py

# 2. Check no vendor-only variables slipped back in
rg -n "CLAUDE_SKILL_DIR" skills/ || echo "OK: none found"

# 3. Smoke-test installer
python3 install.py --list
python3 install.py --target all --dry-run

# 4. Validate all example JSON files
python3 -c '
import json, pathlib
for p in sorted(pathlib.Path("skills").glob("*/examples/*.json")):
    json.loads(p.read_text(encoding="utf-8"))
    print("OK:", p)
'

# 5. If you changed a skill template/script, render a check frame & MP4
python3 skills/graph/scripts/render.py --check
python3 skills/graph/scripts/render.py skills/graph/examples/instagram-followers.json --still end --out /tmp/graph-check.png
```

---

## 6. How to Submit Changes

1. **Search existing issues/PRs first** to avoid duplicate work.
2. **Open an issue for big changes** (like new skills or breaking JSON schema changes) so we can agree on the design before you write a lot of code.
3. **Keep PRs focused:** one logical change per PR.
4. **Include screenshots or preview GIFs** if you change any visual animation template.
5. **Describe how you tested** (OS, Python version, and which AI agent(s) you verified it in).

---

## 7. Security & Respect

- Never commit API keys, tokens, or personal data.
- Keep shell/PowerShell installers transparent, readable, and free of obfuscated code.
- Be welcoming and constructive in code reviews and issues.
