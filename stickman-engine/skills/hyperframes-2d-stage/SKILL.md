---
name: hyperframes-2d-stage
description: Build, lint, snapshot, and render deterministic 2D SVG/GSAP stickman horror compositions in HyperFrames (1080x1920 @ 30fps).
---
# HyperFrames 2D Stage (Stickman Engine)

## Render Contract
- Root element: `id="root"`, `data-composition-id="main"`, `data-start="0"`, `data-duration="<DUR>"`, `data-width="1080"`, `data-height="1920"`
- Audio clip: `<audio id="soundtrack" src="assets/audio.mp3" data-start="0" data-duration="<DUR>" data-track-index="1"></audio>`
- Single paused timeline registered after tweens: `window.__timelines["main"] = tl;`
- Purely deterministic — no `Math.random()`, no `Date.now()`, no timers.
- Local fonts only via `@font-face` pointing to `assets/fonts/`.

## Stickman Horror Layer Stack
1. **Exterior Scene** — night sky, glowing moon, clouds, dark multi-story hospital silhouette, red neon sign, lit teal window, hero standing in foreground
2. **Corridor Perspective** — converging walls, tiled floor, flickering fluorescent tube, room plate sign, analog clock, doorway that swings open into darkness
3. **Entity Reveal** — elongated dark stickman with glowing red radial eyes, sharp teeth grin, and SVG chromatic aberration offset duplicate (red + cyan)
4. **CCTV Split-Screen** — top green-tinted grainy monitor frame (`CAM 03`, `REC`, scanlines, `02:04:17 AM`) + bottom hero shock reaction
5. **End Card** — pure `#090a0e` black frame with white setup line + orange-red punchline

## Workflow
```bash
hyperframes lint .
hyperframes snapshot --at 1.5,4.2,7.0,9.5,11.5 -o snapshots .
hyperframes render --fps 30 -o out.mp4 .
```
