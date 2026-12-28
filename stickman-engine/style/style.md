# Animation Style Profile: Stickman Horror Story (`stickman.mp4`)

> Standalone style extracted from `Rblox/stickman.mp4`. Completely independent from all prior 3D/voxel/Roblox projects.

## Core Specs
- **Canvas:** `1080 × 1920` (9:16 vertical), `30 fps`
- **Reference Duration:** `80.14s` (`15` shots, `14` cuts, avg shot `5.33s` — slow dread-building pacing, `10.5 cuts/min`)
- **Mood / Genre:** 2D flat-vector horror / thriller / mystery storytime short (hospital night shift / urban legend / CCTV twist)
- **Motion Energy:** Controlled tension (`mean diff 8.12`, `p95 25.59`) — long ominous holds punctuated by sudden eye-widening pops, flickering lights, door creaks, and chromatic-aberration entity reveals

## Color Palette (Measured from `stickman.mp4`)
| Role | Hex | Share / Usage |
| --- | --- | --- |
| **Deep Void / Ink Outlines** | `#090a0e` | `28.5%` — thick crisp vector outlines, end cards, shadows |
| **Hospital Dark Slate** | `#141b22` | `31.5%` — hallways, exterior night walls, shadows |
| **Sickly Teal Wall** | `#1f3136` | `20.3%` — fluorescent hallway base tone & fog |
| **Muted Corridor Grey** | `#3b4c51` | `8.7%` — doors, frames, metal carts, ceiling panels |
| **Horror Crimson** | `#471918` → `#dc2626` | `5.0%` — red alarm room wash, glowing entity eyes, end-card punchline |
| **Protagonist Teal Scrubs** | `#2d718a` | `2.3%` — main hero outfit contrast against cold dark walls |
| **Cool Steel / Skin Highlights** | `#8d9692` / `#e2c7b3` | `2.1%` / `1.5%` — props, clocks, pale monster face, hero skin |

## Visual & Character Grammar
1. **Protagonist Rig (2D Flat-Vector SVG Stickman-Cartoon)**
   - Bold black ink strokes (`#090a0e`, `4–6 px` stroke width, round caps/joins)
   - Rounded head, flat bangs haircut, huge expressive circular white eyes with tiny pupils (for panic/fear), thick brows, animated **blue sweat drop**, **wavy nervous mouth** or gaping `O` scream mouth
   - Simple rectangular torso (e.g., teal uniform with white/red ID badge), tubular jointed arms/legs (shoulder + elbow pivots), holding props like clipboard or pushing a metal cart
2. **Horror Entity Rig (Tall Lanky Stickman)**
   - Unnaturally elongated stick arms & legs reaching past knees, dark jagged tattered tunic/robe
   - Pale grey circular head, **glowing radial red eyes**, wide grinning mouth lined with sharp white jagged teeth
   - Animated with **RGB chromatic aberration split** (red/cyan offset edges) during scares & slow head tilts
3. **Recurring Environment Motifs**
   - **Exterior establishing shot:** Dark multi-story building silhouette, glowing full moon, drifting clouds, red neon sign (`+ HOSPITAL +`), one lit teal window
   - **One-point perspective hallway:** Converging ceiling/floor/doorway walls, flickering overhead fluorescent tube light, **room sign plate** (`3RD FLOOR | 309`), **round analog wall clock**, dark tiled floor with subtle green mist glow
   - **Alarm red twist:** Corridor washes crimson (`#471918` / `#991b1b`) when the entity emerges
   - **CCTV Split-Screen Twist:** Top half displays a green-tinted grainy monitor frame (`CAM 03 - 3RD FLOOR`, `REC` / `PLAY >>`, scanlines, timestamp `02:04:17 AM`), bottom half shows hero's shocked close-up reaction
   - **Stark End Card:** Pure black background with centered white setup line + **orange-red punchline** (`#f97316` / `#dc2626`)

## Audio & Voice Profile (Measured from `stickman.mp4`)
- **Loudness:** `-14.1 LUFS` (`LRA 6.6 LU`) — punchy narration with dynamic whisper-to-scare headroom
- **Tempo / Ambience:** `95.7 BPM` slow suspense pulse (sub-bass drone + subtle eerie wind/fluorescent hum)
- **Voice Pitch (F0):** median `109.4 Hz` (`p10 65.4 Hz` – `p90 178.7 Hz`, expressive `17.4` semitones) — deep calm storytelling male voice
- **Speaking Rate:** `~156 WPM` measured
- **EdgeTTS Recommendations:**
  - **Hindi (matches reference language):** `--voice hi-IN-MadhurNeural --rate=-8% --pitch=-10Hz`
  - **English:** `--voice en-US-GuyNeural --rate=-8% --pitch=-10Hz`
