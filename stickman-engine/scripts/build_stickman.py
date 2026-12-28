#!/usr/bin/env python3
"""Standalone Stickman Horror Story Video Engine.

Integrates all 4 tools from scratch (independent of any previous engine):
  1. EdgeTTS      -> Deep suspenseful narration (Hindi or English)
  2. FFmpeg       -> Dark corridor drone ambience + -14.1 LUFS mix + duration probe
  3. Whisper      -> Word-level transcript & SRT/JSON caption sync
  4. HyperFrames  -> Pure 2D flat-vector SVG + GSAP horror composition -> 1080x1920 @ 30fps MP4
"""

from __future__ import annotations

import argparse
import html
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

ENGINE_ROOT = Path(__file__).resolve().parent.parent
VENDOR_DIR = ENGINE_ROOT / "vendor"
PROJECTS_DIR = ENGINE_ROOT / "projects"

DEFAULT_VOICES = {
    "hi": "hi-IN-MadhurNeural",
    "en": "en-US-GuyNeural",
}


def run(cmd: list[str], cwd: Path | None = None) -> None:
    print(f"+ {' '.join(cmd)}", flush=True)
    subprocess.run(cmd, cwd=cwd, check=True)


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    )
    return float(out.strip())


def generate_voiceover(text: str, out_mp3: Path, out_vtt: Path, voice: str, rate: str, pitch: str) -> None:
    run([
        "edge-tts",
        "--voice", voice,
        f"--rate={rate}",
        f"--pitch={pitch}",
        "--text", text,
        "--write-media", str(out_mp3),
        "--write-subtitles", str(out_vtt),
    ])


def build_horror_audio_mix(voice_mp3: Path, drone_wav: Path, mixed_mp3: Path, pad_tail_s: float = 2.6) -> float:
    """Create dark sub-bass + fluorescent hum bed with FFmpeg, mix with narration, and normalize to -14.1 LUFS."""
    voice_dur = probe_duration(voice_mp3)
    total_dur = round(voice_dur + pad_tail_s, 3)
    fade_out_start = max(0.5, total_dur - 1.6)

    # Synthesize eerie corridor drone + brown-noise air bed
    run([
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", f"sine=frequency=55:duration={total_dur}",
        "-f", "lavfi", "-i", f"sine=frequency=58.5:duration={total_dur}",
        "-f", "lavfi", "-i", f"anoisesrc=color=brown:amplitude=0.05:duration={total_dur}",
        "-filter_complex",
        f"[0:a]volume=0.14[a0];[1:a]volume=0.10[a1];[2:a]lowpass=f=240,volume=0.28[a2];"
        f"[a0][a1][a2]amix=inputs=3:normalize=0,afade=t=in:d=0.6,afade=t=out:st={fade_out_start}:d=1.6[bed]",
        "-map", "[bed]", "-ar", "48000", "-ac", "2", str(drone_wav),
    ])

    # Mix narration + drone, pad tail for end card, normalize to -14.1 LUFS (reference stickman.mp4 loudness)
    run([
        "ffmpeg", "-y",
        "-i", str(voice_mp3),
        "-i", str(drone_wav),
        "-filter_complex",
        f"[0:a]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={total_dur},volume=1.0[v];"
        f"[1:a]volume=0.42[d];"
        f"[v][d]amix=inputs=2:duration=longest:dropout_transition=2,"
        f"loudnorm=I=-14.1:TP=-1.5:LRA=7[out]",
        "-map", "[out]", "-ar", "48000", "-ac", "2",
        "-c:a", "libmp3lame", "-b:a", "192k", str(mixed_mp3),
    ])
    return probe_duration(mixed_mp3)


def transcribe_words(audio_mp3: Path, out_dir: Path, model: str, lang: str) -> list[dict[str, Any]]:
    out_dir.mkdir(parents=True, exist_ok=True)
    run([
        "whisper", str(audio_mp3),
        "--model", model,
        "--word_timestamps", "True",
        "--language", lang,
        "--output_format", "all",
        "--output_dir", str(out_dir),
    ])
    data = json.loads((out_dir / f"{audio_mp3.stem}.json").read_text(encoding="utf-8"))
    words: list[dict[str, Any]] = []
    for seg in data.get("segments", []):
        for w in seg.get("words", []):
            tok = w.get("word", "").strip()
            if tok:
                words.append({"word": tok, "start": round(float(w["start"]), 3), "end": round(float(w["end"]), 3)})
    return words


def render_html(
    total_dur: float,
    building_label: str,
    hall_sign: str,
    cam_label: str,
    end_setup: str,
    end_punch: str,
    words: list[dict[str, Any]],
) -> str:
    # Scene timing proportional to total duration (exact narrative arc of stickman.mp4!)
    t_s1 = round(total_dur * 0.16, 2)   # Exterior building -> Corridor entry
    t_s2 = round(total_dur * 0.42, 2)   # Calm walk -> Door opens & Entity reveal
    t_s3 = round(total_dur * 0.62, 2)   # Entity red-room scare -> CCTV split-screen twist
    t_s4 = round(total_dur * 0.80, 2)   # CCTV shock -> Stark black end card
    t_end = round(total_dur, 2)

    # Group captions cleanly (4 words per beat, hidden on end card)
    groups = []
    for i in range(0, len(words), 4):
        chunk = words[i : i + 4]
        if not chunk:
            continue
        if chunk[0]["start"] >= t_s4 - 0.15:
            break
        groups.append({
            "start": chunk[0]["start"],
            "end": min(t_s4 - 0.1, max(chunk[-1]["end"], chunk[0]["start"] + 0.35)),
            "text": " ".join(w["word"] for w in chunk),
        })

    cap_divs = "".join(
        f'<div class="cap" id="cap-{i}">{html.escape(g["text"])}</div>'
        for i, g in enumerate(groups)
    )
    caps_json = json.dumps(groups, ensure_ascii=False)

    return f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/gsap.min.js"></script>
    <style>
      @font-face {{
        font-family: "NotoSans";
        src: url("assets/NotoSans.ttf") format("truetype");
        font-weight: 100 900;
        font-display: block;
      }}
      @font-face {{
        font-family: "NotoDeva";
        src: url("assets/NotoSansDevanagari.ttf") format("truetype");
        font-weight: 100 900;
        font-display: block;
      }}
      :root {{
        --void: #090a0e;
        --slate: #141b22;
        --teal-wall: #1f3136;
        --corridor: #3b4c51;
        --crimson: #dc2626;
        --orange-punch: #ef5323;
        --scrubs: #2d718a;
        --skin: #e2c7b3;
        --steel: #8d9692;
      }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{
        width: 1080px; height: 1920px; overflow: hidden;
        background: var(--void);
        font-family: "NotoSans", "NotoDeva", sans-serif;
      }}
      #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: var(--void); }}
      .clip {{ position: absolute; inset: 0; }}
      .scene {{ position: absolute; inset: 0; opacity: 0; overflow: hidden; }}
      svg {{ display: block; width: 1080px; height: 1920px; }}

      /* Subtle CRT scanline texture for CCTV inset */
      .scanlines {{
        position: absolute; inset: 0; pointer-events: none;
        background: repeating-linear-gradient(
          to bottom,
          rgba(0,0,0,0.0) 0px,
          rgba(0,0,0,0.0) 4px,
          rgba(0,0,0,0.28) 5px,
          rgba(0,0,0,0.28) 6px
        );
      }}

      /* Horror captions (lower third, crisp dark pill) */
      #captions {{
        position: absolute; left: 72px; right: 72px; bottom: 185px;
        display: flex; justify-content: center; align-items: center;
        pointer-events: none; z-index: 20;
      }}
      .cap {{
        position: absolute; opacity: 0;
        text-align: center; color: #f8fafc;
        font-size: 54px; font-weight: 800; line-height: 1.18;
        text-shadow: 0 4px 18px rgba(0,0,0,0.95), 0 0 8px rgba(9,10,14,1);
        padding: 12px 26px; border-radius: 14px;
        background: rgba(9, 10, 14, 0.62);
        border: 2px solid rgba(141,150,146,0.22);
      }}

      /* Red danger vignette overlay */
      #crimson-wash {{
        position: absolute; inset: 0; pointer-events: none; z-index: 12;
        background: radial-gradient(circle at 50% 42%, rgba(220,38,38,0.12), rgba(71,25,24,0.72));
        opacity: 0;
      }}
      #vignette {{
        position: absolute; inset: 0; pointer-events: none; z-index: 15;
        background: radial-gradient(ellipse at 50% 46%, transparent 44%, rgba(9,10,14,0.72) 100%);
      }}
      #flicker-black {{
        position: absolute; inset: 0; pointer-events: none; z-index: 18;
        background: #090a0e; opacity: 0;
      }}

      /* End Card matching stickman.mp4 (74.8s) */
      #scene-end {{
        background: #06070a; display: flex; flex-direction: column;
        align-items: center; justify-content: center; padding: 90px;
        text-align: center; gap: 26px;
      }}
      #end-setup {{
        color: #f1f5f9; font-size: 56px; font-weight: 700; line-height: 1.28;
      }}
      #end-punch {{
        color: var(--orange-punch); font-size: 64px; font-weight: 900; line-height: 1.22;
        text-shadow: 0 0 28px rgba(239,83,35,0.45);
      }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{t_end}" data-width="1080" data-height="1920">
      <audio id="soundtrack" src="assets/audio.mp3" data-start="0" data-duration="{t_end}" data-track-index="1"></audio>

      <div id="stage" class="clip" data-start="0" data-duration="{t_end}" data-track-index="0">

        <!-- SCENE 1: Exterior Night Hospital + Moon + Red Neon Sign + Hero -->
        <div class="scene" id="scene-ext" style="background: linear-gradient(180deg,#090a0e 0%,#141b22 65%,#0d1216 100%);">
          <svg viewBox="0 0 1080 1920">
            <!-- Glowing Full Moon & Dark Clouds -->
            <circle cx="840" cy="240" r="92" fill="#e2e8f0" opacity="0.22" />
            <circle cx="840" cy="240" r="64" fill="#cbd5e1" />
            <ellipse cx="640" cy="285" rx="190" ry="38" fill="#1b242c" opacity="0.85" />
            <ellipse cx="900" cy="310" rx="140" ry="30" fill="#141b22" opacity="0.9" />
            <!-- Hospital Building Silhouette -->
            <rect x="130" y="640" width="820" height="1040" rx="6" fill="#232c33" stroke="#090a0e" stroke-width="8" />
            <!-- Roof Neon Sign -->
            <rect x="270" y="520" width="540" height="90" rx="12" fill="#12161b" stroke="#090a0e" stroke-width="6" />
            <text x="540" y="582" text-anchor="middle" fill="#ef4444" font-size="48" font-weight="900" letter-spacing="4" style="filter: drop-shadow(0 0 14px rgba(239,68,68,0.8));">{html.escape(building_label)}</text>
            <!-- Windows Grid (one eerie glowing teal window!) -->
            <g stroke="#090a0e" stroke-width="6">
              <rect x="210" y="720" width="110" height="110" fill="#141b22"/><rect x="370" y="720" width="110" height="110" fill="#141b22"/><rect x="530" y="720" width="110" height="110" fill="#141b22"/><rect x="690" y="720" width="110" height="110" fill="#141b22"/>
              <rect x="210" y="880" width="110" height="110" fill="#141b22"/><rect x="370" y="880" width="110" height="110" fill="#141b22"/>
              <rect id="lit-win" x="530" y="880" width="110" height="110" fill="#67e8f9" style="filter: drop-shadow(0 0 26px rgba(103,232,249,0.75));"/>
              <rect x="690" y="880" width="110" height="110" fill="#141b22"/>
              <rect x="210" y="1040" width="110" height="110" fill="#141b22"/><rect x="370" y="1040" width="110" height="110" fill="#141b22"/><rect x="530" y="1040" width="110" height="110" fill="#141b22"/><rect x="690" y="1040" width="110" height="110" fill="#141b22"/>
            </g>
            <!-- Tiny red-eyed silhouette inside lit window -->
            <g opacity="0.92">
              <circle cx="585" cy="924" r="18" fill="#090a0e"/>
              <circle cx="578" cy="922" r="4" fill="#ef4444"/><circle cx="592" cy="922" r="4" fill="#ef4444"/>
              <path d="M565 985 L574 942 L596 942 L605 985 Z" fill="#090a0e"/>
            </g>
            <!-- Double Entrance Doors -->
            <rect x="415" y="1420" width="250" height="260" fill="#323d45" stroke="#090a0e" stroke-width="8"/>
            <line x1="540" y1="1420" x2="540" y2="1680" stroke="#090a0e" stroke-width="6"/>
            <rect x="0" y="1680" width="1080" height="240" fill="#0d1216"/>
            <!-- Protagonist standing nervously outside -->
            <g transform="translate(540,1260)">
              <g id="hero-ext">
                <rect x="-48" y="210" width="38" height="210" rx="8" fill="#18212b" stroke="#090a0e" stroke-width="7"/>
                <rect x="10" y="210" width="38" height="210" rx="8" fill="#18212b" stroke="#090a0e" stroke-width="7"/>
                <rect x="-64" y="42" width="128" height="184" rx="18" fill="#2d718a" stroke="#090a0e" stroke-width="7"/>
                <path d="M-24 42 L0 86 L24 42" fill="#e2c7b3" stroke="#090a0e" stroke-width="6"/>
                <rect x="18" y="96" width="32" height="36" rx="4" fill="#f8fafc" stroke="#090a0e" stroke-width="4"/>
                <rect x="23" y="103" width="22" height="7" fill="#dc2626"/>
                <rect x="-92" y="56" width="30" height="165" rx="14" fill="#e2c7b3" stroke="#090a0e" stroke-width="7"/>
                <rect x="62" y="56" width="30" height="165" rx="14" fill="#e2c7b3" stroke="#090a0e" stroke-width="7"/>
                <rect x="-12" y="8" width="24" height="36" fill="#e2c7b3" stroke="#090a0e" stroke-width="6"/>
                <circle cx="0" cy="-64" r="96" fill="#e2c7b3" stroke="#090a0e" stroke-width="8"/>
                <path d="M-100 -64 A100 100 0 0 1 100 -64 L70 -90 L44 -68 L14 -94 L-12 -68 L-44 -90 L-72 -68 Z" fill="#111318" stroke="#090a0e" stroke-width="6" stroke-linejoin="round"/>
                <!-- Wide scared cartoon eyes -->
                <circle cx="-34" cy="-58" r="24" fill="#ffffff" stroke="#090a0e" stroke-width="6"/>
                <circle cx="34" cy="-58" r="24" fill="#ffffff" stroke="#090a0e" stroke-width="6"/>
                <circle cx="-34" cy="-58" r="7" fill="#090a0e"/><circle cx="34" cy="-58" r="7" fill="#090a0e"/>
                <path d="M-24 -8 Q-12 -18 0 -8 Q12 2 24 -8" fill="none" stroke="#090a0e" stroke-width="6" stroke-linecap="round"/>
                <!-- Sweat Drop -->
                <path class="sweat" d="M72 -106 Q88 -74 72 -62 Q56 -74 72 -106 Z" fill="#7dd3fc" stroke="#090a0e" stroke-width="4"/>
              </g>
            </g>
          </svg>
        </div>

        <!-- SCENE 2: One-Point Perspective Hallway + Door Reveal + Shadow Entity -->
        <div class="scene" id="scene-hall" style="background: #141b22;">
          <svg viewBox="0 0 1080 1920">
            <!-- Converging ceiling, floor & walls -->
            <polygon points="0,0 1080,0 900,340 180,340" fill="#10171b" stroke="#090a0e" stroke-width="6"/>
            <polygon points="0,0 180,340 180,1420 0,1920" fill="#19282c" stroke="#090a0e" stroke-width="6"/>
            <polygon points="1080,0 900,340 900,1420 1080,1920" fill="#19282c" stroke="#090a0e" stroke-width="6"/>
            <polygon points="180,1420 900,1420 1080,1920 0,1920" fill="#11181d" stroke="#090a0e" stroke-width="6"/>
            <rect x="180" y="340" width="720" height="1080" fill="#23373c" stroke="#090a0e" stroke-width="6"/>
            <!-- Tile grid lines on floor -->
            <g stroke="#090a0e" stroke-width="4" opacity="0.55">
              <line x1="360" y1="1420" x2="260" y2="1920"/><line x1="540" y1="1420" x2="540" y2="1920"/><line x1="720" y1="1420" x2="820" y2="1920"/>
              <line x1="125" y1="1560" x2="955" y2="1560"/><line x1="65" y1="1730" x2="1015" y2="1730"/>
            </g>
            <!-- Flickering fluorescent ceiling tube -->
            <rect id="fluor-tube" x="310" y="160" width="460" height="22" rx="11" fill="#dbeafe" style="filter: drop-shadow(0 0 28px rgba(186,230,253,0.9));"/>
            <!-- Analog wall clock -->
            <g transform="translate(800,520)">
              <circle r="54" fill="#cbd5e1" stroke="#090a0e" stroke-width="6"/>
              <line x1="0" y1="0" x2="0" y2="-34" stroke="#090a0e" stroke-width="6" stroke-linecap="round"/>
              <line x1="0" y1="0" x2="28" y2="-8" stroke="#090a0e" stroke-width="6" stroke-linecap="round"/>
            </g>
            <!-- Room sign plate -->
            <rect x="330" y="485" width="420" height="64" rx="8" fill="#182226" stroke="#090a0e" stroke-width="5"/>
            <text x="540" y="529" text-anchor="middle" fill="#cbd5e1" font-size="30" font-weight="800" letter-spacing="3">{html.escape(hall_sign)}</text>
            <!-- Dark void behind doorway -->
            <rect x="355" y="590" width="370" height="830" fill="#06080b" stroke="#090a0e" stroke-width="6"/>
            <!-- Swinging door leaf -->
            <g id="hall-door">
              <rect x="355" y="590" width="370" height="830" fill="#3b4c51" stroke="#090a0e" stroke-width="8"/>
              <rect x="440" y="680" width="200" height="190" fill="#141b22" stroke="#090a0e" stroke-width="6"/>
              <circle cx="688" cy="1030" r="14" fill="#cbd5e1" stroke="#090a0e" stroke-width="4"/>
            </g>

            <!-- TALL LANKY SHADOW STICKMAN ENTITY (Hidden inside doorway, steps out!) -->
            <g transform="translate(540,980)">
              <g id="entity-wrap" opacity="0">
                <!-- Chromatic aberration ghost layers -->
                <g id="entity-red" transform="translate(-8,0)" opacity="0.55">
                  <circle cx="0" cy="-340" r="78" fill="#ff2d55"/>
                  <rect x="-48" y="-235" width="96" height="390" fill="#ff2d55"/>
                  <line x1="-48" y1="-220" x2="-88" y2="330" stroke="#ff2d55" stroke-width="20"/>
                  <line x1="48" y1="-220" x2="88" y2="330" stroke="#ff2d55" stroke-width="20"/>
                  <line x1="-30" y1="150" x2="-74" y2="540" stroke="#ff2d55" stroke-width="22"/>
                  <line x1="30" y1="150" x2="74" y2="540" stroke="#ff2d55" stroke-width="22"/>
                </g>
                <g id="entity-cyan" transform="translate(8,0)" opacity="0.55">
                  <circle cx="0" cy="-340" r="78" fill="#00e5ff"/>
                  <rect x="-48" y="-235" width="96" height="390" fill="#00e5ff"/>
                  <line x1="-48" y1="-220" x2="-88" y2="330" stroke="#00e5ff" stroke-width="20"/>
                  <line x1="48" y1="-220" x2="88" y2="330" stroke="#00e5ff" stroke-width="20"/>
                  <line x1="-30" y1="150" x2="-74" y2="540" stroke="#00e5ff" stroke-width="22"/>
                  <line x1="30" y1="150" x2="74" y2="540" stroke="#00e5ff" stroke-width="22"/>
                </g>
                <!-- Main Entity Body -->
                <line x1="-48" y1="-220" x2="-88" y2="330" stroke="#e2c7b3" stroke-width="18" stroke-linecap="round"/>
                <line x1="48" y1="-220" x2="88" y2="330" stroke="#e2c7b3" stroke-width="18" stroke-linecap="round"/>
                <line x1="-30" y1="145" x2="-74" y2="540" stroke="#e2c7b3" stroke-width="20" stroke-linecap="round"/>
                <line x1="30" y1="145" x2="74" y2="540" stroke="#e2c7b3" stroke-width="20" stroke-linecap="round"/>
                <path d="M-54 -235 L54 -235 L64 170 L32 132 L0 178 L-32 132 L-64 170 Z" fill="#181b20" stroke="#090a0e" stroke-width="7"/>
                <rect x="-12" y="-268" width="24" height="36" fill="#cbd5e1" stroke="#090a0e" stroke-width="6"/>
                <circle cx="0" cy="-340" r="82" fill="#cbd5e1" stroke="#090a0e" stroke-width="8"/>
                <path d="M-85 -348 A85 85 0 0 1 85 -348 L42 -382 L0 -360 L-42 -382 Z" fill="#090a0e"/>
                <!-- Glowing radial red horror eyes -->
                <circle cx="-30" cy="-342" r="24" fill="#dc2626" style="filter: drop-shadow(0 0 18px #ff1744);"/>
                <circle cx="30" cy="-342" r="24" fill="#dc2626" style="filter: drop-shadow(0 0 18px #ff1744);"/>
                <circle cx="-30" cy="-342" r="8" fill="#fef08a"/><circle cx="30" cy="-342" r="8" fill="#fef08a"/>
                <!-- Sharp grinning teeth -->
                <path d="M-46 -302 Q0 -266 46 -302 Q0 -318 -46 -302 Z" fill="#090a0e"/>
                <path d="M-38 -300 L-28 -286 L-18 -298 L-8 -284 L2 -298 L12 -284 L22 -298 L32 -286 L38 -299" fill="none" stroke="#f8fafc" stroke-width="5" stroke-linejoin="round"/>
              </g>
            </g>

            <!-- Hero in Foreground -->
            <g transform="translate(540,1240)">
              <g id="hero-hall">
                <rect x="-46" y="190" width="36" height="190" rx="8" fill="#18212b" stroke="#090a0e" stroke-width="7"/>
                <rect x="10" y="190" width="36" height="190" rx="8" fill="#18212b" stroke="#090a0e" stroke-width="7"/>
                <rect x="-60" y="34" width="120" height="170" rx="18" fill="#2d718a" stroke="#090a0e" stroke-width="7"/>
                <path d="M-22 34 L0 74 L22 34" fill="#e2c7b3" stroke="#090a0e" stroke-width="6"/>
                <rect x="16" y="84" width="30" height="34" rx="4" fill="#f8fafc" stroke="#090a0e" stroke-width="4"/>
                <rect x="21" y="91" width="20" height="7" fill="#dc2626"/>
                <rect x="-86" y="48" width="28" height="150" rx="14" fill="#e2c7b3" stroke="#090a0e" stroke-width="7"/>
                <rect x="58" y="48" width="28" height="150" rx="14" fill="#e2c7b3" stroke="#090a0e" stroke-width="7"/>
                <circle cx="0" cy="-62" r="90" fill="#e2c7b3" stroke="#090a0e" stroke-width="8"/>
                <path d="M-94 -62 A94 94 0 0 1 94 -62 L62 -86 L36 -64 L10 -88 L-16 -64 L-44 -86 L-68 -64 Z" fill="#111318" stroke="#090a0e" stroke-width="6" stroke-linejoin="round"/>
                <circle cx="-30" cy="-58" r="22" fill="#ffffff" stroke="#090a0e" stroke-width="6"/>
                <circle cx="30" cy="-58" r="22" fill="#ffffff" stroke="#090a0e" stroke-width="6"/>
                <circle cx="-30" cy="-58" r="6" fill="#090a0e"/><circle cx="30" cy="-58" r="6" fill="#090a0e"/>
                <ellipse id="hero-mouth-hall" cx="0" cy="-6" rx="18" ry="8" fill="#471918" stroke="#090a0e" stroke-width="5"/>
                <path class="sweat" d="M66 -102 Q82 -70 66 -58 Q50 -70 66 -102 Z" fill="#7dd3fc" stroke="#090a0e" stroke-width="4"/>
              </g>
            </g>
          </svg>
        </div>

        <!-- SCENE 3: CCTV Scanline Split-Screen Twist (Exact signature motif!) -->
        <div class="scene" id="scene-cctv" style="background: #090a0e;">
          <!-- Top Green CCTV Monitor Inset -->
          <div style="position:absolute; left:64px; top:160px; width:952px; height:780px; border-radius:20px; border:10px solid #1e293b; overflow:hidden; background:#14362e; box-shadow:0 0 40px rgba(16,185,129,0.22);">
            <svg viewBox="0 0 952 780" style="width:952px;height:780px;">
              <rect width="952" height="780" fill="#1a4337"/>
              <rect x="310" y="130" width="332" height="650" fill="#2c5e50" stroke="#0b241d" stroke-width="6"/>
              <rect x="380" y="210" width="192" height="160" fill="#0f2b24" stroke="#0b241d" stroke-width="5"/>
              <text x="44" y="64" fill="#86efac" font-size="34" font-weight="800" letter-spacing="2">{html.escape(cam_label)}</text>
              <circle id="rec-dot" cx="822" cy="52" r="12" fill="#ef4444"/>
              <text x="846" y="64" fill="#ef4444" font-size="30" font-weight="900">REC</text>
              <text x="44" y="738" fill="#86efac" font-size="30" font-weight="700">02:04:17 AM</text>
              <!-- Tiny creepy entity silhouette peeking in CCTV -->
              <g id="cctv-entity" transform="translate(560,440)" opacity="0">
                <rect x="-26" y="-85" width="52" height="260" fill="#091512"/>
                <circle cx="0" cy="-120" r="38" fill="#94a3b8"/>
                <circle cx="-13" cy="-122" r="9" fill="#ef4444"/><circle cx="13" cy="-122" r="9" fill="#ef4444"/>
              </g>
              <!-- Hero sitting at desk in CCTV monitor -->
              <g transform="translate(260,480)">
                <rect x="-110" y="110" width="220" height="24" fill="#64748b" stroke="#0b241d" stroke-width="5"/>
                <rect x="-44" y="18" width="88" height="94" rx="12" fill="#2d718a" stroke="#0b241d" stroke-width="5"/>
                <circle cx="0" cy="-42" r="56" fill="#9ad1c0" stroke="#0b241d" stroke-width="5"/>
                <path d="M-59 -42 A59 59 0 0 1 59 -42 L40 -58 L20 -44 L0 -60 L-20 -44 L-40 -58 Z" fill="#0b241d" stroke="#0b241d" stroke-width="3" stroke-linejoin="round"/>
                <circle cx="-18" cy="-40" r="12" fill="#ecfdf5" stroke="#0b241d" stroke-width="4"/>
                <circle cx="18" cy="-40" r="12" fill="#ecfdf5" stroke="#0b241d" stroke-width="4"/>
                <circle cx="-18" cy="-40" r="4" fill="#0b241d"/><circle cx="18" cy="-40" r="4" fill="#0b241d"/>
              </g>
            </svg>
            <div class="scanlines"></div>
          </div>

          <!-- Bottom Shocked Hero Close-Up -->
          <svg viewBox="0 0 1080 1920" style="position:absolute;inset:0;pointer-events:none;">
            <g transform="translate(540,1360) scale(1.48)">
              <rect x="-94" y="56" width="30" height="210" rx="14" fill="#e2c7b3" stroke="#090a0e" stroke-width="7"/>
              <rect x="64" y="56" width="30" height="210" rx="14" fill="#e2c7b3" stroke="#090a0e" stroke-width="7"/>
              <rect x="-66" y="42" width="132" height="240" rx="18" fill="#2d718a" stroke="#090a0e" stroke-width="7"/>
              <path d="M-24 42 L0 86 L24 42" fill="#e2c7b3" stroke="#090a0e" stroke-width="6"/>
              <rect x="18" y="96" width="32" height="36" rx="4" fill="#f8fafc" stroke="#090a0e" stroke-width="4"/>
              <rect x="23" y="103" width="22" height="7" fill="#dc2626"/>
              <circle cx="0" cy="-64" r="96" fill="#e2c7b3" stroke="#090a0e" stroke-width="8"/>
              <path d="M-100 -64 A100 100 0 0 1 100 -64 L70 -90 L44 -68 L14 -94 L-12 -68 L-44 -90 L-72 -68 Z" fill="#111318" stroke="#090a0e" stroke-width="6" stroke-linejoin="round"/>
              <circle cx="-34" cy="-58" r="26" fill="#ffffff" stroke="#090a0e" stroke-width="6"/>
              <circle cx="34" cy="-58" r="26" fill="#ffffff" stroke="#090a0e" stroke-width="6"/>
              <circle cx="-34" cy="-58" r="6" fill="#090a0e"/><circle cx="34" cy="-58" r="6" fill="#090a0e"/>
              <!-- Gaping O scream mouth -->
              <ellipse cx="0" cy="-4" rx="28" ry="34" fill="#471918" stroke="#090a0e" stroke-width="6"/>
              <path class="sweat" d="M72 -106 Q88 -74 72 -62 Q56 -74 72 -106 Z" fill="#7dd3fc" stroke="#090a0e" stroke-width="4"/>
            </g>
          </svg>
        </div>

        <!-- SCENE 4: Stark Black End Card with White Setup + Crimson/Orange Punchline -->
        <div class="scene" id="scene-end">
          <div id="end-setup">{html.escape(end_setup)}</div>
          <div id="end-punch">{html.escape(end_punch)}</div>
        </div>
      </div>

      <div id="crimson-wash"></div>
      <div id="vignette"></div>
      <div id="flicker-black"></div>
      <div id="captions">{cap_divs}</div>
    </div>

    <script>
      window.__timelines = window.__timelines || {{}};
      const caps = {caps_json};
      const tl = gsap.timeline({{ paused: true }});

      // Scene 1: Exterior establishing shot (0 -> {t_s1})
      tl.set("#scene-ext", {{ opacity: 1 }}, 0);
      tl.fromTo("#hero-ext", {{ y: 24 }}, {{ y: 0, duration: {t_s1}, ease: "power1.out" }}, 0);
      tl.to("#scene-ext", {{ opacity: 0, duration: 0.16 }}, {t_s1});

      // Scene 2: Hallway entry -> fluorescent flicker -> door swings -> entity steps out!
      tl.to("#scene-hall", {{ opacity: 1, duration: 0.16 }}, {t_s1});
      tl.fromTo("#hero-hall", {{ scale: 0.94, svgOrigin: "0 190" }}, {{ scale: 1.04, svgOrigin: "0 190", duration: {round(t_s2 - t_s1, 2)}, ease: "power1.inOut" }}, {t_s1});
      // Fluorescent light flicker
      [0.3, 0.45, 0.62, 1.35, 1.48].forEach((off) => {{
        const ft = {t_s1} + off;
        tl.to("#flicker-black", {{ opacity: 0.65, duration: 0.05 }}, ft);
        tl.to("#flicker-black", {{ opacity: 0, duration: 0.07 }}, ft + 0.05);
      }});
      // Door swings open & tall shadow entity reveals with chromatic glitch + crimson wash!
      tl.to("#hall-door", {{ scaleX: 0.14, svgOrigin: "355 980", duration: 0.6, ease: "power2.inOut" }}, {round(t_s2 - 0.5, 2)});
      tl.to("#entity-wrap", {{ opacity: 1, scale: 1.08, svgOrigin: "0 0", duration: 0.35, ease: "back.out(1.4)" }}, {t_s2});
      tl.to("#crimson-wash", {{ opacity: 0.95, duration: 0.4, ease: "power2.out" }}, {t_s2});
      tl.to("#hero-mouth-hall", {{ attr: {{ ry: 28, rx: 22 }}, duration: 0.2 }}, {t_s2});
      // Chromatic aberration jitter
      for (let g = 0; g < 6; g++) {{
        const gt = {t_s2} + g * 0.16;
        tl.to("#entity-red", {{ x: g % 2 === 0 ? -16 : -6, duration: 0.08 }}, gt);
        tl.to("#entity-cyan", {{ x: g % 2 === 0 ? 16 : 6, duration: 0.08 }}, gt);
      }}
      tl.to("#scene-hall", {{ opacity: 0, duration: 0.14 }}, {t_s3});
      tl.to("#crimson-wash", {{ opacity: 0, duration: 0.18 }}, {t_s3});

      // Scene 3: CCTV Split-Screen Twist ({t_s3} -> {t_s4})
      tl.to("#scene-cctv", {{ opacity: 1, duration: 0.14 }}, {t_s3});
      tl.to("#cctv-entity", {{ opacity: 1, duration: 0.45 }}, {round(t_s3 + 0.45, 2)});
      for (let b = 0; b < 5; b++) {{
        const bt = {t_s3} + b * 0.55;
        tl.to("#rec-dot", {{ opacity: b % 2 === 0 ? 0.15 : 1, duration: 0.2 }}, bt);
      }}
      tl.to("#scene-cctv", {{ opacity: 0, duration: 0.2 }}, {t_s4});

      // Scene 4: Stark End Card ({t_s4} -> {t_end})
      tl.to("#scene-end", {{ opacity: 1, duration: 0.25 }}, {t_s4});
      tl.fromTo("#end-setup", {{ opacity: 0, y: 18 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power2.out" }}, {round(t_s4 + 0.15, 2)});
      tl.fromTo("#end-punch", {{ opacity: 0, y: 20, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.48, ease: "back.out(1.5)" }}, {round(t_s4 + 0.65, 2)});

      // Subtle animated sweat drops across scenes
      tl.to(".sweat", {{ y: 18, opacity: 0.85, duration: 0.85, repeat: Math.max(1, Math.floor({t_end} / 0.85)), yoyo: true, ease: "sine.inOut" }}, 0);

      // Synced Whisper Captions
      caps.forEach((c, idx) => {{
        const sel = `#cap-${{idx}}`;
        tl.fromTo(sel, {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.12 }}, c.start);
        tl.to(sel, {{ opacity: 0, y: -8, duration: 0.1 }}, Math.max(c.start + 0.2, c.end - 0.1));
      }});

      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
"""


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Build a 2D Stickman Horror Story short with EdgeTTS + FFmpeg + Whisper + HyperFrames.")
    p.add_argument("--name", required=True, help="Project folder name inside stickman-engine/projects/")
    p.add_argument("--lang", choices=["en", "hi"], default="en")
    p.add_argument("--text", required=True, help="Narration script text")
    p.add_argument("--voice", default=None, help="Optional EdgeTTS voice override")
    p.add_argument("--rate", default="-8%")
    p.add_argument("--pitch", default="-10Hz")
    p.add_argument("--whisper-model", default=None, help="Default: base.en for en, small for hi")
    p.add_argument("--building-label", default="+ HOSPITAL +")
    p.add_argument("--hall-sign", default="3RD FLOOR | 309")
    p.add_argument("--cam-label", default="CAM 03 - 3RD FLOOR")
    p.add_argument("--end-setup", default="Before your next night shift...")
    p.add_argument("--end-punch", default="check the CCTV first.")
    p.add_argument("--skip-render", action="store_true")
    return p.parse_args()


def main() -> int:
    args = parse_args()
    voice = args.voice or DEFAULT_VOICES[args.lang]
    w_model = args.whisper_model or ("base.en" if args.lang == "en" else "small")

    proj_dir = (PROJECTS_DIR / args.name).resolve()
    assets_dir = proj_dir / "assets"
    whisper_dir = proj_dir / "whisper"
    assets_dir.mkdir(parents=True, exist_ok=True)

    # Copy standalone local JS & fonts
    for fn in ["gsap.min.js", "NotoSans.ttf", "NotoSansDevanagari.ttf"]:
        src = VENDOR_DIR / fn
        if src.exists():
            shutil.copy2(src, assets_dir / fn)

    # Minimal HyperFrames config files
    (proj_dir / "hyperframes.json").write_text(json.dumps({
        "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
        "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"},
    }, indent=2), encoding="utf-8")
    (proj_dir / "meta.json").write_text(json.dumps({"id": args.name, "name": f"Stickman Horror — {args.name}"}, indent=2), encoding="utf-8")
    (proj_dir / "package.json").write_text(json.dumps({
        "name": args.name, "private": True, "type": "module",
        "scripts": {"dev": "hyperframes preview", "check": "hyperframes check", "render": "hyperframes render --fps 30 -o out.mp4"},
    }, indent=2), encoding="utf-8")

    # 1. EdgeTTS
    print("\n[1/4] Generating deep horror voiceover with EdgeTTS...", flush=True)
    voice_mp3 = assets_dir / "voice-raw.mp3"
    voice_vtt = assets_dir / "voice-raw.vtt"
    generate_voiceover(args.text, voice_mp3, voice_vtt, voice, args.rate, args.pitch)

    # 2. FFmpeg (dark drone + loudness normalize -14.1 LUFS)
    print("\n[2/4] Synthesizing horror drone & mixing to -14.1 LUFS with FFmpeg...", flush=True)
    drone_wav = assets_dir / "drone.wav"
    mixed_mp3 = assets_dir / "audio.mp3"
    total_dur = build_horror_audio_mix(voice_mp3, drone_wav, mixed_mp3, pad_tail_s=2.8)
    print(f"Final audio duration: {total_dur:.2f}s", flush=True)

    # 3. Whisper word timestamps
    print(f"\n[3/4] Transcribing word timestamps with Whisper ({w_model})...", flush=True)
    words = transcribe_words(mixed_mp3, whisper_dir, w_model, args.lang)
    (proj_dir / "transcript.json").write_text(json.dumps(words, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Synced {len(words)} words.", flush=True)

    # 4. HyperFrames 2D SVG composition
    print("\n[4/4] Building 2D SVG/GSAP HyperFrames composition...", flush=True)
    html_text = render_html(
        total_dur=total_dur,
        building_label=args.building_label,
        hall_sign=args.hall_sign,
        cam_label=args.cam_label,
        end_setup=args.end_setup,
        end_punch=args.end_punch,
        words=words,
    )
    (proj_dir / "index.html").write_text(html_text, encoding="utf-8")

    run(["hyperframes", "lint", "."], cwd=proj_dir)
    if not args.skip_render:
        run(["hyperframes", "render", "--fps", "30", "-o", str(proj_dir / "out.mp4"), "."], cwd=proj_dir)
        print(f"\nDONE! Rendered: {proj_dir / 'out.mp4'}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
