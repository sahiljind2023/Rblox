---
name: stickman-horror-style
description: Create 2D flat-vector horror/thriller stickman storytelling shorts (1080x1920 @ 30fps) inspired by stickman.mp4 using the standalone Rblox/stickman-engine pipeline (EdgeTTS, FFmpeg, Whisper, HyperFrames).
---
# Stickman Horror Style

Use `/home/antigravity/sahiljind2023/Rblox/stickman-engine/scripts/build_stickman.py` to generate narrated 2D vector horror shorts completely independent from any 3D/voxel/Roblox projects.

## Visual Rules
- **Canvas:** `1080 × 1920`, `30 fps`, pure 2D SVG + CSS + GSAP (no Three.js/WebGL needed — renders fast and razor-sharp!).
- **Palette:** `#090a0e` ink/void, `#141b22` dark slate, `#1f3136` sickly teal walls, `#3b4c51` corridor grey, `#2d718a` hero uniform, `#dc2626` / `#ff3b30` horror eyes & end-card punchline.
- **Characters:** Crisp `#090a0e` vector strokes, big panic eyes with tiny pupils, sweat drop, expressive mouths, and an elongated shadow stickman entity with glowing red eyes, sharp grin, and RGB chromatic aberration glitch.
- **Signature Shots:** Exterior building + red neon sign + moon → one-point perspective hallway with flickering fluorescent light & analog clock → door opens & entity emerges in crimson wash → CCTV scanline split-screen (`REC` / timestamp) → stark black end card with white setup + orange-red punchline.

## All 4 Integrated Tools & Companion Skills
1. **EdgeTTS** (`skills/edgetts-narrator/SKILL.md`) — deep suspense narration (`hi-IN-MadhurNeural` or `en-US-GuyNeural`, `--rate=-8% --pitch=-10Hz`)
2. **FFmpeg** (`skills/ffmpeg-audio-mix/SKILL.md`) — dark drone/hum bed generation, ducked mix, `-14.1 LUFS` loudness normalization, duration probing
3. **Whisper** (`skills/whisper-sync/SKILL.md`) — word-level transcript & caption timing (`small` for Hindi, `base.en` for English)
4. **HyperFrames** (`skills/hyperframes-2d-stage/SKILL.md`) — SVG/GSAP deterministic frame-by-frame MP4 rendering, `lint`, and `snapshot`

## Command
```bash
python3 /home/antigravity/sahiljind2023/Rblox/stickman-engine/scripts/build_stickman.py \
  --name my-horror-short \
  --lang en \
  --text "Never take the night shift on the third floor..." \
  --sign "3RD FLOOR | 309" \
  --end-setup "Before your next night shift..." \
  --end-punch "check the CCTV first."
```
