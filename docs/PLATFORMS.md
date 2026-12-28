# Multi-Platform Setup Guide

All 6 skills in this repository follow the open **[Agent Skills (`agentskills.io`)](https://agentskills.io)** specification with **no platform lock-in**. Each skill folder contains a self-contained `SKILL.md`, `scripts/`, `assets/`, and `examples/` — and the scripts resolve paths automatically from `__file__`.

---

## Quick Universal Install (No Git Required)

### macOS / Linux / Git Bash

```bash
# 1. Recommended: install into ~/.agents/skills/ + every detected platform
curl -fsSL https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-install.sh | bash

# 2. Or install into ALL supported platforms at once
curl -fsSL https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-install.sh | bash -s -- --target all

# 3. Or pick specific platforms
curl -fsSL https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-install.sh | bash -s -- --target antigravity,opencode,pi,kiro,kilo,copilot,claude

# 4. Or install into a project workspace instead of globally
curl -fsSL https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-install.sh | bash -s -- --scope project --project-dir /path/to/your-project --target all
```

### Windows (PowerShell)

```powershell
# Recommended: detected platforms + universal ~/.agents/skills/
irm https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-install.ps1 | iex

# Install into ALL supported platforms at once
& ([scriptblock]::Create((irm https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-install.ps1))) --target all
```

> **Developers / Contributors:** For cloning, symlinks (`--symlink`), testing, and contributing, see [CONTRIBUTING.md](../CONTRIBUTING.md).

---

## Platform Compatibility Matrix

| Platform | Installer Key | Global Path (all projects) | Project Path (workspace) | Notes |
| --- | --- | --- | --- | --- |
| **Universal (`agentskills.io`)** | `agents` | `~/.agents/skills/` | `.agents/skills/` | Shared open-standard folder read by multiple agents |
| **Google Antigravity** | `antigravity` | `~/.gemini/config/skills/` | `.agents/skills/` | Native progressive-disclosure discovery |
| **OpenCode** | `opencode` | `~/.config/opencode/skills/` | `.opencode/skills/` | Also reads `.agents/skills/` and `.claude/skills/` |
| **Pi Coding Agent** | `pi` | `~/.pi/agent/skills/` | `.pi/skills/` | Also reads `.agents/skills/` |
| **Kiro (IDE & CLI)** | `kiro` | `~/.kiro/skills/` | `.kiro/skills/` | Also reads `.agents/skills/` |
| **Kilo Code** | `kilo` | `~/.kilo/skills/` | `.kilo/skills/` | Current documented Kilo path |
| **Kilo Code (legacy)** | `kilocode` | `~/.kilocode/skills/` | `.kilocode/skills/` | Legacy compatibility path |
| **VS Code / GitHub Copilot** | `copilot` (or `vscode`) | `~/.copilot/skills/` | `.github/skills/` | Works in Copilot Chat, Agent mode, CLI & Cloud Agent; also reads `.agents/skills/` |
| **Claude Code** | `claude` | `~/.claude/skills/` | `.claude/skills/` | Works in desktop Code tab & `claude` CLI |
| **OpenAI Codex** | `codex` | `~/.codex/skills/` | `.agents/skills/` | Invoke naturally or with `$skill-name` |
| **Cursor** | `cursor` | `~/.cursor/skills/` | `.cursor/skills/` | Also reads `.agents/skills/` |
| **Windsurf** | `windsurf` | `~/.windsurf/skills/` | `.windsurf/skills/` | Also reads `.agents/skills/` |
| **Gemini CLI** | `gemini` | `~/.gemini/skills/` | `.gemini/skills/` | Also reads `.agents/skills/` |

---

## Universal Prompt to Let Any Agent Install Them

Paste this into **any** coding agent (Antigravity, OpenCode, Pi, Kiro, Kilo Code, VS Code / GitHub Copilot, Claude Code, Codex, Cursor, etc.):

```text
Clone https://github.com/bhedanikhilkumar-code/animate-anything and run `python3 install.py` (or pass `--target <your-platform>`) so all six animation skills are installed in your skills directory. Then run `python3 skills/graph/scripts/render.py --check`.
```

---

## How to Trigger Skills Across Platforms

* **Slash commands** (platforms that expose skills as `/command`): type `/graph`, `/map-route`, `/minimal-graphics`, `/stick-figure`, `/breakdown`, or `/zachdfilms` (always **lowercase**).
* **Natural language** (any platform, including agents without slash commands): simply ask:
  * *"Use the `graph` skill to animate: TikTok 46K, YouTube 69K, Instagram 86K"*
  * *"Use the `map-route` skill: Eiffel Tower, Paris to Louvre, Paris"*
  * *"Use the `breakdown` skill for a mechanical keyboard"*
  * *"Use the `stick-figure` skill: why are yawns contagious?"*
  * *"Use the `minimal-graphics` skill: how compound interest works"*
  * *"Use the `zachdfilms` skill: What if the Moon disappeared?"*
* **Codex-style mention:** `$graph Mar 200K, Apr 650K, Nov 1.5M`.

---

## Connecting Higgsfield MCP (One Command — for `/zachdfilms` only)

The other **5 skills are 100% free and need no MCP server**. For `/zachdfilms`, auto-configure the remote HTTP MCP server (`https://mcp.higgsfield.ai/mcp`) safely across all your tools with **one command** (preserves existing servers, creates a `.bak` backup, skips JSONC files with comments):

### macOS / Linux / Git Bash

```bash
# Configure MCP only (detected tools)
curl -fsSL https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-install.sh | bash -s -- --mcp-only --setup-mcp

# Or configure MCP on ALL supported platforms at once
curl -fsSL https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-install.sh | bash -s -- --mcp-only --setup-mcp --target all

# Full setup (Skills + Playwright/Chromium/ffmpeg + Higgsfield MCP) in ONE command
curl -fsSL https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-install.sh | bash -s -- --target all --setup-deps --setup-mcp
```

### Windows (PowerShell)

```powershell
& ([scriptblock]::Create((irm https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-install.ps1))) --mcp-only --setup-mcp --target all
```

### Exact MCP Config Files Written

| Platform | Global Config | Project Config (`--scope project`) | Entry Field |
| --- | --- | --- | --- |
| **Antigravity** | `~/.gemini/config/mcp_config.json` | — | `mcpServers.higgsfield.serverUrl` |
| **OpenCode** | `~/.config/opencode/opencode.json` | `./opencode.json` | `mcp.higgsfield` (`type: "remote"`) |
| **Pi** | `~/.pi/agent/mcp.json` | `./.pi/mcp.json` | `mcpServers.higgsfield.url` *(needs `pi-mcp-adapter`)* |
| **Kiro (IDE & CLI)** | `~/.kiro/settings/mcp.json` | `./.kiro/settings/mcp.json` | `mcpServers.higgsfield.url` |
| **Kilo Code** | `~/.config/kilo/kilo.json` | `./kilo.json` | `mcp.higgsfield` (`type: "remote"`) |
| **Kilo Code (legacy)** | — | `./.kilocode/mcp.json` | `mcpServers.higgsfield` (`type: "streamable-http"`) |
| **VS Code / Copilot** | `~/.copilot/mcp-config.json` *(Copilot CLI)* | `./.vscode/mcp.json` *(VS Code)* | `mcpServers` / `servers` (`type: "http"`) |
| **Claude Code** | `~/.claude.json` | `./.mcp.json` | `mcpServers.higgsfield` (`type: "http"`) |
| **OpenAI Codex** | `~/.codex/config.toml` | `./.codex/config.toml` | `[mcp_servers.higgsfield]` (`url = ...`) |
| **Cursor** | `~/.cursor/mcp.json` | `./.cursor/mcp.json` | `mcpServers.higgsfield.url` |
| **Windsurf** | `~/.codeium/windsurf/mcp_config.json` | — | `mcpServers.higgsfield.serverUrl` |
| **Gemini CLI** | `~/.gemini/settings.json` | `./.gemini/settings.json` | `mcpServers.higgsfield.httpUrl` |

To remove the entry later: `python3 install.py --remove-mcp --mcp-only --target all`.

> **Final step:** Remote MCP servers use OAuth/account sign-in inside your tool (no passwords or tokens are stored in config files). After running `--setup-mcp`, restart/reload your tool and click **Connect / Authenticate** (or run `/mcp`, `opencode mcp auth higgsfield`, or `codex mcp login higgsfield`).
>
> **No Higgsfield account?** Generate the 9:16 5-second clip in another AI video tool (such as Gemini), save it as `zach-<slug>-raw.mp4`, and run `python3 skills/zachdfilms/scripts/finish.py --clip zach-<slug>-raw.mp4 --title "Line 1|Line 2?" --out zach-<slug>.mp4`.

---

## Tools That Don't Have Native `SKILL.md` Discovery

Even in plain terminal agents, custom assistants, or editors without automatic skill loading, the skills still work:
1. Reference `AGENTS.md` or paste the relevant `skills/<name>/SKILL.md`.
2. Or run the Python scripts directly from any shell:
   ```bash
   python3 skills/graph/scripts/render.py skills/graph/examples/instagram-followers.json --out followers.mp4
   python3 skills/map-route/scripts/route.py "Eiffel Tower, Paris" "Louvre, Paris" --labels "Eiffel Tower" "Louvre" --mode walk --out map.json
   python3 skills/map-route/scripts/render.py map.json --out map.mp4
   ```
