#!/usr/bin/env python3
"""Builds the full articulated 2D stickman horror episode 'प्लेटफॉर्म नंबर 0' (BEYONDPIXELS).

Features genuine 2D vector animation (zero static slideshows!):
  - Fixed reusable SVG character rigs (Aarav, Station Master, Unknown Passenger)
  - Real blinking, eye tracking, breathing chest, walk cycles, head turns, trembling hands
  - 30fps audio-RMS-driven 4-shape lip-sync strictly on the speaking character
  - Animated environments (fog, rain, sparks, ceiling fan, ticking clock, blinking signals,
    moving ghost train with headlights & steam, rolling CCTV scanlines & RGB glitches)
  - Crisp <=2-line Hindi subtitles with red/yellow horror word highlights
  - Clean `BEYONDPIXELS` glitch logo outro
"""

from __future__ import annotations

import argparse
import html
import json
import math
import subprocess
from pathlib import Path

PROJ_DIR = Path(__file__).resolve().parent


def run(cmd: list[str], cwd: Path) -> None:
    print("+ " + " ".join(cmd), flush=True)
    subprocess.run(cmd, cwd=cwd, check=True)


def svg_mouth_group(prefix: str, y: int = -10, dark: str = "#3d1818") -> str:
    """4 crisp anime-stickman viseme mouth shapes toggled cleanly via lip-sync curve."""
    return f"""
      <g id="{prefix}-mouth">
        <path id="{prefix}-m0" d="M-18 {y} Q0 {y+3} 18 {y}" fill="none" stroke="#090a0e" stroke-width="5.5" stroke-linecap="round"/>
        <ellipse id="{prefix}-m1" cx="0" cy="{y+2}" rx="12" ry="7" fill="{dark}" stroke="#090a0e" stroke-width="5" opacity="0"/>
        <ellipse id="{prefix}-m2" cx="0" cy="{y+3}" rx="18" ry="13" fill="{dark}" stroke="#090a0e" stroke-width="5" opacity="0"/>
        <ellipse id="{prefix}-m3" cx="0" cy="{y+4}" rx="22" ry="20" fill="{dark}" stroke="#090a0e" stroke-width="5.5" opacity="0"/>
      </g>"""


def svg_aarav(prefix: str, show_legs: bool = True, terrified: bool = False) -> str:
    """Fixed AARAV rig (24yo Indian male railway employee, dark navy uniform, lanyard ID card)."""
    pupil_r = 4.5 if terrified else 7
    eye_r = 25 if terrified else 22
    brow_l = "M-56 -88 L-16 -104" if terrified else "M-54 -94 L-16 -90"
    brow_r = "M16 -104 L56 -88" if terrified else "M16 -90 L54 -94"
    legs = ""
    if show_legs:
        legs = f"""
        <g id="{prefix}-legL">
          <rect x="-44" y="210" width="36" height="196" rx="10" fill="#17202e" stroke="#090a0e" stroke-width="7"/>
          <rect x="-54" y="392" width="54" height="24" rx="8" fill="#0d1117" stroke="#090a0e" stroke-width="6"/>
        </g>
        <g id="{prefix}-legR">
          <rect x="8" y="210" width="36" height="196" rx="10" fill="#17202e" stroke="#090a0e" stroke-width="7"/>
          <rect x="4" y="392" width="54" height="24" rx="8" fill="#0d1117" stroke="#090a0e" stroke-width="6"/>
        </g>"""
    return f"""
      <g id="{prefix}">
        {legs}
        <g id="{prefix}-body">
          <g id="{prefix}-armL">
            <rect x="-90" y="54" width="30" height="162" rx="14" fill="#1b3556" stroke="#090a0e" stroke-width="7"/>
            <circle cx="-75" cy="218" r="16" fill="#d9b79c" stroke="#090a0e" stroke-width="6"/>
          </g>
          <g id="{prefix}-armR">
            <rect x="60" y="54" width="30" height="162" rx="14" fill="#1b3556" stroke="#090a0e" stroke-width="7"/>
            <circle cx="75" cy="218" r="16" fill="#d9b79c" stroke="#090a0e" stroke-width="6"/>
          </g>
          <!-- Navy Railway Uniform Torso -->
          <rect x="-64" y="42" width="128" height="184" rx="18" fill="#1e3a5f" stroke="#090a0e" stroke-width="7"/>
          <!-- Collar & tie strip -->
          <path d="M-24 42 L0 86 L24 42" fill="#d9b79c" stroke="#090a0e" stroke-width="6"/>
          <polygon points="-7,72 7,72 10,162 0,174 -10,162" fill="#0f1c2e" stroke="#090a0e" stroke-width="4"/>
          <!-- Shoulder Epaulettes -->
          <rect x="-62" y="44" width="32" height="12" rx="4" fill="#102138" stroke="#090a0e" stroke-width="4"/>
          <rect x="30" y="44" width="32" height="12" rx="4" fill="#102138" stroke="#090a0e" stroke-width="4"/>
          <!-- Lanyard & Employee ID Card -->
          <path d="M-18 46 L0 128 L18 46" fill="none" stroke="#94a3b8" stroke-width="4"/>
          <rect x="-18" y="128" width="36" height="46" rx="4" fill="#f1f5f9" stroke="#090a0e" stroke-width="4"/>
          <rect x="-12" y="135" width="24" height="20" rx="2" fill="#334155"/>
          <rect x="-12" y="160" width="24" height="5" fill="#dc2626"/>
          <!-- Belt -->
          <rect x="-62" y="200" width="124" height="18" fill="#0f172a" stroke="#090a0e" stroke-width="5"/>
          <rect x="-12" y="199" width="24" height="20" fill="#cbd5e1" stroke="#090a0e" stroke-width="4"/>

          <!-- Head -->
          <g id="{prefix}-head">
            <rect x="-13" y="8" width="26" height="36" fill="#d9b79c" stroke="#090a0e" stroke-width="6"/>
            <circle cx="0" cy="-64" r="92" fill="#d9b79c" stroke="#090a0e" stroke-width="8"/>
            <!-- Exact circular crown arc hair (zero skin gap!) -->
            <path d="M-96 -64 A96 96 0 0 1 96 -64 L68 -90 L42 -68 L14 -94 L-14 -68 L-44 -90 L-70 -68 Z" fill="#111318" stroke="#090a0e" stroke-width="6" stroke-linejoin="round"/>
            <!-- Slight tired under-eye lines -->
            <path d="M-48 -32 Q-32 -26 -16 -32" fill="none" stroke="#8a6c56" stroke-width="3.5" opacity="0.7"/>
            <path d="M16 -32 Q32 -26 48 -32" fill="none" stroke="#8a6c56" stroke-width="3.5" opacity="0.7"/>
            <!-- Eyes + tracking pupils + blinking lids -->
            <circle cx="-32" cy="-58" r="{eye_r}" fill="#f8fafc" stroke="#090a0e" stroke-width="6"/>
            <circle cx="32" cy="-58" r="{eye_r}" fill="#f8fafc" stroke="#090a0e" stroke-width="6"/>
            <circle id="{prefix}-pupL" cx="-32" cy="-58" r="{pupil_r}" fill="#090a0e"/>
            <circle id="{prefix}-pupR" cx="32" cy="-58" r="{pupil_r}" fill="#090a0e"/>
            <rect id="{prefix}-lidL" x="-59" y="-86" width="54" height="0" rx="8" fill="#d9b79c" stroke="#090a0e" stroke-width="0"/>
            <rect id="{prefix}-lidR" x="5" y="-86" width="54" height="0" rx="8" fill="#d9b79c" stroke="#090a0e" stroke-width="0"/>
            <!-- Brows -->
            <path id="{prefix}-browL" d="{brow_l}" fill="none" stroke="#111318" stroke-width="7" stroke-linecap="round"/>
            <path id="{prefix}-browR" d="{brow_r}" fill="none" stroke="#111318" stroke-width="7" stroke-linecap="round"/>
            {svg_mouth_group(prefix, y=-10)}
            <path id="{prefix}-sweat" d="M70 -106 Q84 -78 70 -66 Q56 -78 70 -106 Z" fill="#7dd3fc" stroke="#090a0e" stroke-width="4" opacity="{'1' if terrified else '0'}"/>
          </g>
        </g>
      </g>"""


def svg_station_master(prefix: str, show_legs: bool = True, floating: bool = False) -> str:
    """Fixed STATION MASTER rig (60yo Indian male, grey hair, wrinkles, old olive railway uniform)."""
    legs = ""
    if show_legs:
        legs = f"""
        <g id="{prefix}-legL">
          <rect x="-44" y="210" width="36" height="196" rx="10" fill="#2f352b" stroke="#090a0e" stroke-width="7"/>
          <rect x="-54" y="392" width="54" height="24" rx="8" fill="#0d1117" stroke="#090a0e" stroke-width="6"/>
        </g>
        <g id="{prefix}-legR">
          <rect x="8" y="210" width="36" height="196" rx="10" fill="#2f352b" stroke="#090a0e" stroke-width="7"/>
          <rect x="4" y="392" width="54" height="24" rx="8" fill="#0d1117" stroke="#090a0e" stroke-width="6"/>
        </g>"""
    return f"""
      <g id="{prefix}">
        {legs}
        <g id="{prefix}-body">
          <rect x="-92" y="54" width="32" height="162" rx="14" fill="#464e3e" stroke="#090a0e" stroke-width="7"/>
          <rect x="60" y="54" width="32" height="162" rx="14" fill="#464e3e" stroke="#090a0e" stroke-width="7"/>
          <circle cx="-76" cy="218" r="16" fill="#c79e82" stroke="#090a0e" stroke-width="6"/>
          <circle cx="76" cy="218" r="16" fill="#c79e82" stroke="#090a0e" stroke-width="6"/>
          <!-- Old Olive-Khaki Railway Coat -->
          <rect x="-66" y="42" width="132" height="188" rx="18" fill="#4c5443" stroke="#090a0e" stroke-width="7"/>
          <path d="M-26 42 L0 88 L26 42" fill="#2b3026" stroke="#090a0e" stroke-width="6"/>
          <!-- Brass Buttons -->
          <circle cx="0" cy="116" r="6" fill="#d4af37" stroke="#090a0e" stroke-width="3"/>
          <circle cx="0" cy="152" r="6" fill="#d4af37" stroke="#090a0e" stroke-width="3"/>
          <circle cx="0" cy="188" r="6" fill="#d4af37" stroke="#090a0e" stroke-width="3"/>
          <!-- Shoulder Epaulettes -->
          <rect x="-64" y="44" width="34" height="12" rx="4" fill="#2b3026" stroke="#090a0e" stroke-width="4"/>
          <rect x="30" y="44" width="34" height="12" rx="4" fill="#2b3026" stroke="#090a0e" stroke-width="4"/>
          <!-- Head -->
          <g id="{prefix}-head">
            <rect x="-14" y="8" width="28" height="36" fill="#c79e82" stroke="#090a0e" stroke-width="6"/>
            <circle cx="0" cy="-64" r="94" fill="#c79e82" stroke="#090a0e" stroke-width="8"/>
            <!-- Grey Hair Arc -->
            <path d="M-98 -64 A98 98 0 0 1 98 -64 L74 -92 L38 -78 L0 -96 L-38 -78 L-74 -92 Z" fill="#9ca3af" stroke="#090a0e" stroke-width="6" stroke-linejoin="round"/>
            <!-- Forehead & eye wrinkles -->
            <path d="M-36 -110 Q0 -116 36 -110" fill="none" stroke="#785843" stroke-width="3.5" opacity="0.75"/>
            <path d="M-28 -99 Q0 -104 28 -99" fill="none" stroke="#785843" stroke-width="3.5" opacity="0.65"/>
            <!-- Eyes (serious, slightly narrowed) -->
            <circle cx="-32" cy="-58" r="20" fill="#e5e7eb" stroke="#090a0e" stroke-width="6"/>
            <circle cx="32" cy="-58" r="20" fill="#e5e7eb" stroke="#090a0e" stroke-width="6"/>
            <circle id="{prefix}-pupL" cx="-32" cy="-56" r="6" fill="#090a0e"/>
            <circle id="{prefix}-pupR" cx="32" cy="-56" r="6" fill="#090a0e"/>
            <rect id="{prefix}-lidL" x="-54" y="-82" width="44" height="0" rx="6" fill="#c79e82" stroke="#090a0e" stroke-width="0"/>
            <rect id="{prefix}-lidR" x="10" y="-82" width="44" height="0" rx="6" fill="#c79e82" stroke="#090a0e" stroke-width="0"/>
            <!-- Stern grey brows -->
            <path d="M-56 -88 L-14 -82" fill="none" stroke="#4b5563" stroke-width="8" stroke-linecap="round"/>
            <path d="M14 -82 L56 -88" fill="none" stroke="#4b5563" stroke-width="8" stroke-linecap="round"/>
            <!-- Grey Mustache -->
            <path d="M-28 -22 Q0 -34 28 -22 Q16 -14 0 -18 Q-16 -14 -28 -22 Z" fill="#9ca3af" stroke="#090a0e" stroke-width="4"/>
            {svg_mouth_group(prefix, y=-6, dark="#261010")}
          </g>
        </g>
      </g>"""


def svg_passenger(prefix: str, focal: bool = False) -> str:
    """Fixed UNKNOWN PASSENGER rig (pale emotionless face, wide unblinking eyes, vintage dark coat)."""
    return f"""
      <g id="{prefix}">
        <rect x="-58" y="42" width="116" height="190" rx="16" fill="#23252a" stroke="#090a0e" stroke-width="7"/>
        <path d="M-28 42 L0 90 L28 42" fill="#17191d" stroke="#090a0e" stroke-width="6"/>
        <g id="{prefix}-head">
          <rect x="-12" y="10" width="24" height="34" fill="#d4ddd8" stroke="#090a0e" stroke-width="6"/>
          <circle cx="0" cy="-62" r="88" fill="#dbe3de" stroke="#090a0e" stroke-width="8"/>
          <path d="M-92 -62 A92 92 0 0 1 92 -62 L64 -92 L0 -84 L-64 -92 Z" fill="#16181c" stroke="#090a0e" stroke-width="6" stroke-linejoin="round"/>
          <!-- Deep eerie hollow eye circles -->
          <circle cx="-30" cy="-56" r="22" fill="#eef2f0" stroke="#090a0e" stroke-width="6"/>
          <circle cx="30" cy="-56" r="22" fill="#eef2f0" stroke="#090a0e" stroke-width="6"/>
          <circle cx="-30" cy="-56" r="5" fill="#090a0e"/>
          <circle cx="30" cy="-56" r="5" fill="#090a0e"/>
          {svg_mouth_group(prefix, y=-12, dark="#1f2326") if focal else '<line x1="-18" y1="-12" x2="18" y2="-12" stroke="#090a0e" stroke-width="5"/>'}
        </g>
      </g>"""


def highlight_hindi(text: str) -> str:
    """Safely escape text and highlight critical horror keywords in red/yellow."""
    escaped = html.escape(text)
    red_words = [
        "प्लेटफॉर्म ज़ीरो", "प्लेटफॉर्म नंबर ज़ीरो", "कोई रेलवे ट्रैक ही नहीं",
        "पैर ज़मीन को छू", "मरने वालों", "आरव का भी था", "तुम्हारे लिए है",
        "देर हो चुकी", "मत जाना",
    ]
    yellow_words = [
        "12 बजे", "2 बजे", "2:13", "20 साल पहले", "आखिर आ ही गए",
        "नाम कैसे जानते", "नहीं... ये मैं नहीं", "CCTV", "अखबार",
    ]
    for w in red_words:
        ew = html.escape(w)
        escaped = escaped.replace(ew, f'<span class="hl-red">{ew}</span>')
    for w in yellow_words:
        ew = html.escape(w)
        escaped = escaped.replace(ew, f'<span class="hl-yel">{ew}</span>')
    return escaped


def split_subtitle_chunks(lines: list[dict]) -> list[dict]:
    """Split long narration lines into punchy <=2-line cards synced across their spoken duration."""
    chunks = []
    for ln in lines:
        txt = ln["subtitle"].strip()
        dur = ln["end"] - ln["start"]
        # Keep short lines intact; split long sentences on । or ...
        if len(txt) <= 72:
            chunks.append({
                "speaker": ln["speaker"],
                "start": ln["start"],
                "end": ln["end"],
                "html": highlight_hindi(txt),
            })
        else:
            parts = []
            for p in txt.replace("। ", "।|").split("|"):
                p = p.strip()
                if not p:
                    continue
                if len(p) > 76 and "..." in p:
                    subp = [x.strip() for x in p.split("...") if x.strip()]
                    for si, sp in enumerate(subp):
                        parts.append(sp + ("..." if si < len(subp) - 1 else ""))
                else:
                    parts.append(p)
            total_chars = sum(max(1, len(p)) for p in parts)
            t = ln["start"]
            for pi, p in enumerate(parts):
                share = dur * (max(1, len(p)) / total_chars)
                t_end = ln["end"] if pi == len(parts) - 1 else round(t + share, 2)
                chunks.append({
                    "speaker": ln["speaker"],
                    "start": round(t, 2),
                    "end": round(t_end, 2),
                    "html": highlight_hindi(p),
                })
                t = t_end
    return chunks


def build_lipsync_events(lines: list[dict], lipsync: dict[str, list[int]]) -> list[tuple[float, str, int]]:
    """Map each speaking character line to compact (time, svg_prefix, viseme) state changes."""
    # Map clip id -> on-screen SVG character prefix
    target_map = {
        "s1_aarav": "aarav-s1",
        "s2_sm1": "sm-s2",
        "s2_aarav": "aarav-s2",
        "s2_sm2": "sm-s2",
        "s3_aarav": "aarav-s3",
        "s4_aarav": "aarav-s4",
        "s5_pass": "pass-main",
        "s5_aarav": "aarav-s5",
        "s6_sm": "sm-s6",
        "s6_aarav": "aarav-s6",
        "s7_aarav": "aarav-s7",
        "s8_unknown": "sm-s8",  # eerie shadow/sm presence in CCTV
    }
    events: list[tuple[float, str, int]] = []
    for ln in lines:
        lid = ln["id"]
        pref = target_map.get(lid)
        curve = lipsync.get(lid)
        if not pref or not curve:
            continue
        t0 = ln["start"]
        prev = -1
        for fi, v in enumerate(curve):
            # Sample at ~10 Hz (every 3 frames) for super smooth natural animation without bloating JS
            if fi % 3 != 0 and fi != len(curve) - 1:
                continue
            if v != prev:
                events.append((round(t0 + fi / 30.0, 3), pref, v))
                prev = v
        # Ensure mouth cleanly closes at end of dialogue
        events.append((round(ln["end"] + 0.05, 3), pref, 0))
    return events


def build_html(tl_data: dict, lipsync: dict[str, list[int]]) -> str:
    dur = float(tl_data["duration"])
    s = tl_data["scenes"]
    lines = tl_data["lines"]

    sub_chunks = split_subtitle_chunks(lines)
    badge_map = {
        "NARRATOR": "",
        "AARAV": "आरव",
        "STATION_MASTER": "स्टेशन मास्टर",
        "UNKNOWN": "अज्ञात आवाज़",
    }
    cls_map = {
        "NARRATOR": "spk-narr",
        "AARAV": "spk-aarav",
        "STATION_MASTER": "spk-sm",
        "UNKNOWN": "spk-unk",
    }
    sub_items = []
    for i, c in enumerate(sub_chunks):
        b = badge_map.get(c["speaker"], "")
        b_html = f'<div class="sub-badge">{b}</div>' if b else ""
        sub_items.append(
            f'<div class="sub {cls_map.get(c["speaker"], "spk-narr")}" id="sub-{i}">'
            f'{b_html}<div class="sub-text">{c["html"]}</div></div>'
        )
    subs_html = "\n".join(sub_items)
    subs_json = json.dumps(sub_chunks, ensure_ascii=False)
    scenes_json = json.dumps(s)
    lip_events = build_lipsync_events(lines, lipsync)
    lip_json = json.dumps(lip_events)

    # Deterministic rain streaks (Scene 1) & dust motes (Scene 3/4/6)
    rain_lines = "".join(
        f'<line x1="{(i * 97) % 1080}" y1="{(i * 211) % 1920}" x2="{((i * 97) % 1080) - 34}" y2="{((i * 211) % 1920) + 120}" '
        f'stroke="#a5c4d4" stroke-width="2" opacity="{0.18 + (i % 4) * 0.08:.2f}"/>'
        for i in range(42)
    )
    dust_dots = "".join(
        f'<circle cx="{(i * 131 + 40) % 1000}" cy="{(i * 179 + 60) % 1800}" r="{2 + (i % 3)}" fill="#dbeafe" opacity="0.28"/>'
        for i in range(28)
    )

    return f"""<!doctype html>
<html lang="hi" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/gsap.min.js"></script>
    <style>
      @font-face {{
        font-family: "NotoDeva";
        src: url("assets/NotoSansDevanagari.ttf") format("truetype");
        font-weight: 100 900;
        font-display: block;
      }}
      @font-face {{
        font-family: "NotoSans";
        src: url("assets/NotoSans.ttf") format("truetype");
        font-weight: 100 900;
        font-display: block;
      }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{
        width: 1080px; height: 1920px; overflow: hidden;
        background: #06090f;
        font-family: "NotoDeva", "NotoSans", sans-serif;
      }}
      #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #06090f; }}
      .clip {{ position: absolute; inset: 0; }}
      .scene {{ position: absolute; inset: 0; opacity: 0; overflow: hidden; }}
      svg.stage-svg {{ display: block; width: 1080px; height: 1920px; }}

      .fog {{
        position: absolute; left: -24%; width: 148%; height: 340px;
        background: radial-gradient(ellipse at 50% 50%, rgba(155,185,205,0.28) 0%, rgba(105,135,155,0.10) 48%, transparent 76%);
        filter: blur(18px); pointer-events: none;
      }}
      .scanlines {{
        position: absolute; inset: 0; pointer-events: none;
        background: repeating-linear-gradient(to bottom, transparent 0px, transparent 3px, rgba(0,0,0,0.34) 4px, rgba(0,0,0,0.34) 6px);
      }}
      #vignette {{
        position: absolute; inset: 0; pointer-events: none; z-index: 22;
        background: radial-gradient(ellipse at 50% 45%, transparent 40%, rgba(3,5,10,0.80) 100%);
      }}
      #flicker {{ position: absolute; inset: 0; pointer-events: none; z-index: 24; background: #04060b; opacity: 0; }}
      #glitch {{
        position: absolute; inset: 0; pointer-events: none; z-index: 26; opacity: 0; mix-blend-mode: screen;
        background: linear-gradient(90deg, rgba(255,0,60,0.42) 0%, transparent 28%, rgba(0,255,210,0.38) 62%, transparent 82%, rgba(255,0,60,0.3) 100%);
      }}
      #blackout {{ position: absolute; inset: 0; pointer-events: none; z-index: 30; background: #000000; opacity: 0; }}

      /* Clean Reels-safe <=2-line Hindi subtitles */
      #subtitles {{
        position: absolute; left: 60px; right: 60px; bottom: 235px;
        display: flex; justify-content: center; align-items: flex-end;
        pointer-events: none; z-index: 35;
      }}
      .sub {{
        position: absolute; bottom: 0; left: 0; right: 0; margin: 0 auto; max-width: 960px;
        padding: 16px 26px; border-radius: 14px;
        background: rgba(5, 8, 13, 0.78);
        border: 2px solid rgba(148,163,184,0.22);
        text-align: center; opacity: 0;
        box-shadow: 0 10px 30px rgba(0,0,0,0.85);
      }}
      .sub-badge {{
        display: inline-block; margin-bottom: 6px; padding: 2px 14px; border-radius: 999px;
        font-size: 21px; font-weight: 800; letter-spacing: 1px;
        background: rgba(255,255,255,0.12); color: #e2e8f0;
      }}
      .sub-text {{
        color: #f8fafc; font-size: 39px; font-weight: 800; line-height: 1.34;
        text-shadow: 0 3px 10px rgba(0,0,0,0.95), 0 0 4px #000;
      }}
      .hl-red {{ color: #ff574d; }}
      .hl-yel {{ color: #fde047; }}
      .spk-aarav {{ border-color: rgba(56,189,248,0.48); }}
      .spk-aarav .sub-badge {{ background: rgba(56,189,248,0.18); color: #7dd3fc; }}
      .spk-sm {{ border-color: rgba(245,158,11,0.55); }}
      .spk-sm .sub-badge {{ background: rgba(245,158,11,0.22); color: #fcd34d; }}
      .spk-unk {{ border-color: rgba(239,68,68,0.62); }}
      .spk-unk .sub-badge {{ background: rgba(239,68,68,0.25); color: #fca5a5; }}

      /* Final End Card & BEYONDPIXELS Logo */
      #end-card {{
        position: absolute; inset: 0; z-index: 40; background: #000000; opacity: 0;
        display: flex; flex-direction: column; align-items: center; justify-content: center;
        padding: 90px; text-align: center; gap: 36px;
      }}
      #end-q {{
        color: #f8fafc; font-size: 68px; font-weight: 900; line-height: 1.3;
        text-shadow: 0 0 30px rgba(239,68,68,0.65);
        opacity: 0;
      }}
      #end-q span {{ color: #ef4444; }}
      #brand-logo {{
        opacity: 0; display: flex; flex-direction: column; align-items: center; gap: 12px;
      }}
      #brand-name {{
        font-family: "NotoSans", sans-serif; font-size: 72px; font-weight: 900;
        letter-spacing: 10px; color: #f8fafc;
        text-shadow: -3px 0 rgba(239,68,68,0.75), 3px 0 rgba(34,211,238,0.75);
      }}
      #brand-sub {{
        font-family: "NotoSans", sans-serif; font-size: 24px; letter-spacing: 8px; color: #94a3b8;
      }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{dur}" data-width="1080" data-height="1920">
      <audio id="soundtrack" src="assets/audio.mp3" data-start="0" data-duration="{dur}" data-track-index="1"></audio>

      <div id="stage" class="clip" data-start="0" data-duration="{dur}" data-track-index="0">

        <!-- SCENE 1: नई नौकरी (Midnight Railway Station + Walking Aarav) -->
        <div class="scene" id="sc-1" style="background: linear-gradient(180deg,#080d16 0%,#121d2b 58%,#0d141c 100%);">
          <svg class="stage-svg" viewBox="0 0 1080 1920">
            <!-- Moon & Misty Mountains Parallax Back -->
            <g id="s1-bg">
              <circle cx="820" cy="260" r="88" fill="#cbd5e1" opacity="0.16"/>
              <circle cx="820" cy="260" r="56" fill="#d4dee8"/>
              <polygon points="-80,980 210,720 490,900 760,680 1160,960 1160,1200 -80,1200" fill="#0d1622"/>
              <polygon points="-80,1040 310,840 620,1020 940,800 1160,1040 1160,1260 -80,1260" fill="#111c29"/>
            </g>
            <!-- Station Canopy, Sign & Signal -->
            <g id="s1-mid">
              <rect x="-40" y="1220" width="1160" height="700" fill="#151f29" stroke="#090a0e" stroke-width="6"/>
              <!-- Railway Tracks at bottom edge -->
              <rect x="-40" y="1600" width="1160" height="140" fill="#0a0e13"/>
              <line x1="-40" y1="1635" x2="1120" y2="1635" stroke="#475569" stroke-width="8"/>
              <line x1="-40" y1="1700" x2="1120" y2="1700" stroke="#475569" stroke-width="8"/>
              <!-- Station Canopy Roof & Pillars -->
              <polygon points="0,780 1080,780 1080,850 0,850" fill="#1b2630" stroke="#090a0e" stroke-width="7"/>
              <rect x="130" y="850" width="28" height="440" fill="#24313c" stroke="#090a0e" stroke-width="6"/>
              <rect x="920" y="850" width="28" height="440" fill="#24313c" stroke="#090a0e" stroke-width="6"/>
              <!-- Yellow hanging station lamps + volumetric cones -->
              <g id="s1-lamp1">
                <polygon points="310,852 130,1480 490,1480" fill="rgba(250,204,21,0.10)"/>
                <rect x="276" y="846" width="68" height="18" rx="6" fill="#fef08a" style="filter: drop-shadow(0 0 22px rgba(250,204,21,0.8));"/>
              </g>
              <g id="s1-lamp2">
                <polygon points="770,852 590,1480 950,1480" fill="rgba(250,204,21,0.10)"/>
                <rect x="736" y="846" width="68" height="18" rx="6" fill="#fef08a" style="filter: drop-shadow(0 0 22px rgba(250,204,21,0.8));"/>
              </g>
              <!-- Station Nameboard -->
              <rect x="330" y="650" width="420" height="96" rx="10" fill="#eab308" stroke="#090a0e" stroke-width="7"/>
              <text x="540" y="704" text-anchor="middle" fill="#090a0e" font-size="34" font-weight="900">प्लेटफॉर्म 1 – 3</text>
              <text x="540" y="734" text-anchor="middle" fill="#1e293b" font-size="18" font-weight="800">MIDNIGHT SHIFT</text>
              <!-- Animated Railway Signal -->
              <rect x="975" y="1020" width="16" height="220" fill="#1f2937" stroke="#090a0e" stroke-width="4"/>
              <rect x="955" y="940" width="56" height="106" rx="14" fill="#111827" stroke="#090a0e" stroke-width="5"/>
              <circle id="sig-red" cx="983" cy="970" r="14" fill="#ef4444" style="filter: drop-shadow(0 0 14px #ef4444);"/>
              <circle id="sig-grn" cx="983" cy="1014" r="14" fill="#22c55e" opacity="0.2"/>
              <!-- Control Room Door Glow -->
              <rect x="640" y="970" width="180" height="270" fill="#2d2614" stroke="#090a0e" stroke-width="7"/>
              <rect x="674" y="1010" width="112" height="92" fill="#facc15" opacity="0.48"/>
            </g>
            <!-- Walking Aarav -->
            <g transform="translate(220,1150) scale(0.86)">
              {svg_aarav("aarav-s1")}
            </g>
            <!-- Moving Rain -->
            <g id="s1-rain">{rain_lines}</g>
          </svg>
          <div class="fog" id="s1-fog1" style="bottom: 240px;"></div>
          <div class="fog" id="s1-fog2" style="top: 860px; opacity: 0.65;"></div>
          <!-- Opening Brand Title -->
          <div id="s1-title" style="position:absolute;top:170px;left:60px;right:60px;text-align:center;opacity:0;">
            <div style="font-family:NotoSans,sans-serif;font-size:24px;letter-spacing:8px;color:#facc15;font-weight:800;">BEYONDPIXELS PRESENTS</div>
            <div style="font-size:80px;font-weight:900;color:#f8fafc;text-shadow:0 6px 28px rgba(0,0,0,0.95),0 0 26px rgba(239,68,68,0.45);margin-top:8px;">प्लेटफॉर्म नंबर 0</div>
          </div>
        </div>

        <!-- SCENE 2: अजीब चेतावनी (Old Railway Office + Ceiling Fan + Ticking Clock + SM & Aarav) -->
        <div class="scene" id="sc-2" style="background: linear-gradient(180deg,#12100d 0%,#1f1c16 65%,#12100c 100%);">
          <svg class="stage-svg" viewBox="0 0 1080 1920">
            <!-- Back Office Wall & Frosted Night Window -->
            <rect x="60" y="240" width="960" height="1180" fill="#232018" stroke="#090a0e" stroke-width="8"/>
            <rect x="140" y="470" width="240" height="320" fill="#101a26" stroke="#090a0e" stroke-width="8"/>
            <line x1="260" y1="470" x2="260" y2="790" stroke="#090a0e" stroke-width="6"/>
            <line x1="140" y1="630" x2="380" y2="630" stroke="#090a0e" stroke-width="6"/>
            <!-- Ticking Analog Wall Clock -->
            <g transform="translate(830,520)">
              <circle r="76" fill="#d6d3d1" stroke="#090a0e" stroke-width="8"/>
              <line x1="0" y1="0" x2="0" y2="-48" stroke="#090a0e" stroke-width="7" stroke-linecap="round"/>
              <line x1="0" y1="0" x2="36" y2="10" stroke="#090a0e" stroke-width="6" stroke-linecap="round"/>
              <g id="s2-sec-hand"><line x1="0" y1="8" x2="0" y2="-62" stroke="#dc2626" stroke-width="4" stroke-linecap="round"/></g>
              <circle r="7" fill="#090a0e"/>
            </g>
            <!-- Spinning Old Ceiling Fan -->
            <g transform="translate(540,210)">
              <line x1="0" y1="-210" x2="0" y2="0" stroke="#090a0e" stroke-width="10"/>
              <g id="s2-fan">
                <rect x="-250" y="-12" width="500" height="24" rx="10" fill="#3b362b" stroke="#090a0e" stroke-width="5"/>
                <rect x="-12" y="-120" width="24" height="240" rx="10" fill="#2d2920" stroke="#090a0e" stroke-width="5" opacity="0.5"/>
              </g>
              <circle r="24" fill="#4b4538" stroke="#090a0e" stroke-width="6"/>
            </g>
            <!-- Warm Yellow Overhead Lamp Cone -->
            <polygon points="540,360 110,1420 970,1420" fill="rgba(250,204,21,0.11)"/>
            <rect x="470" y="340" width="140" height="26" rx="10" fill="#fde047" style="filter: drop-shadow(0 0 28px rgba(250,204,21,0.85));"/>
            <!-- Office Wooden Desk -->
            <rect x="90" y="1320" width="900" height="44" rx="6" fill="#4a3525" stroke="#090a0e" stroke-width="7"/>
            <rect x="130" y="1364" width="820" height="380" fill="#2f2218" stroke="#090a0e" stroke-width="7"/>
            <!-- Station Master (seated behind desk, right-center!) -->
            <g transform="translate(690,1040) scale(1.06)">
              {svg_station_master("sm-s2", show_legs=False)}
            </g>
            <!-- Aarav (foreground left listening & reacting!) -->
            <g transform="translate(300,1110) scale(0.96)">
              {svg_aarav("aarav-s2", show_legs=False)}
            </g>
          </svg>
        </div>

        <!-- SCENE 3: CCTV पर ट्रेन (02:13 AM Control Room Monitor Flickers On -> PLATFORM 0) -->
        <div class="scene" id="sc-3" style="background: #0a1017;">
          <svg class="stage-svg" viewBox="0 0 1080 1920">
            <!-- Control Room Console Wall & Blinking LEDs -->
            <rect x="40" y="1160" width="1000" height="760" fill="#18222d" stroke="#090a0e" stroke-width="8"/>
            <g id="s3-leds">
              <circle cx="140" cy="1240" r="10" fill="#ef4444"/><circle cx="190" cy="1240" r="10" fill="#22c55e"/>
              <circle cx="240" cy="1240" r="10" fill="#facc15"/><circle cx="290" cy="1240" r="10" fill="#ef4444"/>
              <circle cx="800" cy="1240" r="10" fill="#ef4444"/><circle cx="850" cy="1240" r="10" fill="#38bdf8"/>
              <circle cx="900" cy="1240" r="10" fill="#ef4444"/><circle cx="950" cy="1240" r="10" fill="#22c55e"/>
            </g>
            <!-- Digital Clock 02:13 AM -->
            <rect x="330" y="112" width="420" height="92" rx="14" fill="#090e14" stroke="#334155" stroke-width="5"/>
            <text x="540" y="176" text-anchor="middle" fill="#f87171" font-family="NotoSans,monospace" font-size="52" font-weight="900" letter-spacing="6" style="filter: drop-shadow(0 0 14px #ef4444);">02:13 AM</text>
            <!-- Big CRT CCTV Monitor Frame -->
            <rect x="76" y="250" width="928" height="760" rx="28" fill="#1e293b" stroke="#090a0e" stroke-width="10"/>
            <g id="s3-crt-on" opacity="0">
              <rect x="108" y="282" width="864" height="696" rx="18" fill="#0d261e"/>
              <!-- Foggy Station & Train Headlights inside CCTV -->
              <rect x="108" y="700" width="864" height="278" fill="#163a2e"/>
              <!-- Signboard PLATFORM 0 -->
              <rect x="330" y="370" width="420" height="84" rx="8" fill="#102921" stroke="#4ade80" stroke-width="5"/>
              <text x="540" y="426" text-anchor="middle" fill="#86efac" font-family="NotoSans,monospace" font-size="40" font-weight="900" letter-spacing="4">PLATFORM 0</text>
              <!-- Approaching Ghost Train Headlights inside CCTV -->
              <g id="s3-train-in-cam">
                <rect x="420" y="540" width="240" height="200" rx="22" fill="#091512" stroke="#4ade80" stroke-width="4"/>
                <circle cx="490" cy="645" r="24" fill="#dcfce7" style="filter: drop-shadow(0 0 32px #86efac);"/>
                <circle cx="590" cy="645" r="24" fill="#dcfce7" style="filter: drop-shadow(0 0 32px #86efac);"/>
              </g>
              <text x="140" y="338" fill="#86efac" font-family="NotoSans,monospace" font-size="30" font-weight="800">CAM-00 · LIVE</text>
              <circle id="rec3" cx="852" cy="326" r="12" fill="#ef4444"/><text x="876" y="338" fill="#f87171" font-family="NotoSans,monospace" font-size="28" font-weight="900">REC</text>
              <text x="140" y="948" fill="#86efac" font-family="NotoSans,monospace" font-size="28" font-weight="700">02:13:04 AM</text>
            </g>
            <!-- Aarav leaning in foreground shocked -->
            <g transform="translate(540,1210) scale(1.02)">
              {svg_aarav("aarav-s3", show_legs=False, terrified=True)}
            </g>
            <g id="s3-dust">{dust_dots}</g>
          </svg>
          <div class="scanlines"></div>
        </div>

        <!-- SCENE 4: ट्रेन का आगमन (Blackout -> NO TRACK -> Ghost Train Headlights & Smoke!) -->
        <div class="scene" id="sc-4" style="background: linear-gradient(180deg,#04060a 0%,#0b121b 60%,#05070b 100%);">
          <svg class="stage-svg" viewBox="0 0 1080 1920">
            <!-- Empty fog ground (ZERO railway tracks!) -->
            <rect x="0" y="1200" width="1080" height="720" fill="#090d12"/>
            <!-- Sign: NO TRACK -->
            <rect x="740" y="1060" width="16" height="190" fill="#1e293b"/>
            <rect x="650" y="980" width="210" height="84" rx="8" fill="#3b0f0f" stroke="#ef4444" stroke-width="5"/>
            <text x="755" y="1034" text-anchor="middle" fill="#fecaca" font-family="NotoSans,sans-serif" font-size="26" font-weight="900">NO TRACK</text>
            <!-- Colossal Approaching Ghost Train emerging from mist! -->
            <g transform="translate(540,940)">
              <g id="s4-train">
                <!-- Rising steam/smoke clouds -->
                <circle cx="-120" cy="-340" r="140" fill="#334155" opacity="0.35"/>
                <circle cx="80" cy="-390" r="165" fill="#475569" opacity="0.3"/>
                <!-- Engine body -->
                <rect x="-250" y="-260" width="500" height="520" rx="44" fill="#141920" stroke="#090a0e" stroke-width="14"/>
                <rect x="-190" y="-200" width="380" height="140" rx="14" fill="#1c2733" stroke="#090a0e" stroke-width="8"/>
                <!-- Blinding volumetric headlights -->
                <polygon points="-130,60 -520,760 -40,760" fill="rgba(224,242,254,0.22)"/>
                <polygon points="130,60 40,760 520,760" fill="rgba(224,242,254,0.22)"/>
                <circle cx="-130" cy="60" r="46" fill="#f0f9ff" style="filter: drop-shadow(0 0 60px #bae6fd);"/>
                <circle cx="130" cy="60" r="46" fill="#f0f9ff" style="filter: drop-shadow(0 0 60px #bae6fd);"/>
                <!-- Front number plate: 0 -->
                <rect x="-86" y="140" width="172" height="72" rx="10" fill="#090a0e" stroke="#ef4444" stroke-width="6"/>
                <text x="0" y="192" text-anchor="middle" fill="#ef4444" font-family="NotoSans,monospace" font-size="48" font-weight="900">0</text>
              </g>
            </g>
            <!-- Aarav stepping back frightened -->
            <g transform="translate(300,1240) scale(0.92)">
              {svg_aarav("aarav-s4", show_legs=True, terrified=True)}
            </g>
          </svg>
          <div class="fog" id="s4-fog" style="bottom: 340px;"></div>
        </div>

        <!-- SCENE 5: खिड़की के पीछे (Motionless Unblinking Passengers -> Unknown Passenger Turns!) -->
        <div class="scene" id="sc-5" style="background: #070b0f;">
          <svg class="stage-svg" viewBox="0 0 1080 1920">
            <!-- Train Coach Exterior -->
            <rect x="0" y="180" width="1080" height="860" fill="#181f24" stroke="#090a0e" stroke-width="10"/>
            <rect x="0" y="960" width="1080" height="36" fill="#ef4444" opacity="0.55"/>
            <!-- 3 Eerie Pale-Green Coach Windows -->
            <g>
              <rect x="44" y="340" width="280" height="480" rx="18" fill="#162e29" stroke="#090a0e" stroke-width="10"/>
              <rect x="400" y="340" width="280" height="480" rx="18" fill="#1a3b34" stroke="#090a0e" stroke-width="10"/>
              <rect x="756" y="340" width="280" height="480" rx="18" fill="#162e29" stroke="#090a0e" stroke-width="10"/>
            </g>
            <!-- Left & Right motionless unblinking passengers -->
            <g transform="translate(184,650) scale(0.82)">{svg_passenger("pass-l")}</g>
            <g transform="translate(896,650) scale(0.82)">{svg_passenger("pass-r")}</g>
            <!-- Center UNKNOWN PASSENGER (turns & whispers!) -->
            <g transform="translate(540,650) scale(0.95)">{svg_passenger("pass-main", focal=True)}</g>
            <!-- Foreground shocked Aarav reaction -->
            <g transform="translate(540,1320) scale(1.12)">
              {svg_aarav("aarav-s5", show_legs=False, terrified=True)}
            </g>
          </svg>
        </div>

        <!-- SCENE 6: स्टेशन मास्टर का सच (Floating Feet Reveal in Dark Corridor!) -->
        <div class="scene" id="sc-6" style="background: #0b0e12;">
          <svg class="stage-svg" viewBox="0 0 1080 1920">
            <!-- Dark Industrial Corridor Perspective -->
            <polygon points="0,0 1080,0 880,320 200,320" fill="#0f1419" stroke="#090a0e" stroke-width="6"/>
            <polygon points="0,0 200,320 200,1380 0,1920" fill="#151d24" stroke="#090a0e" stroke-width="6"/>
            <polygon points="1080,0 880,320 880,1380 1080,1920" fill="#151d24" stroke="#090a0e" stroke-width="6"/>
            <polygon points="200,1380 880,1380 1080,1920 0,1920" fill="#0f1418" stroke="#090a0e" stroke-width="6"/>
            <!-- Flickering overhead tube -->
            <rect id="s6-tube" x="340" y="150" width="400" height="22" rx="10" fill="#e2e8f0" style="filter: drop-shadow(0 0 28px rgba(226,232,240,0.85));"/>
            <!-- Ghostly detached shadow on floor far below Station Master's feet -->
            <ellipse id="s6-shadow" cx="690" cy="1475" rx="135" ry="26" fill="#020305" opacity="0.88"/>
            <!-- FLOATING STATION MASTER (feet suspended 130px above floor!) -->
            <g transform="translate(690,890) scale(1.06)">
              {svg_station_master("sm-s6", show_legs=True, floating=True)}
            </g>
            <!-- Subtle eerie light pool drawing eye to floating gap during reveal -->
            <ellipse id="s6-gap-glow" cx="690" cy="1410" rx="165" ry="44" fill="rgba(220,38,38,0.22)" style="filter: blur(18px);" opacity="0"/>
            <!-- Aarav stepping back in foreground left -->
            <g transform="translate(260,1190) scale(0.96)">
              {svg_aarav("aarav-s6", show_legs=True, terrified=True)}
            </g>
          </svg>
        </div>

        <!-- SCENE 7: असली रहस्य (Old Newspaper with Aarav's Photo from 20 Years Ago!) -->
        <div class="scene" id="sc-7" style="background: radial-gradient(circle at 50% 45%,#1d1b16 0%,#0b0a08 100%);">
          <svg class="stage-svg" viewBox="0 0 1080 1920">
            <!-- Yellowed Old Newspaper -->
            <g id="s7-paper" transform="translate(540,760) rotate(-3)">
              <rect x="-390" y="-470" width="780" height="940" rx="10" fill="#dcd1b4" stroke="#090a0e" stroke-width="10"/>
              <line x1="-350" y1="-345" x2="350" y2="-345" stroke="#2c2419" stroke-width="8"/>
              <text x="0" y="-380" text-anchor="middle" fill="#1c1610" font-size="48" font-weight="900">दैनिक रेल समाचार</text>
              <text x="0" y="-305" text-anchor="middle" fill="#7f1d1d" font-size="30" font-weight="900">20 वर्ष पूर्व · भयानक रेल हादसा</text>
              <!-- 3 Deceased Employee Photos — Center/Right is AARAV! -->
              <rect x="-330" y="-230" width="190" height="250" fill="#8b8373" stroke="#1c1610" stroke-width="6"/>
              <circle cx="-235" cy="-120" r="52" fill="#5b554b"/>
              <rect x="-295" y="-50" width="120" height="70" fill="#464139"/>

              <rect x="-95" y="-230" width="210" height="270" fill="#c7bfb0" stroke="#7f1d1d" stroke-width="8"/>
              <!-- EXACT AARAV PORTRAIT INSIDE DECEASED PHOTO -->
              <g transform="translate(10,-90) scale(0.76)" style="filter: grayscale(88%) sepia(28%) contrast(1.1);">
                <rect x="-60" y="42" width="120" height="100" rx="12" fill="#1e3a5f" stroke="#090a0e" stroke-width="7"/>
                <circle cx="0" cy="-64" r="90" fill="#d9b79c" stroke="#090a0e" stroke-width="8"/>
                <path d="M-94 -64 A94 94 0 0 1 94 -64 L66 -90 L40 -68 L14 -94 L-14 -68 L-44 -90 L-70 -68 Z" fill="#111318"/>
                <circle cx="-32" cy="-58" r="18" fill="#f8fafc" stroke="#090a0e" stroke-width="5"/>
                <circle cx="32" cy="-58" r="18" fill="#f8fafc" stroke="#090a0e" stroke-width="5"/>
                <circle cx="-32" cy="-58" r="6" fill="#090a0e"/><circle cx="32" cy="-58" r="6" fill="#090a0e"/>
              </g>
              <rect x="-95" y="4" width="210" height="36" fill="#7f1d1d"/>
              <text x="10" y="30" text-anchor="middle" fill="#fef2f2" font-size="22" font-weight="900">मृतक: आरव</text>

              <rect x="150" y="-230" width="180" height="250" fill="#8b8373" stroke="#1c1610" stroke-width="6"/>
              <circle cx="240" cy="-120" r="50" fill="#5b554b"/>
              <rect x="180" y="-50" width="120" height="70" fill="#464139"/>

              <!-- Fake ruled article lines -->
              <g fill="#4a4033" opacity="0.7">
                <rect x="-330" y="100" width="660" height="16" rx="4"/>
                <rect x="-330" y="138" width="620" height="16" rx="4"/>
                <rect x="-330" y="176" width="650" height="16" rx="4"/>
                <rect x="-330" y="214" width="540" height="16" rx="4"/>
                <rect x="-330" y="274" width="660" height="16" rx="4"/>
                <rect x="-330" y="312" width="590" height="16" rx="4"/>
              </g>
            </g>
            <!-- Aarav shocked reaction rising during "नहीं... ये मैं नहीं हो सकता..." -->
            <g id="s7-aarav-pop" transform="translate(540,1360) scale(1.18)" opacity="0">
              {svg_aarav("aarav-s7", show_legs=False, terrified=True)}
            </g>
          </svg>
        </div>

        <!-- SCENE 8: अंतिम ट्विस्ट (Next Morning Empty Room -> CCTV Aarav + Station Master!) -->
        <div class="scene" id="sc-8" style="background: linear-gradient(180deg,#1c2630 0%,#0f161e 100%);">
          <svg class="stage-svg" viewBox="0 0 1080 1920">
            <!-- Pale Morning Control Room -->
            <polygon points="0,0 480,0 1080,1450 260,1450" fill="rgba(186,230,253,0.08)"/>
            <rect x="330" y="112" width="420" height="92" rx="14" fill="#0c1218" stroke="#475569" stroke-width="5"/>
            <text x="540" y="176" text-anchor="middle" fill="#bae6fd" font-family="NotoSans,monospace" font-size="52" font-weight="900" letter-spacing="6">06:15 AM</text>
            <!-- Empty Swivel Chair -->
            <g id="s8-empty-chair" transform="translate(540,1150)">
              <rect x="-82" y="-120" width="164" height="190" rx="22" fill="#2a3038" stroke="#090a0e" stroke-width="8"/>
              <rect x="-92" y="64" width="184" height="40" rx="14" fill="#1f242b" stroke="#090a0e" stroke-width="7"/>
              <rect x="-14" y="104" width="28" height="120" fill="#11151b"/>
            </g>
            <!-- Big Running Green CCTV Monitor (Zooms in for final reveal!) -->
            <g id="s8-cctv-box">
              <rect x="86" y="290" width="908" height="760" rx="26" fill="#1c2630" stroke="#090a0e" stroke-width="10"/>
              <rect x="116" y="320" width="848" height="700" rx="18" fill="#112f25"/>
              <text x="150" y="378" fill="#86efac" font-family="NotoSans,monospace" font-size="30" font-weight="800">CAM-01 · CONTROL ROOM</text>
              <circle id="rec8" cx="842" cy="366" r="12" fill="#ef4444"/><text x="866" y="378" fill="#f87171" font-family="NotoSans,monospace" font-size="28" font-weight="900">REC</text>
              <!-- INSIDE CCTV: Aarav sitting + SAME Station Master right behind him! -->
              <g id="s8-cctv-inside" opacity="0">
                <g transform="translate(650,650) scale(0.82)" style="filter: grayscale(65%) brightness(0.84);">
                  {svg_station_master("sm-s8", show_legs=False)}
                </g>
                <g transform="translate(460,720) scale(0.86)" style="filter: grayscale(65%) brightness(0.90);">
                  {svg_aarav("aarav-s8", show_legs=False)}
                </g>
                <!-- Authentic CCTV green phosphor wash -->
                <rect x="116" y="320" width="848" height="700" rx="18" fill="#14532d" opacity="0.34" style="pointer-events:none;"/>
              </g>
            </g>
          </svg>
          <div class="scanlines"></div>
        </div>

        <!-- FINAL BLACK TITLE + BEYONDPIXELS GLITCH LOGO -->
        <div id="end-card">
          <div id="end-q">क्या अगली ट्रेन<br/><span>तुम्हारे लिए है?</span></div>
          <div id="brand-logo">
            <div id="brand-name">BEYONDPIXELS</div>
            <div id="brand-sub">HORROR ORIGINALS</div>
          </div>
        </div>
      </div>

      <div id="vignette"></div>
      <div id="flicker"></div>
      <div id="glitch"></div>
      <div id="blackout"></div>
      <div id="subtitles">{subs_html}</div>
    </div>

    <script>
      window.__timelines = window.__timelines || {{}};
      const S = {scenes_json};
      const SUBS = {subs_json};
      const LIP = {lip_json};
      const DUR = {dur};
      const tl = gsap.timeline({{ paused: true }});

      function showScene(sel, tIn, tOut, fi = 0.35, fo = 0.30) {{
        tl.to(sel, {{ opacity: 1, duration: fi, ease: "power2.out" }}, tIn);
        if (tOut !== null) tl.to(sel, {{ opacity: 0, duration: fo, ease: "power2.in" }}, tOut);
      }}

      // Natural blinking helper for a character prefix
      function addBlinks(pref, tStart, tEnd, interval = 3.2) {{
        for (let t = tStart + 1.1; t < tEnd - 0.3; t += interval) {{
          tl.to(`#${{pref}}-lidL, #${{pref}}-lidR`, {{ attr: {{ height: 52 }}, duration: 0.06 }}, t);
          tl.to(`#${{pref}}-lidL, #${{pref}}-lidR`, {{ attr: {{ height: 0 }}, duration: 0.08 }}, t + 0.08);
        }}
      }}

      // Subtle breathing heave on torso
      function addBreathing(pref, tStart, tEnd, amp = 5) {{
        const cycles = Math.max(1, Math.floor((tEnd - tStart) / 1.4));
        tl.to(`#${{pref}}-body`, {{ y: -amp, duration: 0.7, repeat: cycles * 2, yoyo: true, ease: "sine.inOut" }}, tStart);
      }}

      // Apply exact 30fps audio-RMS lip-sync viseme switches deterministically
      LIP.forEach(([t, pref, v]) => {{
        for (let m = 0; m <= 3; m++) {{
          tl.set(`#${{pref}}-m${{m}}`, {{ opacity: m === v ? 1 : 0 }}, t);
        }}
      }});

      // SCENE 1: Midnight station walk cycle + scanning eyes + drifting fog + rain
      tl.set("#sc-1", {{ opacity: 1 }}, 0);
      tl.fromTo("#s1-title", {{ opacity: 0, y: 18 }}, {{ opacity: 1, y: 0, duration: 0.65, ease: "power2.out" }}, 0.35);
      tl.to("#s1-title", {{ opacity: 0, duration: 0.5 }}, 3.5);
      tl.fromTo("#s1-fog1", {{ x: -120 }}, {{ x: 160, duration: S.s2_start, ease: "none" }}, 0);
      tl.fromTo("#s1-fog2", {{ x: 120 }}, {{ x: -140, duration: S.s2_start, ease: "none" }}, 0);
      tl.fromTo("#s1-rain", {{ y: -120, x: 40 }}, {{ y: 160, x: -40, duration: 1.0, repeat: Math.ceil(S.s2_start), ease: "none" }}, 0);
      // Parallax drift
      tl.to("#s1-bg", {{ x: -32, duration: S.s2_start, ease: "none" }}, 0);
      // Aarav natural walk cycle across platform!
      tl.to("#aarav-s1", {{ x: 340, duration: 6.5, ease: "power1.inOut" }}, 0.2);
      const steps1 = 9;
      for (let i = 0; i < steps1; i++) {{
        const st = 0.2 + i * 0.68;
        const a = i % 2 === 0 ? 18 : -18;
        tl.to("#aarav-s1-legL", {{ rotation: a, svgOrigin: "-26 210", duration: 0.34, ease: "sine.inOut" }}, st);
        tl.to("#aarav-s1-legR", {{ rotation: -a, svgOrigin: "26 210", duration: 0.34, ease: "sine.inOut" }}, st);
        tl.to("#aarav-s1-armL", {{ rotation: -a * 0.7, svgOrigin: "-75 56", duration: 0.34, ease: "sine.inOut" }}, st);
        tl.to("#aarav-s1-armR", {{ rotation: a * 0.7, svgOrigin: "75 56", duration: 0.34, ease: "sine.inOut" }}, st);
      }}
      // Stop & scan eyes left/right
      tl.to("#aarav-s1-pupL, #aarav-s1-pupR", {{ x: 6, duration: 0.6 }}, 6.4);
      tl.to("#aarav-s1-pupL, #aarav-s1-pupR", {{ x: -6, duration: 0.7 }}, 7.6);
      tl.to("#aarav-s1-pupL, #aarav-s1-pupR", {{ x: 0, duration: 0.4 }}, 8.8);
      // Flickering railway lamp & signal swap
      tl.to("#s1-lamp1", {{ opacity: 0.35, duration: 0.08, repeat: 5, yoyo: true }}, 3.2);
      tl.to("#sig-red", {{ opacity: 0.25, duration: 0.2 }}, 5.0);
      tl.to("#sig-grn", {{ opacity: 1.0, duration: 0.2 }}, 5.0);
      addBlinks("aarav-s1", 0, S.s2_start, 2.8);
      addBreathing("aarav-s1", 0, S.s2_start, 4);
      tl.to("#sc-1", {{ opacity: 0, duration: 0.35 }}, S.s2_start - 0.1);

      // SCENE 2: Office ceiling fan + ticking clock + SM & Aarav dialogue
      showScene("#sc-2", S.s2_start, S.s3_start, 0.35, 0.30);
      tl.to("#s2-fan", {{ rotation: 1080, svgOrigin: "0 0", duration: S.s3_start - S.s2_start, ease: "none" }}, S.s2_start);
      for (let ti = 0; ti < Math.ceil((S.s3_start - S.s2_start) / 0.92); ti++) {{
        tl.to("#s2-sec-hand", {{ rotation: ti * 12, svgOrigin: "0 0", duration: 0.08 }}, S.s2_start + ti * 0.92);
      }}
      // Camera slowly pushes toward Station Master during warning
      tl.fromTo("#sc-2 svg", {{ scale: 1.0, x: 0 }}, {{ scale: 1.12, x: -45, duration: S.s3_start - S.s2_start, ease: "power1.inOut" }}, S.s2_start);
      addBlinks("sm-s2", S.s2_start, S.s3_start, 3.6);
      addBlinks("aarav-s2", S.s2_start, S.s3_start, 2.5);
      addBreathing("sm-s2", S.s2_start, S.s3_start, 3);
      addBreathing("aarav-s2", S.s2_start, S.s3_start, 4);

      // SCENE 3: 02:13 AM CCTV monitor flickers on + train headlights
      showScene("#sc-3", S.s3_start, S.s4_start, 0.25, 0.25);
      tl.to("#s3-crt-on", {{ opacity: 1, duration: 0.08 }}, S.s3_monitor_on);
      tl.to("#s3-crt-on", {{ opacity: 0.2, duration: 0.05 }}, S.s3_monitor_on + 0.10);
      tl.to("#s3-crt-on", {{ opacity: 1, duration: 0.06 }}, S.s3_monitor_on + 0.18);
      tl.to("#glitch", {{ opacity: 0.85, duration: 0.06 }}, S.s3_monitor_on);
      tl.to("#glitch", {{ opacity: 0, duration: 0.14 }}, S.s3_monitor_on + 0.06);
      tl.fromTo("#s3-train-in-cam", {{ scale: 0.55, svgOrigin: "540 640" }}, {{ scale: 1.25, svgOrigin: "540 640", duration: S.s4_start - S.s3_monitor_on, ease: "power1.in" }}, S.s3_monitor_on);
      tl.to("#aarav-s3", {{ y: -26, duration: 2.2, ease: "power1.out" }}, S.s3_monitor_on + 0.4);
      tl.to("#s3-leds circle", {{ opacity: 0.25, duration: 0.35, stagger: 0.09, repeat: 12, yoyo: true }}, S.s3_start);
      addBlinks("aarav-s3", S.s3_start, S.s4_start, 2.4);
      addBreathing("aarav-s3", S.s3_start, S.s4_start, 5);

      // SCENE 4: Blackout -> Ghost train emerges from fog on NO TRACKS!
      showScene("#sc-4", S.s4_start, S.s5_start, 0.12, 0.25);
      tl.to("#flicker", {{ opacity: 0.85, duration: 0.08 }}, S.s4_blackout);
      tl.to("#flicker", {{ opacity: 0.0, duration: 0.28 }}, S.s4_blackout + 0.12);
      tl.fromTo("#s4-train", {{ scale: 0.30, y: 0, svgOrigin: "0 0" }}, {{ scale: 1.15, y: 30, svgOrigin: "0 0", duration: S.s5_start - S.s4_start, ease: "power2.in" }}, S.s4_blackout);
      tl.fromTo("#s4-fog", {{ x: -160 }}, {{ x: 160, duration: S.s5_start - S.s4_start, ease: "none" }}, S.s4_start);
      tl.to("#aarav-s4", {{ x: -46, duration: 1.8, ease: "power1.out" }}, S.s4_blackout + 1.0);
      addBlinks("aarav-s4", S.s4_start, S.s5_start, 2.0);
      addBreathing("aarav-s4", S.s4_start, S.s5_start, 6);

      // SCENE 5: Coach windows -> motionless passengers (ZERO blink!) -> Unknown Passenger turns!
      showScene("#sc-5", S.s5_start, S.s6_start, 0.25, 0.25);
      tl.fromTo("#pass-main-head", {{ rotation: -12, svgOrigin: "0 10" }}, {{ rotation: 0, svgOrigin: "0 10", duration: 1.1, ease: "power2.out" }}, S.s5_turn);
      tl.fromTo("#sc-5 svg", {{ scale: 1.0 }}, {{ scale: 1.14, y: 40, duration: S.s6_start - S.s5_start, ease: "power1.inOut" }}, S.s5_start);
      addBlinks("aarav-s5", S.s5_start, S.s6_start, 1.9);
      addBreathing("aarav-s5", S.s5_start, S.s6_start, 6);

      // SCENE 6: Station Master floats above floor in dark corridor!
      showScene("#sc-6", S.s6_start, S.s7_start, 0.25, 0.25);
      tl.to("#s6-tube", {{ opacity: 0.22, duration: 0.06, repeat: 6, yoyo: true }}, S.s6_start + 0.3);
      tl.fromTo("#sm-s6", {{ opacity: 0.15, y: 0 }}, {{ opacity: 1.0, y: -14, duration: 0.9, ease: "power2.out" }}, S.s6_start + 0.1);
      tl.to("#sm-s6", {{ y: 10, duration: 1.6, repeat: 3, yoyo: true, ease: "sine.inOut" }}, S.s6_start + 1.0);
      // Camera tracks slightly down + glowing indicator reveals FLOATING FEET!
      tl.to("#sc-6 svg", {{ scale: 1.18, y: -120, x: -75, duration: 0.95, ease: "power2.inOut" }}, S.s6_feet_reveal);
      tl.to("#s6-gap-glow", {{ opacity: 1, duration: 0.3 }}, S.s6_feet_reveal + 0.45);
      tl.to("#aarav-s6", {{ x: -42, duration: 0.9, ease: "power1.out" }}, S.s6_feet_reveal);
      addBlinks("aarav-s6", S.s6_start, S.s7_start, 2.1);

      // SCENE 7: Old newspaper fluttering -> Zoom into Aarav's photo -> Trembling Aarav
      showScene("#sc-7", S.s7_start, S.s8_start, 0.30, 0.30);
      tl.to("#s7-paper", {{ rotation: 0, duration: 1.2, repeat: 3, yoyo: true, ease: "sine.inOut" }}, S.s7_start);
      tl.to("#s7-paper", {{ scale: 2.05, y: 110, x: -20, duration: 2.2, ease: "power2.inOut" }}, S.s7_photo);
      tl.to("#s7-aarav-pop", {{ opacity: 1, duration: 0.35 }}, S.s7_photo + 2.4);
      tl.to("#s7-aarav-pop", {{ x: 6, duration: 0.06, repeat: 24, yoyo: true }}, S.s7_photo + 2.4);
      addBlinks("aarav-s7", S.s7_photo + 2.4, S.s8_start, 1.4);

      // SCENE 8: Next Morning Empty Room -> CCTV Aarav + Station Master -> Glitch -> Horn -> BLACK -> BEYONDPIXELS!
      showScene("#sc-8", S.s8_start, S.s8_horn, 0.35, 0.05);
      tl.to("#s8-cctv-inside", {{ opacity: 1, duration: 0.14 }}, S.s8_cctv);
      tl.to("#glitch", {{ opacity: 0.9, duration: 0.06 }}, S.s8_cctv);
      tl.to("#glitch", {{ opacity: 0, duration: 0.14 }}, S.s8_cctv + 0.06);
      tl.to("#s8-cctv-box", {{ scale: 1.18, y: 80, svgOrigin: "540 670", duration: S.s8_horn - S.s8_cctv, ease: "power1.in" }}, S.s8_cctv);
      tl.to("#glitch", {{ opacity: 0.85, duration: 0.05 }}, S.s8_silence + 0.25);
      tl.to("#glitch", {{ opacity: 0, duration: 0.1 }}, S.s8_silence + 0.30);

      // Blinking REC dots
      ["#rec3", "#rec8"].forEach((d) => {{
        tl.to(d, {{ opacity: 0.15, duration: 0.45, repeat: Math.ceil(DUR / 0.9), yoyo: true, ease: "steps(1)" }}, 0);
      }});

      // Instant HARD CUT TO BLACK on loud horn -> End Question -> BEYONDPIXELS glitch logo!
      tl.to("#blackout", {{ opacity: 1, duration: 0.03 }}, S.s8_black);
      tl.to("#subtitles", {{ opacity: 0, duration: 0.04 }}, S.s8_black);
      tl.to("#end-card", {{ opacity: 1, duration: 0.03 }}, S.s8_title);
      tl.to("#blackout", {{ opacity: 0, duration: 0.03 }}, S.s8_title);
      tl.fromTo("#end-q", {{ opacity: 0, scale: 1.12 }}, {{ opacity: 1, scale: 1.0, duration: 0.35, ease: "power3.out" }}, S.s8_title);
      tl.to("#end-q", {{ opacity: 0, duration: 0.25 }}, S.s8_logo - 0.15);
      tl.fromTo("#brand-logo", {{ opacity: 0, scale: 0.94 }}, {{ opacity: 1, scale: 1.0, duration: 0.28, ease: "power2.out" }}, S.s8_logo);
      tl.to("#brand-name", {{ x: -8, duration: 0.05, repeat: 3, yoyo: true }}, S.s8_logo + 0.18);
      tl.to("#brand-logo", {{ opacity: 0, duration: 0.5 }}, DUR - 0.5);

      // Synced <=2-line Hindi Subtitles
      SUBS.forEach((c, idx) => {{
        const sel = `#sub-${{idx}}`;
        tl.fromTo(sel, {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.14, ease: "power2.out" }}, Math.max(0, c.start - 0.04));
        tl.to(sel, {{ opacity: 0, y: -6, duration: 0.14, ease: "power2.in" }}, c.end + 0.06);
      }});

      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
"""


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--skip-render", action="store_true")
    args = p.parse_args()

    tl_data = json.loads((PROJ_DIR / "timeline.json").read_text(encoding="utf-8"))
    lipsync = json.loads((PROJ_DIR / "lipsync.json").read_text(encoding="utf-8"))

    (PROJ_DIR / "hyperframes.json").write_text(json.dumps({
        "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
        "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"},
    }, indent=2), encoding="utf-8")
    (PROJ_DIR / "meta.json").write_text(json.dumps({
        "id": "platform-zero",
        "name": "BEYONDPIXELS — प्लेटफॉर्म नंबर 0",
    }, indent=2, ensure_ascii=False), encoding="utf-8")
    (PROJ_DIR / "package.json").write_text(json.dumps({
        "name": "platform-zero",
        "private": True,
        "type": "module",
        "scripts": {
            "dev": "hyperframes preview",
            "check": "hyperframes check",
            "render": "hyperframes render --fps 30 -o out.mp4",
        },
    }, indent=2), encoding="utf-8")

    (PROJ_DIR / "index.html").write_text(build_html(tl_data, lipsync), encoding="utf-8")
    run(["hyperframes", "lint", "."], cwd=PROJ_DIR)

    if not args.skip_render:
        run(["hyperframes", "render", "--fps", "30", "-o", str(PROJ_DIR / "out.mp4"), "."], cwd=PROJ_DIR)
        print(f"DONE! Rendered: {PROJ_DIR / 'out.mp4'}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
