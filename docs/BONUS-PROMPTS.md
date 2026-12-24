# Bonus Prompts: Photo, 3D Brand, Logo, Spreadsheet & 3D Film

These are standalone **prompts** (not installed slash-command skills) from Maverick Maltin's guide ([mavgpt.ai/resources/claude-animation-skills](https://mavgpt.ai/resources/claude-animation-skills)). Copy the full prompt under any name, replace the `[CAPS]` placeholders with your details, and send in Claude Code.

---

## 6 Ways to Animate One Photo

Attach your photo in Claude Code (photos with a clear foreground and background work best), then send one of these:

### `/particles` · Dissolves into particles, then re-forms

```text
Turn this photo into a 4-second vertical video (1080x1920 MP4): the photo breaks into thousands of tiny pixel particles, left to right, that spiral into a vortex, then fly back and snap into place so the photo is whole again. Each particle keeps its pixel's color. Build it in code, render it frame by frame, and start and end on the whole photo.
```

### `/dolly-zoom` · Vertigo shot: the background swells

```text
Make a dolly-zoom (vertigo) shot from this photo: split it into depth layers, from the sky to the nearest thing in the shot, fill in what's hidden behind each layer, then move a virtual camera backward while zooming in, so the foreground keeps exactly its size while everything behind it swells. 4 seconds, vertical 1080x1920 MP4, built in code and rendered frame by frame.
```

### `/parallax` · 3D camera move from a depth map

```text
Turn this photo into a 2.5D parallax video: estimate depth, split it into layers from far to near, fill in what's hidden behind each layer, and render a slow orbit around the middle of the scene so near things slide one way and far things the other. 4 seconds, vertical 1080x1920 MP4, built in code and rendered frame by frame.
```

### `/cinemagraph` · Only selected parts move

```text
Make a cinemagraph from this photo: keep everything perfectly still except [WHAT SHOULD MOVE, LIKE THE WATER AND THE SKY]. Mask just those parts and bring them to life, like water rippling toward the camera with the light sparkling on it and clouds drifting slowly. 4 seconds, vertical 1080x1920 MP4, built in code and rendered frame by frame.
```

### `/light-sweep` · A beam of sunlight sweeps across it

```text
Add a beam of sunlight that sweeps across this photo: rays come out of [WHERE THE LIGHT COMES FROM, LIKE THE SUN] and swing from left to right, lighting up everything they pass, with a soft lens flare when the beam opens. Keep the photo itself unchanged underneath. 4 seconds, vertical 1080x1920 MP4, built in code and rendered frame by frame.
```

### `/polaroid-stack` · Printed as a stack of polaroids

```text
Turn this photo into a polaroid stack: the photo shrinks into a polaroid print on a wooden table, then four more polaroids, close-up crops of the same photo, drop onto the pile one by one, and "[A WORD, LIKE THE PLACE]" is handwritten on the top one. 4.5 seconds, vertical 1080x1920 MP4, built in code and rendered frame by frame.
```

---

## 6 3D Styles for Your Brand

Attach your logo, then fill in the `[CAPS]` parts. Each creates a 6-second vertical 3D video.

### `/product-spin` · Product spins, specs pop out

```text
Build a 6-second vertical 3D product shot in Three.js (1080x1920 MP4, rendered frame by frame). Model [MY PRODUCT, LIKE A 12 OZ CAN] at real proportions, wearing my label: [BRAND COLOR], my logo and [PRODUCT NAME]. Set it on a slowly turning turntable in a dark [BRAND COLOR] studio, with a warm key light, two colored rim lights, a soft contact shadow and a few bubbles drifting up behind it. Put [PRODUCT NAME] big at the top with a small [BRAND NAME] line above it. As the label turns to face the camera, pop out four spec callouts one after another, each a dot on the product, a thin leader line and a label with a small caption under it: [SPEC 1 AND ITS CAPTION], [SPEC 2 AND ITS CAPTION], [SPEC 3 AND ITS CAPTION], [SPEC 4 AND ITS CAPTION]. Slow camera push-in the whole time.
```

### `/money-stack` · Cash stacks up to your number

```text
Build a 6-second vertical Three.js animation (1080x1920 MP4, rendered frame by frame): what [MY NUMBER, LIKE $1M] looks like in $100 bills, to real scale. Use banded straps of $10,000 (100 notes each, 15.6 x 6.6 cm, about 1.1 cm thick, with a mustard band) and drop them in fast, layer by layer, into a neat tower, 2 straps per layer, with a tiny settle bounce as each one lands. Under the tower, a big counter adds $10,000 for every strap that lands and turns [BRAND COLOR] with a little pop when it hits [MY NUMBER]. Small line above it: "What [MY NUMBER] looks like". Line under it: how many straps it took and about what they weigh, like "100 STRAPS OF $100 BILLS · ABOUT 10 KG" for $1M (a $100 bill weighs about 1 gram). Light gray studio, soft shadows, slow orbiting camera. Plain generic notes, no real currency design.
```

### `/member-card` · A foil card flips to the offer

```text
Build a 6-second vertical Three.js animation (1080x1920 MP4, rendered frame by frame) of a premium membership card for [CLUB NAME]: a credit-card-sized card (85.6 x 54 mm, rounded corners, real thickness) spins in, flips once so the back shows for a moment, and lands face-on with a small overshoot. Front: a [BRAND COLORS] gradient, my wordmark, "[CLUB NAME]", "MEMBER No. [NUMBER]", "SINCE [YEAR]" and a holographic foil logo whose colors shift as the card moves, with a light glint sweeping across after it lands. Back: the perks in a list. Title above the card: "[HEADLINE, LIKE MEMBERS GET MORE]" with a small "[CLUB NAME]" line above it. Below the card, three white pills with check marks tick in one by one: [PERK 1], [PERK 2], [PERK 3]. Warm cream background with soft rays.
```

### `/receipt-print` · A receipt prints the order

```text
Build a 6-second vertical Three.js animation (1080x1920 MP4, rendered frame by frame): a small dark thermal receipt printer on a deep navy background prints an order for [BRAND NAME] on 80 mm paper. The paper feeds up out of the slot and curls back a little as it grows, and the text appears as it passes the print head: my logo and name at the top, "ORDER #[NUMBER]" and the date, [MY ITEMS AND PRICES], a dashed line, "TOTAL" with the total in big type, "[A THANK-YOU LINE]" and a barcode. A small orange light blinks while it prints. Slow camera drift, soft shadow under the printer.
```

### `/coin-rain` · Reward coins rain into a pile

```text
Build a 6-second vertical Three.js animation (1080x1920 MP4, rendered frame by frame) for [BRAND NAME]'s reward points: shiny [BRAND COLOR] coins with my logo embossed on the face and a ridged edge rain down, tumble, bounce and pile up into a mound. Under the pile, a big counter adds [POINTS PER COIN, LIKE +10] for every coin that lands and pops in [BRAND COLOR] when it hits [THE TOTAL, LIKE +500 POINTS]. Small line above it: "[BRAND NAME] REWARDS". Line under the number: "[A TAGLINE, LIKE EVERY ORDER FILLS THE PILE]". Warm apricot background with soft bokeh, slow camera arc.
```

### `/chat-story` · A text chat that tells the story

```text
Build a 6-second vertical Three.js animation (1080x1920 MP4, rendered frame by frame): a phone lies tilted back on a pastel grid floor, showing a chat with [BRAND NAME], with my logo and name in the header. The messages pop out of the screen as floating 3D bubbles, each new one pushing the others up: [4 SHORT MESSAGES BETWEEN A CUSTOMER AND MY BRAND], with typing dots before the third one. For example: customer "is yuzu back??", brand "back in stock", customer "ordering 2 cases", brand "ships today". Customer bubbles white, brand bubbles [BRAND COLOR], soft shadows on the floor, slow camera move.
```

---

## 6 Logo Animations from One Prompt

Attach your logo (PNG or SVG), then send this single prompt:

```text
I've attached my logo. Make 6 logo reveal animations of it, each its own vertical video (1080x1920 MP4) that loops seamlessly every 4 seconds: the reveal in the first half, a short hold, then it clears back to the start. Keep my exact shapes and colors. Use a dark navy background in the style of a neon motion graphic, with a soft glow and a faint perspective grid. Build every one in code (canvas, WebGL shaders or Three.js) and render each one frame by frame to an MP4. The six styles: 1. /3d-extrude: extrude my logo into glossy 3D, keeping its colors and any separate pieces as their own parts, lit by a dark studio with colored light panels so the reflections pick up my colors. It swings round from the side to face the camera and lands with a little overshoot, the wordmark slides in underneath with a soft glow on the floor, it sways gently, then spins away a full turn back into the loop. 2. /stroke-draw: start with a faint ghost outline of the logo. Draw the mark as a stroke with a bright glowing head, pop in any dots or small pieces with ripple rings, raise the wordmark letter by letter out of a blur, run a light shimmer along the finished mark, then un-draw it back to the ghost outline. 3. /particle-swarm: sample my logo into about 3,600 small glowing particles in its colors. Start them as a swirling cloud, stream them into place (the mark in drawing order, then the wordmark), lock in the crisp logo, then burst them back out into the swirl. Faint twinkling stars behind. 4. /glitch-in: bring my logo in through a digital glitch: RGB channel split, horizontal slices sliding sideways, noise blocks and scanlines, stuttering on before it snaps clean, a couple of small aftershocks while it holds, then it glitches out. A small mono status line types "SIGNAL LOCKED" underneath while it resolves. 5. /liquid-morph: glossy liquid blobs (metaballs in a WebGL shader), shaded like liquid chrome in my colors, drift and merge, flow onto the shape of my mark and become it. The wordmark settles underneath, then it all melts back into blobs. 6. /neon-flicker: turn my logo into a neon sign on a dark brick wall. Unlit glass tubes first, then each part of the mark and each letter stutters on with a realistic flicker (one letter keeps misbehaving), the wall picks up the colored glow, then it powers down.
```

---

## Animated Charts from Any Spreadsheet

Put your Excel/CSV file in the folder Claude Code is working in and replace `[MY SPREADSHEET]` with its file name.

- **Bar chart race:**

```text
Animate [MY SPREADSHEET] as a bar chart race: the top 10 [WHAT TO RANK, LIKE COUNTRIES BY POPULATION] from the first year to the last. Bars glide past each other when they swap places, each bar is colored by [GROUP, LIKE CONTINENT] with its value at the end, the year is big in the bottom corner, and a callout pops up when [ONE] passes [ANOTHER]. Use only the numbers in my spreadsheet and don't make any up. Dark background, vertical 1080x1920 MP4, about 6 seconds, built in code and rendered frame by frame.
```

- **Heat map on a 3D globe:**

```text
Turn [MY SPREADSHEET] into a heat map on a spinning 3D globe: color every country by [THE NUMBER TO SHOW, LIKE HOW MANY TIMES ITS POPULATION GREW], from purple (lowest) to bright yellow (highest). Let the colors heat up year by year while the globe turns to [A REGION, LIKE AFRICA], then add callouts for [TWO COUNTRIES] with their first and last numbers. Add a color legend. Use only the numbers in my spreadsheet and don't make any up. Vertical 1080x1920 MP4, about 6 seconds, built in code and rendered frame by frame.
```

- **Glowing line chart:**

```text
Make [THE TOTAL TO SHOW, LIKE THE WORLD TOTAL] in [MY SPREADSHEET] a glowing line chart over time: a neon line that draws itself with a glowing dot at its head, a big live counter of the current value, a marker and the year at every [MILESTONE, LIKE EVERY NEW BILLION], and a burst of light at the last one. Use only the numbers in my spreadsheet and don't make any up. Black background, vertical 1080x1920 MP4, about 6 seconds, built in code and rendered frame by frame.
```

- **Mechanical odometer:**

```text
Turn [THE TOTAL, LIKE THE WORLD TOTAL] in [MY SPREADSHEET] into a mechanical odometer that rolls from its first number to its last, with the digit drums spinning and landing on the exact figure, the year above it and a timeline bar under it. When it lands, show how much it grew since the first year. Use only the numbers in my spreadsheet and don't make any up. Light background, vertical 1080x1920 MP4, about 6 seconds, built in code and rendered frame by frame.
```

- **3D bars by group:**

```text
Make 3D bars from [MY SPREADSHEET] by [GROUP, LIKE CONTINENT]: one row per [GROUP], with bars for [UP TO 5 YEARS] that grow in a wave from left to right, soft shadows, a slow camera move, a color legend, and value labels on the two biggest bars of the last year. Use only the numbers in my spreadsheet and don't make any up. Vertical 1080x1920 MP4, about 6 seconds, built in code and rendered frame by frame.
```

- **Donut chart with pop-out slice:**

```text
Make a donut chart from [MY SPREADSHEET] of [WHAT THE TOTAL IS, LIKE WHERE THE WORLD'S PEOPLE LIVE] in [YEAR], by [GROUP, LIKE CONTINENT]: draw the slices in, then pop out [THE SLICE TO HIGHLIGHT, LIKE ASIA] and show its share big in the middle, with a legend of every [GROUP] and its share underneath. Use only the numbers in my spreadsheet and don't make any up. Cream background, vertical 1080x1920 MP4, about 6 seconds, built in code and rendered frame by frame.
```

---

## 3D Fingertip Zoom Film

Prompt 1:

```text
Make a 3D film: two fingertips 1 cm apart. Keep halving the gap, past skin cells and bacteria, down to the atoms. Add a live distance counter.
```

Follow-up prompt for higher detail:

```text
Make it a vertical 1080x1920 MP4, about 20 seconds, built in code with Three.js and rendered frame by frame. Keep the gap the same height on screen while everything else grows, so each halving reveals the next level: fingerprint ridges, dead skin cells, skin bacteria, the surface of one cell, molecules, atoms, then electron clouds. Use real sizes for each level. The counter shows the gap, how many times it's been halved and what we're looking at. Stop at about 0.3 nm, when the electron clouds push back, say "The gap never closes. Electrons push back.", zoom all the way back out to the fingertips and end on "You've never actually touched anything."
```
