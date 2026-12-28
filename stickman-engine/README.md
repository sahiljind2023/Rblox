# Stickman Horror Story Video Engine (`Rblox/stickman-engine`)

A **100% standalone** 2D flat-vector horror/thriller cartoon stickman video engine built fresh from `stickman.mp4` — completely separate from every previous project.

## All 4 Tools & 5 Skills Included

| Tool | Role in This Engine | Skill File |
| --- | --- | --- |
| **EdgeTTS** | Deep suspenseful Hindi/English narration (`hi-IN-MadhurNeural` / `en-US-GuyNeural`, `--rate=-8% --pitch=-10Hz`) | `skills/edgetts-narrator/SKILL.md` |
| **FFmpeg / FFprobe** | Synthesizes dark sub-bass + fluorescent hum drone bed, mixes & normalizes to **`-14.1 LUFS`**, probes duration | `skills/ffmpeg-audio-mix/SKILL.md` |
| **Whisper** | Word-level timestamps & SRT/JSON caption sync (`base.en` for English, `small` for Hindi) | `skills/whisper-sync/SKILL.md` |
| **HyperFrames** | Pure 2D SVG + CSS + GSAP deterministic frame-by-frame renderer (`1080×1920 @ 30 fps`) | `skills/hyperframes-2d-stage/SKILL.md` |
| **Style Guide** | Full color palette, character rigs, CCTV twist, chromatic glitch & pacing spec from `stickman.mp4` | `skills/stickman-horror-style/SKILL.md` |

## Setup (One Command)

```bash
bash setup.sh
```

Installs/verifies all 4 tools and copies all 5 skills into `~/.agents/skills/`.

## Generate a New Stickman Horror Short

```bash
python3 scripts/build_stickman.py \
  --name night-shift-demo \
  --lang en \
  --text "Never take the night shift on the third floor. At 2:04 AM, room 309 opened on its own, and the CCTV showed something waiting right behind me." \
  --building-label "+ HOSPITAL +" \
  --hall-sign "3RD FLOOR | 309" \
  --cam-label "CAM 03 - 3RD FLOOR" \
  --end-setup "Before your next night shift..." \
  --end-punch "check the CCTV first."
```

## Folder Layout
- `style/` — Extracted `style.md`, `style.json`, `contact_sheet.jpg`, `transcript.json`, and 20 keyframes from `stickman.mp4`
- `skills/` — All 5 standalone `SKILL.md` files
- `scripts/build_stickman.py` — Unified EdgeTTS → FFmpeg → Whisper → HyperFrames pipeline
- `vendor/` — Bundled `gsap.min.js`, `NotoSans.ttf`, and `NotoSansDevanagari.ttf` (zero external dependencies at render time)
- `projects/` — Generated video projects and rendered `out.mp4` files
