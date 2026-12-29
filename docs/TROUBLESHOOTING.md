# Troubleshooting: If Something Doesn't Work

Common mistakes and quick fixes across **Antigravity, OpenCode, Pi, Kiro, Kilo Code, VS Code / GitHub Copilot, Claude Code, Codex, Cursor, Windsurf, and Gemini CLI** (sourced from [mavgpt.ai/resources/claude-animation-skills](https://mavgpt.ai/resources/claude-animation-skills) and [nilominihan.com/3d](https://nilominihan.com/3d)).

| If this happens | Try this |
| --- | --- |
| Your agent doesn't list `/graph` or the others | Verify the skills are installed in the right folder for your tool (`python3 install.py --list`), then start a **new session** or reload your editor. See [PLATFORMS.md](PLATFORMS.md). |
| Your tool doesn't use slash commands for skills | Ask in plain words: `"Use the graph skill to animate: TikTok 46K, YouTube 69K, Instagram 86K"`. On Codex you can also use `$graph`. |
| `<SKILL_DIR>` wasn't substituted in a command | Run the script using the actual absolute path to the skill folder (e.g., `~/.agents/skills/graph/scripts/render.py`). |
| Your agent doesn't know `/particles`, `/logo-reveal`, or another name from the videos | Those are names for **standalone prompts**, not installed skills. Copy the full prompt from [BONUS-PROMPTS.md](BONUS-PROMPTS.md). |
| The agent can't find your photo, logo, or spreadsheet | Put the file in your current working folder, then mention its file name in the prompt (e.g., `"use beach.jpg"`). |
| You typed `/ZachDFilms` | Skill names are **lowercase**. Type `/zachdfilms`. |
| Python or Chrome is missing | Run `python3 skills/graph/scripts/render.py --check`. Install Python 3 from [python.org](https://www.python.org) and Google Chrome (or `python3 -m playwright install chromium` and `python3 -m pip install playwright imageio-ffmpeg`). On Windows, use `py` instead of `python3`. |
| You got an HTML page instead of an MP4 | You're in a cloud chat or restricted sandbox without a browser/ffmpeg. Run the skill in a local agent or terminal with Python 3, Playwright/Chrome, and ffmpeg. |
| `/map-route` can't find a place | Use the full name and city, like `"Eiffel Tower, Paris"`. It needs internet access. |
| `/zachdfilms` says Higgsfield isn't connected | Run `curl -fsSL https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-mcp.sh \| bash` (Windows: `irm https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-mcp.ps1 \| iex`), reload your tool, sign in/authenticate, and confirm you have credits. See [PLATFORMS.md](PLATFORMS.md). |
| You're running low on Higgsfield credits | Each 5-second 1080p shot uses about **80 credits**. Ask `"How many credits will this use?"` first, or generate the 3D clip in another AI video tool (such as Gemini) and run `finish.py`. |
| The chart shows the wrong numbers | Give every number a label, like `"Mar 200K, Apr 650K"`. |
| `/breakdown` gets a part wrong | Tell the agent what's wrong (e.g., `"the battery sits under the screen"`) and ask it to re-render. |
| A 3D render comes out black | Add `--no-gpu` when running `render.py`. |
| Something fails on Windows | The skills were originally tested on macOS. Use `py` instead of `python3`, run `py install.py`, and paste any error into your agent to fix. |
| The automated install didn't work | Run `python3 install.py --target all --dry-run` to inspect paths, or download [animate-skills-all.zip](https://github.com/bhedanikhilkumar-code/animate-anything/releases/latest/download/animate-skills-all.zip) and copy the 6 folders into your tool's skills folder from [PLATFORMS.md](PLATFORMS.md). |
| Missing Playwright, Chromium, or ffmpeg | Run `python3 install.py --setup-deps` (or pass `--setup-deps` during `quick-install.sh`) to automatically detect and install missing dependencies (uses `~/.animate-skills` venv if system Python is externally managed). |
| Want the latest version later | Re-run the one-command Quick Start, or run `python3 install.py --update --target all`. |
