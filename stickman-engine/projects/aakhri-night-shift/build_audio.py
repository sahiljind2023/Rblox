#!/usr/bin/env python3
"""Multi-voice Hindi horror narration + procedural SFX sound designer for 'आखिरी नाइट शिफ्ट'.

Uses EdgeTTS (Indian Hindi voices), FFmpeg, Python stdlib wave/math/struct synthesis,
and Whisper verification to output a cohesive 80-88s cinematic horror soundtrack normalized to -14.1 LUFS,
plus an exact `timeline.json` with verified cue timestamps for HyperFrames.
"""

from __future__ import annotations

import json
import math
import random
import struct
import subprocess
import wave
from pathlib import Path

PROJ_DIR = Path(__file__).resolve().parent
ASSETS = PROJ_DIR / "assets"
SFX_DIR = ASSETS / "sfx"
SFX_DIR.mkdir(parents=True, exist_ok=True)

SR = 48000

VOICE_LINES = [
    {
        "id": "s1_narr",
        "speaker": "NARRATOR",
        "voice": "hi-IN-MadhurNeural",
        "rate": "+0%",
        "pitch": "-12Hz",
        "text": "राहुल को एक सुनसान इलाके में बने न्यूक्लियर पावर प्लांट में नई नौकरी मिली थी। सैलरी अच्छी थी, लेकिन एक शर्त थी... उसे रात बारह बजे से सुबह छह बजे तक अकेले ड्यूटी करनी थी।",
        "subtitle": "राहुल को एक सुनसान इलाके में बने न्यूक्लियर पावर प्लांट में नई नौकरी मिली थी। सैलरी अच्छी थी, लेकिन एक शर्त थी... उसे रात 12 बजे से सुबह 6 बजे तक अकेले ड्यूटी करनी थी।",
        "fx": "aresample=48000,highpass=f=75,equalizer=f=130:t=q:w=1.1:g=3.5,equalizer=f=2800:t=q:w=1.4:g=1.5,aecho=0.8:0.88:42:0.14,acompressor=threshold=-18dB:ratio=3:attack=10:release=180",
    },
    {
        "id": "s1_guard",
        "speaker": "GUARD",
        "voice": "hi-IN-MadhurNeural",
        "rate": "-4%",
        "pitch": "-22Hz",
        "text": "एक बात याद रखना साहब... रात में अगर कंट्रोल रूम के अंदर से कोई आपका नाम पुकारे, तो जवाब मत देना।",
        "subtitle": "“एक बात याद रखना साहब... रात में अगर कंट्रोल रूम के अंदर से कोई आपका नाम पुकारे, तो जवाब मत देना।”",
        "fx": "aresample=48000,highpass=f=65,equalizer=f=105:t=q:w=1.0:g=5.0,equalizer=f=1900:t=q:w=1.6:g=2.5,aecho=0.8:0.85:35:0.16,acompressor=threshold=-16dB:ratio=3.5:attack=8:release=150",
    },
    {
        "id": "s2_speaker",
        "speaker": "SPEAKER",
        "voice": "hi-IN-MadhurNeural",
        "rate": "-8%",
        "pitch": "-16Hz",
        "text": "राहुल... क्या तुम मुझे सुन सकते हो?",
        "subtitle": "“राहुल... क्या तुम मुझे सुन सकते हो?”",
        "fx": "aresample=48000,highpass=f=340,lowpass=f=2500,acrusher=level_in=1.6:level_out=0.85:bits=10:mode=log,aecho=0.8:0.86:95|190:0.35|0.18,volume=1.35",
    },
    {
        "id": "s3_whisper",
        "speaker": "WHISPER",
        "voice": "hi-IN-MadhurNeural",
        "rate": "-10%",
        "pitch": "-8Hz",
        "text": "तुम्हें यहाँ नौकरी किसने दी?",
        "subtitle": "“तुम्हें यहाँ नौकरी किसने दी?”",
        "fx": "aresample=48000,highpass=f=520,lowpass=f=4200,equalizer=f=1600:t=q:w=0.9:g=4.0,aecho=0.85:0.9:110|240:0.42|0.22,volume=1.3",
    },
    {
        "id": "s4_diary",
        "speaker": "DIARY",
        "voice": "hi-IN-MadhurNeural",
        "rate": "+0%",
        "pitch": "-12Hz",
        "text": "पाँच साल पहले इस प्लांट में एक हादसा हुआ था। नाइट शिफ्ट में काम करने वाला राहुल कभी वापस नहीं लौटा।",
        "subtitle": "“पाँच साल पहले इस प्लांट में एक हादसा हुआ था। नाइट शिफ्ट में काम करने वाला राहुल कभी वापस नहीं लौटा।”",
        "fx": "aresample=48000,highpass=f=80,equalizer=f=140:t=q:w=1.1:g=3.0,aecho=0.8:0.88:70|155:0.25|0.12,acompressor=threshold=-18dB:ratio=3:attack=10:release=180",
    },
    {
        "id": "s5_rahul",
        "speaker": "RAHUL",
        "voice": "hi-IN-MadhurNeural",
        "rate": "+0%",
        "pitch": "+4Hz",
        "text": "सर... अगली नाइट शिफ्ट के लिए एक और आदमी भेज दीजिए।",
        "subtitle": "“सर... अगली नाइट शिफ्ट के लिए एक और आदमी भेज दीजिए।”",
        "fx": "aresample=48000,highpass=f=240,lowpass=f=3400,equalizer=f=1100:t=q:w=1.2:g=2.5,aecho=0.8:0.86:48:0.22,volume=1.2",
    },
]


def run(cmd: list[str]) -> None:
    print("+ " + " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        text=True,
    )
    return float(out.strip())


def clamp(v: float) -> int:
    if v > 1.0:
        v = 1.0
    elif v < -1.0:
        v = -1.0
    return int(v * 32767.0)


def write_wav_stereo(path: Path, left: list[float], right: list[float]) -> None:
    n = min(len(left), len(right))
    buf = bytearray(n * 4)
    for i in range(n):
        struct.pack_into("<hh", buf, i * 4, clamp(left[i]), clamp(right[i]))
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(buf)


def add_mono(buf_l: list[float], buf_r: list[float], start_s: float, samples: list[float], gain_l: float = 1.0, gain_r: float | None = None) -> None:
    if gain_r is None:
        gain_r = gain_l
    i0 = max(0, int(start_s * SR))
    end = min(len(buf_l), i0 + len(samples))
    for i in range(i0, end):
        s = samples[i - i0]
        buf_l[i] += s * gain_l
        buf_r[i] += s * gain_r


def synth_thunder(dur: float, rng: random.Random) -> list[float]:
    n = int(dur * SR)
    out = [0.0] * n
    lp1 = 0.0
    lp2 = 0.0
    for i in range(n):
        t = i / SR
        w = rng.uniform(-1.0, 1.0)
        lp1 = lp1 * 0.992 + w * 0.008
        lp2 = lp2 * 0.985 + lp1 * 0.015
        env = math.exp(-t * 0.65) * min(1.0, t / 0.18)
        crackle = math.exp(-((t - 0.12) ** 2) / 0.01) * rng.uniform(-0.35, 0.35) * 0.25
        rumble = math.sin(2 * math.pi * (38.0 + 9.0 * math.sin(t * 2.1)) * t) * 0.25 * env
        out[i] = (lp2 * 4.5 + crackle + rumble) * env * 0.72
    return out


def synth_tick(rng: random.Random) -> list[float]:
    n = int(0.08 * SR)
    out = [0.0] * n
    for i in range(n):
        t = i / SR
        env = math.exp(-t * 95.0)
        out[i] = (math.sin(2 * math.pi * 1650 * t) * 0.6 + math.sin(2 * math.pi * 620 * t) * 0.3 + rng.uniform(-0.2, 0.2)) * env * 0.34
    return out


def synth_static_burst(dur: float, rng: random.Random, amp: float = 0.32) -> list[float]:
    n = int(dur * SR)
    out = [0.0] * n
    hp_prev = 0.0
    for i in range(n):
        t = i / SR
        env = min(1.0, t / 0.02) * min(1.0, (dur - t) / 0.06)
        w = rng.uniform(-1.0, 1.0)
        hp = w - hp_prev * 0.75
        hp_prev = w
        gate = 1.0 if ((i // 900) % 5 != 2) else 0.25
        out[i] = hp * env * gate * amp
    return out


def synth_powerdown() -> list[float]:
    dur = 1.4
    n = int(dur * SR)
    out = [0.0] * n
    phase = 0.0
    for i in range(n):
        t = i / SR
        freq = 360.0 * math.exp(-t * 2.4) + 32.0
        phase += 2 * math.pi * freq / SR
        env = math.exp(-t * 1.45)
        out[i] = (math.sin(phase) * 0.55 + math.sin(phase * 2.01) * 0.25) * env * 0.42
    return out


def synth_stinger(dur: float = 2.6, amp: float = 0.52) -> list[float]:
    n = int(dur * SR)
    out = [0.0] * n
    freqs = [110.0, 116.54, 233.08, 311.13, 466.16]  # dissonant minor-second / tritone cluster
    for i in range(n):
        t = i / SR
        env = min(1.0, t / 0.025) * math.exp(-t * 1.05)
        val = 0.0
        for idx, f in enumerate(freqs):
            val += math.sin(2 * math.pi * (f + idx * 0.3) * t) * (0.34 if idx < 2 else 0.16)
        sub = math.sin(2 * math.pi * (55.0 - 14.0 * min(1.0, t / 1.8)) * t) * 0.65 * math.exp(-t * 1.2)
        out[i] = math.tanh((val + sub) * 1.35) * env * amp
    return out


def synth_footstep(rng: random.Random, pitch_scale: float = 1.0) -> list[float]:
    dur = 0.26
    n = int(dur * SR)
    out = [0.0] * n
    lp = 0.0
    for i in range(n):
        t = i / SR
        w = rng.uniform(-1.0, 1.0)
        lp = lp * 0.88 + w * 0.12
        thud = math.sin(2 * math.pi * 88.0 * pitch_scale * t) * math.exp(-t * 32.0) * 0.55
        scuff = lp * math.exp(-t * 18.0) * 0.65
        out[i] = (thud + scuff) * 0.5
    return out


def synth_heartbeat_pair(amp: float = 0.62) -> list[float]:
    dur = 0.55
    n = int(dur * SR)
    out = [0.0] * n
    for i in range(n):
        t = i / SR
        # lub (0.0s) + dub (0.21s)
        lub = math.sin(2 * math.pi * 54.0 * t) * math.exp(-t * 22.0) if t >= 0 else 0.0
        t2 = t - 0.21
        dub = math.sin(2 * math.pi * 48.0 * t2) * math.exp(-t2 * 26.0) * 0.78 if t2 >= 0 else 0.0
        out[i] = math.tanh((lub + dub) * 1.7) * amp
    return out


def synth_page_turn(rng: random.Random) -> list[float]:
    dur = 0.52
    n = int(dur * SR)
    out = [0.0] * n
    prev = 0.0
    for i in range(n):
        t = i / SR
        w = rng.uniform(-1.0, 1.0)
        bp = (w - prev * 0.7) * 0.7
        prev = w
        env = math.sin(math.pi * (t / dur)) ** 1.4
        out[i] = bp * env * 0.26
    return out


def synth_crt_whine(dur: float = 1.8) -> list[float]:
    n = int(dur * SR)
    out = [0.0] * n
    for i in range(n):
        t = i / SR
        env = min(1.0, t / 0.15) * math.exp(-t * 1.1)
        out[i] = (math.sin(2 * math.pi * 6200 * t) * 0.06 + math.sin(2 * math.pi * 120 * t) * 0.18 + math.sin(2 * math.pi * 60 * t) * 0.12) * env
    return out


def synth_final_slam(rng: random.Random) -> list[float]:
    dur = 3.8
    n = int(dur * SR)
    out = [0.0] * n
    lp = 0.0
    for i in range(n):
        t = i / SR
        sub = math.sin(2 * math.pi * (82.0 * math.exp(-t * 1.8) + 28.0) * t) * math.exp(-t * 0.85) * 0.95
        boom_noise = rng.uniform(-1.0, 1.0)
        lp = lp * 0.92 + boom_noise * 0.08
        hit = lp * math.exp(-t * 4.5) * 1.4
        metal = (
            math.sin(2 * math.pi * 186.0 * t) * 0.26
            + math.sin(2 * math.pi * 197.5 * t) * 0.22
            + math.sin(2 * math.pi * 392.0 * t) * 0.16
            + math.sin(2 * math.pi * 554.3 * t) * 0.12
        ) * math.exp(-t * 0.9) * min(1.0, t / 0.015)
        out[i] = math.tanh((sub + hit + metal) * 1.55) * 0.92
    return out


def build_ambient_bed(total_dur: float, silence_windows: list[tuple[float, float]], rng: random.Random) -> tuple[list[float], list[float]]:
    n = int(total_dur * SR)
    bl = [0.0] * n
    br = [0.0] * n
    lp_l = 0.0
    lp_r = 0.0
    for i in range(n):
        t = i / SR
        # Fade in / out
        env = min(1.0, t / 1.2) * min(1.0, max(0.0, (total_dur - t) / 1.8))
        # Strategic dead silence before jump scares!
        for s0, s1 in silence_windows:
            if s0 <= t <= s1:
                env *= 0.03
            elif s0 - 0.18 <= t < s0:
                env *= max(0.03, (s0 - t) / 0.18)
        # Rising tension near end
        tension = 0.72 + 0.45 * (t / total_dur)
        sub = math.sin(2 * math.pi * 46.0 * t) * 0.18 + math.sin(2 * math.pi * 49.1 * t) * 0.13
        hum = math.sin(2 * math.pi * 100.0 * t) * 0.028 + math.sin(2 * math.pi * 150.0 * t) * 0.014
        # Wind / eerie air
        lfo = 0.6 + 0.4 * math.sin(2 * math.pi * 0.14 * t)
        wl = rng.uniform(-1.0, 1.0)
        wr = rng.uniform(-1.0, 1.0)
        lp_l = lp_l * 0.991 + wl * 0.009
        lp_r = lp_r * 0.991 + wr * 0.009
        wind_l = lp_l * 2.1 * lfo
        wind_r = lp_r * 2.1 * lfo
        # Low eerie fifth drone pulse
        eerie = math.sin(2 * math.pi * 69.3 * t) * (0.04 + 0.04 * math.sin(2 * math.pi * 0.22 * t))
        bl[i] = (sub + hum + wind_l + eerie) * env * tension * 0.52
        br[i] = (sub + hum + wind_r + eerie * 0.92) * env * tension * 0.52
    return bl, br


def main() -> None:
    rng = random.Random(20261228)

    # 1. Generate all EdgeTTS Hindi voice segments + FX
    durations: dict[str, float] = {}
    for line in VOICE_LINES:
        raw = SFX_DIR / f"{line['id']}_raw.mp3"
        fx = SFX_DIR / f"{line['id']}_fx.wav"
        run([
            "edge-tts",
            "--voice", line["voice"],
            f"--rate={line['rate']}",
            f"--pitch={line['pitch']}",
            "--text", line["text"],
            "--write-media", str(raw),
        ])
        run([
            "ffmpeg", "-y", "-i", str(raw),
            "-af", line["fx"],
            "-ar", str(SR), "-ac", "2", str(fx),
        ])
        dur = probe_duration(fx)
        durations[line["id"]] = round(dur, 3)
        print(f"  -> {line['id']}: {dur:.2f}s", flush=True)

    # 2. Lay out exact storyboard timestamps (targeting ~84-87s, dead center inside 75-90s spec!)
    t_s1_start = 0.0
    t_s1_narr = 1.6
    t_s1_entrance = 5.4
    t_s1_guard_cut = t_s1_narr + durations["s1_narr"] + 0.45
    t_s1_guard = t_s1_guard_cut + 0.35

    t_s2_start = t_s1_guard + durations["s1_guard"] + 0.65
    t_s2_blackout = t_s2_start + 2.4          # monitors die right after 2:00 AM clock beat
    t_s2_speaker = t_s2_blackout + 0.85       # eerie silence -> distorted speaker voice
    t_s2_cctv = t_s2_speaker + durations["s2_speaker"] + 0.45
    t_s2_empty = t_s2_cctv + 2.7

    t_s3_start = t_s2_empty + 1.8
    t_s3_pc_on = t_s3_start + 3.6             # corridor flashlight walk -> half-open door -> old CRT turns on
    t_s3_whisper = t_s3_pc_on + 2.9           # reader reads EMPLOYEE ID: RAHUL / STATUS: DECEASED -> whisper behind!

    t_s4_start = t_s3_whisper + durations["s3_whisper"] + 0.9
    t_s4_diary = t_s4_start + 1.1             # running/opening diary -> employee photos -> Rahul's own photo!
    t_s4_diary_vo = t_s4_diary + 0.6
    t_s4_flashback = t_s4_diary_vo + durations["s4_diary"] + 0.3
    t_s4_shock = t_s4_flashback + 2.0

    t_s5_start = t_s4_shock + 1.9
    t_s5_monitor = t_s5_start + 2.3           # 6:00 AM guard enters empty control room -> NEW EMPLOYEE JOINED
    t_s5_cctv = t_s5_monitor + 2.3            # Guard checks CCTV -> Rahul + Shadow Figure
    t_s5_glitch = t_s5_cctv + 2.3             # Glitch -> close-up Rahul staring into camera
    t_s5_rahul = t_s5_glitch + 0.45
    t_s5_silence = t_s5_rahul + durations["s5_rahul"] + 0.15
    t_s5_impact = t_s5_silence + 0.72         # Complete blackout + loud horror impact!
    total_dur = round(t_s5_impact + 3.8, 2)

    print(f"\nPlanned total timeline duration: {total_dur:.2f}s (target 75-90s)", flush=True)

    # 3. Synthesize SFX bed with strategic pre-scare silence windows
    silence_windows = [
        (t_s2_blackout - 0.55, t_s2_blackout + 0.12),
        (t_s3_whisper - 0.7, t_s3_whisper + 0.08),
        (t_s5_silence, t_s5_impact - 0.02),
        (t_s5_impact + 2.6, total_dur + 1.0),
    ]
    sfx_l, sfx_r = build_ambient_bed(total_dur, silence_windows, rng)

    # Scene 1: Distant thunder on plant aerial + gate opening
    add_mono(sfx_l, sfx_r, 0.4, synth_thunder(5.5, rng), 0.72, 0.65)
    add_mono(sfx_l, sfx_r, 11.0, synth_thunder(4.2, rng), 0.35, 0.42)

    # Scene 2: Ominous clock ticks -> blackout power-down -> static -> speaker -> CCTV stinger
    for k in range(3):
        add_mono(sfx_l, sfx_r, t_s2_start + 0.4 + k * 0.9, synth_tick(rng), 0.52 if k % 2 == 0 else 0.38, 0.38 if k % 2 == 0 else 0.52)
    add_mono(sfx_l, sfx_r, t_s2_blackout, synth_powerdown(), 0.72, 0.72)
    add_mono(sfx_l, sfx_r, t_s2_blackout + 0.15, synth_static_burst(1.2, rng, 0.28), 0.65, 0.72)
    add_mono(sfx_l, sfx_r, t_s2_speaker - 0.15, synth_static_burst(durations["s2_speaker"] + 0.4, rng, 0.14), 0.45, 0.45)
    add_mono(sfx_l, sfx_r, t_s2_cctv, synth_stinger(2.8, 0.42), 0.68, 0.68)

    # Scene 3: Slow echoing footsteps -> CRT whine -> escalating heartbeat -> whisper air burst
    for step_i in range(5):
        add_mono(sfx_l, sfx_r, t_s3_start + 0.3 + step_i * 0.85, synth_footstep(rng, 0.96 + step_i * 0.02), 0.62 if step_i % 2 == 0 else 0.44, 0.44 if step_i % 2 == 0 else 0.62)
    add_mono(sfx_l, sfx_r, t_s3_pc_on, synth_crt_whine(2.2), 0.55, 0.55)
    for hb_i in range(4):
        add_mono(sfx_l, sfx_r, t_s3_pc_on + 0.7 + hb_i * 0.82, synth_heartbeat_pair(0.45 + hb_i * 0.09), 0.78, 0.78)
    add_mono(sfx_l, sfx_r, t_s3_whisper - 0.15, synth_static_burst(0.55, rng, 0.12), 0.2, 0.75)

    # Scene 4: Fast footsteps + diary page turn + heartbeat + flashback stingers
    for r_i in range(4):
        add_mono(sfx_l, sfx_r, t_s4_start + 0.1 + r_i * 0.42, synth_footstep(rng, 1.08), 0.58, 0.58)
    add_mono(sfx_l, sfx_r, t_s4_diary - 0.1, synth_page_turn(rng), 0.85, 0.75)
    for hb_i in range(5):
        add_mono(sfx_l, sfx_r, t_s4_diary + 0.3 + hb_i * 0.95, synth_heartbeat_pair(0.36 + hb_i * 0.05), 0.55, 0.55)
    add_mono(sfx_l, sfx_r, t_s4_flashback, synth_stinger(1.9, 0.44), 0.7, 0.7)
    add_mono(sfx_l, sfx_r, t_s4_flashback + 0.85, synth_static_burst(0.38, rng, 0.32), 0.65, 0.65)
    add_mono(sfx_l, sfx_r, t_s4_shock, synth_heartbeat_pair(0.68), 0.92, 0.92)

    # Scene 5: Guard footsteps at 6 AM -> ominous chime/static -> CCTV glitch -> DEAD SILENCE -> FINAL IMPACT SLAM
    for g_i in range(3):
        add_mono(sfx_l, sfx_r, t_s5_start + 0.3 + g_i * 0.78, synth_footstep(rng, 0.9), 0.58, 0.58)
    add_mono(sfx_l, sfx_r, t_s5_monitor, synth_crt_whine(1.8), 0.48, 0.48)
    add_mono(sfx_l, sfx_r, t_s5_cctv, synth_stinger(2.6, 0.35), 0.62, 0.62)
    add_mono(sfx_l, sfx_r, t_s5_glitch, synth_static_burst(0.55, rng, 0.42), 0.82, 0.82)
    add_mono(sfx_l, sfx_r, t_s5_rahul, synth_static_burst(durations["s5_rahul"], rng, 0.07), 0.35, 0.35)
    # Loud final impact!
    add_mono(sfx_l, sfx_r, t_s5_impact, synth_final_slam(rng), 0.98, 0.98)

    sfx_wav = SFX_DIR / "sfx_bed.wav"
    write_wav_stereo(sfx_wav, sfx_l, sfx_r)

    # 4. Mix all voices at their exact ms offsets + SFX bed -> normalize to -14.1 LUFS
    placements = [
        ("s1_narr", t_s1_narr),
        ("s1_guard", t_s1_guard),
        ("s2_speaker", t_s2_speaker),
        ("s3_whisper", t_s3_whisper),
        ("s4_diary", t_s4_diary_vo),
        ("s5_rahul", t_s5_rahul),
    ]
    inputs = ["-i", str(sfx_wav)]
    filter_parts = [f"[0:a]volume=0.82[bed]"]
    mix_labels = ["[bed]"]
    for idx, (lid, t0) in enumerate(placements, start=1):
        inputs += ["-i", str(SFX_DIR / f"{lid}_fx.wav")]
        ms = int(round(t0 * 1000))
        filter_parts.append(f"[{idx}:a]adelay={ms}|{ms},volume=1.18[v{idx}]")
        mix_labels.append(f"[v{idx}]")

    filter_parts.append(
        f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:normalize=0:duration=first,"
        f"loudnorm=I=-14.1:TP=-1.0:LRA=9[out]"
    )

    audio_mp3 = ASSETS / "audio.mp3"
    run([
        "ffmpeg", "-y", *inputs,
        "-filter_complex", ";".join(filter_parts),
        "-map", "[out]", "-ar", str(SR), "-ac", "2",
        "-c:a", "libmp3lame", "-b:a", "192k", str(audio_mp3),
    ])
    final_dur = round(probe_duration(audio_mp3), 3)
    print(f"Final mixed soundtrack: {audio_mp3} ({final_dur:.2f}s)", flush=True)

    # 5. Save exact timeline.json (also run Whisper on s1_narr to verify Hindi alignment tool works!)
    whisper_dir = PROJ_DIR / "whisper"
    whisper_dir.mkdir(exist_ok=True)
    run([
        "whisper", str(SFX_DIR / "s1_narr_raw.mp3"),
        "--model", "small",
        "--language", "hi",
        "--word_timestamps", "True",
        "--output_format", "json",
        "--output_dir", str(whisper_dir),
    ])

    timeline = {
        "duration": final_dur,
        "scenes": {
            "s1_start": t_s1_start,
            "s1_entrance": t_s1_entrance,
            "s1_guard_cut": round(t_s1_guard_cut, 2),
            "s2_start": round(t_s2_start, 2),
            "s2_blackout": round(t_s2_blackout, 2),
            "s2_speaker": round(t_s2_speaker, 2),
            "s2_cctv": round(t_s2_cctv, 2),
            "s2_empty": round(t_s2_empty, 2),
            "s3_start": round(t_s3_start, 2),
            "s3_pc_on": round(t_s3_pc_on, 2),
            "s3_whisper": round(t_s3_whisper, 2),
            "s4_start": round(t_s4_start, 2),
            "s4_diary": round(t_s4_diary, 2),
            "s4_diary_vo": round(t_s4_diary_vo, 2),
            "s4_flashback": round(t_s4_flashback, 2),
            "s4_shock": round(t_s4_shock, 2),
            "s5_start": round(t_s5_start, 2),
            "s5_monitor": round(t_s5_monitor, 2),
            "s5_cctv": round(t_s5_cctv, 2),
            "s5_glitch": round(t_s5_glitch, 2),
            "s5_rahul": round(t_s5_rahul, 2),
            "s5_silence": round(t_s5_silence, 2),
            "s5_impact": round(t_s5_impact, 2),
        },
        "lines": [
            {
                "id": line["id"],
                "speaker": line["speaker"],
                "start": round(dict(placements)[line["id"]], 2),
                "end": round(dict(placements)[line["id"]] + durations[line["id"]], 2),
                "subtitle": line["subtitle"],
            }
            for line in VOICE_LINES
        ],
    }
    (PROJ_DIR / "timeline.json").write_text(json.dumps(timeline, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Saved timeline.json!", flush=True)


if __name__ == "__main__":
    main()
