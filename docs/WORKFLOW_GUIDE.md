# Complete Workflow Guide: 6 Claude Skills to Animate Anything

This guide collects the full setup instructions, step-by-step workflow, and usage tips from:

- **Nilo Minihan:** [nilominihan.com/3d](https://nilominihan.com/3d)
- **Maverick Maltin (original author):** [mavgpt.ai/resources/claude-animation-skills](https://mavgpt.ai/resources/claude-animation-skills)
- **Upstream repository:** [github.com/maverickmaltin/claude-animate-skills](https://github.com/maverickmaltin/claude-animate-skills)

Each skill creates a finished **vertical video (`1080×1920` MP4, about 5 to 7 seconds long)**, ready for Reels and TikTok.

---

## 01. What You Need

1. **Claude Code on a computer:** the **Code** tab in the Claude desktop app, or `claude` in a terminal. Needs a **paid Claude plan (Pro or higher)**.
   - These skills do **not** render MP4s on the free plan or in a normal Claude chat (if you type the commands there, you get text back instead of a video).
   - They also load in the Claude app, but there they usually cannot run a browser to make the MP4.
2. **Python 3 and Google Chrome.**
   - The first time you make a video, Claude checks your computer and offers to install anything missing: **Playwright** (records the animation in a headless browser) and **ffmpeg** (encodes the MP4). Say yes when it asks.
   - To check requirements manually: `python3 skills/graph/scripts/render.py --check`.
3. **For `/zachdfilms` only:** a **Higgsfield account with credits**, connected to Claude.
   - Uses Seedance 2.5 through Higgsfield.
   - Costs about **80 credits per 5-second 1080p shot**.
   - **No Higgsfield?** You can make the 3D clip in another AI video tool instead (for example, Gemini; availability/limits change often, so check your own account).
   - The other five skills (`/minimal-graphics`, `/stick-figure`, `/breakdown`, `/map-route`, `/graph`) are **free to run**.
4. **Internet connection** for `/map-route` (OpenStreetMap places and OSRM routes) and `/breakdown` (Three.js / product lookup when needed).

---

## 02. Install All Six Skills

### Option A: One-message install in Claude Code (recommended)

Start a Claude Code session and paste:

```text
Install the six skills from https://github.com/bhedanikhilkumar-code/animate-anything into my ~/.claude/skills folder.
```

*(Or from the original upstream repo: `https://github.com/maverickmaltin/claude-animate-skills`.)*

Start a **new session** and type `/` to verify all six appear:

- `/zachdfilms`
- `/minimal-graphics`
- `/stick-figure`
- `/breakdown`
- `/map-route`
- `/graph`

> **Important:** Skill names are **lowercase** (type `/zachdfilms`, not `/ZachDFilms`).

### Option B: Manual install

1. Clone this repository or download the upstream ZIP: [animate-skills-all.zip](https://github.com/maverickmaltin/claude-animate-skills/releases/latest/download/animate-skills-all.zip).
2. Move all six folders inside `skills/` into your Claude skills folder:
   - **macOS / Linux:** `~/.claude/skills/`
   - **Windows:** `C:\Users\<you>\.claude\skills\`
   - Create the folder if it does not exist.
3. Start a new Claude Code session.

---

## 03. Connect Higgsfield (for `/zachdfilms` only)

You only do this once, in Claude on the web or the desktop app. Connectors added there also work in Claude Code when signed in with the same account:

1. Click **Plugins** in the left sidebar. (If it says **Customize**, click it, then **Connectors**.)
2. Click **+ Add**, then **Add custom connector**.
3. Name it **Higgsfield**, paste `https://mcp.higgsfield.ai/mcp`, and click **Add**.
4. Click **Connect**, sign in to your Higgsfield account, and approve access.
5. Start a new Claude Code session.

> **Tip:** Want to know the cost before generating? Ask Claude *"How many credits will this use?"* before it starts.

---

## 04. Step-by-Step Workflow (How to Run Them)

1. Type the lowercase command followed by your idea and send.
2. Most animations finish in **under a minute** (`/zachdfilms` takes a few minutes while Higgsfield renders the 3D shot).
3. Claude turns your request into a small **JSON spec** (your numbers, two places, product parts, or cartoon beats), checks a frame, runs `scripts/render.py` in a headless browser, and encodes the MP4.
4. Claude saves the **MP4** and its **JSON settings file** in the folder Claude Code is working in, so you can ask for changes in plain words and re-render.

### Quick Reference Table

| Command | Example to Type | What You Get | Extra Needs |
| --- | --- | --- | --- |
| `/zachdfilms` | `/zachdfilms What if a mosquito bites you?` | Photoreal 3D what-if explainer with the question in big type | Higgsfield connector + credits (~80/shot) |
| `/minimal-graphics` | `/minimal-graphics how compound interest works` | Simple shapes, moving dots, and clean animation | Nothing extra |
| `/stick-figure` | `/stick-figure why are yawns contagious?` | Cartoon explainer acted out by stick figures with speech bubbles | Nothing extra |
| `/breakdown` | `/breakdown` + photo of your phone (or product name) | Product turning in 3D, pulling apart with every piece labeled | Internet |
| `/map-route` | `/map-route The Spire to St Stephen's Green, Dublin` | Real 3D map with the route drawing itself between two pins | Internet, Claude Code |
| `/graph` | `/graph TikTok 46K, YouTube 69K, Instagram 86K` | Chart that builds itself on screen | Nothing extra |

### Styling Tip

Add one line on how it should look and the skill follows it:

- `"dark background"`
- `"in my brand orange #FF5A1F"`
- `"make it 6 seconds"`

---

## 05. Running the Scripts Manually (Without Claude)

You can also run the renderer scripts directly from the terminal:

```bash
python3 skills/graph/scripts/render.py skills/graph/examples/instagram-followers.json --out followers.mp4
python3 skills/map-route/scripts/route.py "Eiffel Tower, Paris" "Louvre, Paris" --labels "Eiffel Tower" "Louvre" --mode walk --out map.json
python3 skills/map-route/scripts/render.py map.json --out map.mp4
```

See each skill's `SKILL.md` and `examples/` folder for the full JSON schema and options.
