# Troubleshooting: If Something Doesn't Work

Common mistakes and quick fixes from [mavgpt.ai/resources/claude-animation-skills](https://mavgpt.ai/resources/claude-animation-skills) and [nilominihan.com/3d](https://nilominihan.com/3d).

| If this happens | Try this |
| --- | --- |
| Claude doesn't know `/graph` or the others | Start a **new session** so it loads the new skills, then type `/` to check they're listed. |
| Claude doesn't know `/particles`, `/logo-reveal`, or another name from the videos | Those are names for **prompts**, not installed skills. Copy the full prompt from [BONUS-PROMPTS.md](BONUS-PROMPTS.md). |
| Claude can't find your photo, logo, or spreadsheet | Put the file in the folder Claude Code is working in, then mention its file name in the prompt (e.g., `"use beach.jpg"`). |
| You typed `/ZachDFilms` | Skill names are **lowercase**. Type `/zachdfilms`. |
| Claude says Python or Chrome is missing | Say yes when Claude offers to install what it needs. If it can't, install Python 3 from [python.org](https://www.python.org) and Google Chrome, then try again. You can also run `python3 skills/graph/scripts/render.py --check`. |
| You got a page that plays the animation, not an MP4 | You're in the Claude app (web/mobile). For the finished MP4, use **Claude Code** on a computer (the Code tab in the Claude desktop app or `claude` CLI). |
| `/map-route` can't find a place | Use the full name and city, like `"Eiffel Tower, Paris"`. It needs internet access. |
| `/zachdfilms` says Higgsfield isn't connected | Connect it under **Plugins → + Add → Add custom connector** (or Customize → Connectors on some accounts) using `https://mcp.higgsfield.ai/mcp`, sign in, and confirm you have credits. Then start a new session. |
| You're running low on Higgsfield credits | Each 5-second 1080p shot uses about **80 credits**. Ask `"How many credits will this use?"` first. Or generate the 3D clip in another AI video tool (such as Gemini) instead. |
| The chart shows the wrong numbers | Give every number a label, like `"Mar 200K, Apr 650K"`. |
| `/breakdown` gets a part wrong | Tell Claude what's wrong (e.g., `"the battery sits under the screen"`) and ask for a new version. |
| Something fails on Windows | The skills were tested on a Mac. Paste the error into Claude Code and ask it to fix it. |
| The install message didn't work | Install by hand: download [animate-skills-all.zip](https://github.com/maverickmaltin/claude-animate-skills/releases/latest/download/animate-skills-all.zip), unzip it, move the six folders into `~/.claude/skills` (or `C:\Users\<you>\.claude\skills`), and start a new session. |
