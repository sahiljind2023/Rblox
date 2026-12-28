#!/usr/bin/env python3
"""Multi-voice Hindi horror soundtrack + RMS lip-sync generator for BEYONDPIXELS 'प्लेटफॉर्म नंबर 0'.

Casts 4 genuinely distinct voice identities using native Devanagari neural voices + formant shaping:
  1. NARRATOR       -> hi-IN-MadhurNeural (deep mature Hindi storyteller, ~150-165 WPM)
  2. AARAV (24yo)   -> hi-IN-MadhurNeural (formant-shifted younger, nervous, natural pace)
  3. STATION MASTER -> mr-IN-ManoharNeural (different actor! mature, deeper, slightly rough)
  4. UNKNOWN PASS.  -> Dual-layer eerie whisper (Madhur + softly high-passed Swara breath halo)

Outputs:
  - assets/audio.mp3 (normalized -14.1 LUFS, target 90-105s)
  - timeline.json    (exact scene & dialogue timestamps + WPM audit)
  - lipsync.json     (30fps mouth viseme curves 0..3 keyed by dialogue clip id)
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
FPS = 30

# Exact dialogue from user script — word for word, ZERO omissions or inventions!
LINES = [
    # SCENE 1: नई नौकरी
    {
        "id": "s1_narr",
        "scene": 1,
        "speaker": "NARRATOR",
        "text": "रात के बारह बजे, आरव अपनी नई नौकरी के पहले दिन एक छोटे से रेलवे स्टेशन पहुँचा। स्टेशन इतना सुनसान था कि उसे अपनी साँसों की आवाज़ भी सुनाई दे रही थी।",
        "subtitle": "रात के 12 बजे, आरव अपनी नई नौकरी के पहले दिन एक छोटे से रेलवे स्टेशन पहुँचा। स्टेशन इतना सुनसान था कि उसे अपनी साँसों की आवाज़ भी सुनाई दे रही थी।",
    },
    {
        "id": "s1_aarav",
        "scene": 1,
        "speaker": "AARAV",
        "text": "पहली ही नाइट शिफ्ट... पता नहीं कैसी होने वाली है।",
        "subtitle": "“पहली ही नाइट शिफ्ट... पता नहीं कैसी होने वाली है।”",
    },
    # SCENE 2: अजीब चेतावनी
    {
        "id": "s2_sm1",
        "scene": 2,
        "speaker": "STATION_MASTER",
        "text": "एक बात याद रखना बेटा... रात के दो बजे के बाद अगर कोई ट्रेन प्लेटफॉर्म जीरो पर आती दिखे, तो उसके पास मत जाना।",
        "subtitle": "“एक बात याद रखना बेटा... रात के 2 बजे के बाद अगर कोई ट्रेन प्लेटफॉर्म ज़ीरो पर आती दिखे, तो उसके पास मत जाना।”",
    },
    {
        "id": "s2_aarav",
        "scene": 2,
        "speaker": "AARAV",
        "text": "प्लेटफॉर्म जीरो? लेकिन यहाँ तो सिर्फ तीन प्लेटफॉर्म हैं।",
        "subtitle": "“प्लेटफॉर्म ज़ीरो? लेकिन यहाँ तो सिर्फ तीन प्लेटफॉर्म हैं।”",
    },
    {
        "id": "s2_sm2",
        "scene": 2,
        "speaker": "STATION_MASTER",
        "text": "इसीलिए तो कह रहा हूँ... वहाँ मत जाना।",
        "subtitle": "“इसीलिए तो कह रहा हूँ... वहाँ मत जाना।”",
    },
    # SCENE 3: CCTV पर ट्रेन
    {
        "id": "s3_narr",
        "scene": 3,
        "speaker": "NARRATOR",
        "text": "रात के ठीक दो बजकर तेरह मिनट पर, अचानक कंट्रोल रूम का एक मॉनिटर अपने आप चालू हो गया। उस पर एक ट्रेन दिखाई दे रही थी... जिस पर प्लेटफॉर्म नंबर जीरो लिखा था।",
        "subtitle": "रात के ठीक 2:13 पर, अचानक कंट्रोल रूम का एक मॉनिटर अपने आप चालू हो गया। उस पर एक ट्रेन दिख रही थी... जिस पर प्लेटफॉर्म नंबर ज़ीरो लिखा था।",
    },
    {
        "id": "s3_aarav",
        "scene": 3,
        "speaker": "AARAV",
        "text": "ये... ये कैसे हो सकता है?",
        "subtitle": "“ये... ये कैसे हो सकता है?”",
    },
    # SCENE 4: ट्रेन का आगमन
    {
        "id": "s4_narr",
        "scene": 4,
        "speaker": "NARRATOR",
        "text": "कुछ ही सेकंड बाद, स्टेशन की सारी लाइटें बुझ गईं। दूर से ट्रेन की आवाज़ आने लगी। लेकिन सबसे डरावनी बात ये थी... स्टेशन के बाहर कोई रेलवे ट्रैक ही नहीं था।",
        "subtitle": "कुछ ही सेकंड बाद, स्टेशन की सारी लाइटें बुझ गईं। दूर से ट्रेन की आवाज़ आने लगी। लेकिन सबसे डरावनी बात ये थी... स्टेशन के बाहर कोई रेलवे ट्रैक ही नहीं था।",
    },
    {
        "id": "s4_aarav",
        "scene": 4,
        "speaker": "AARAV",
        "text": "लेकिन... ये ट्रेन आ कहाँ से रही है?",
        "subtitle": "“लेकिन... ये ट्रेन आ कहाँ से रही है?”",
    },
    # SCENE 5: खिड़की के पीछे
    {
        "id": "s5_pass",
        "scene": 5,
        "speaker": "UNKNOWN",
        "text": "आरव... तुम आखिर आ ही गए।",
        "subtitle": "“आरव... तुम आखिर आ ही गए।”",
    },
    {
        "id": "s5_aarav",
        "scene": 5,
        "speaker": "AARAV",
        "text": "तुम... मेरा नाम कैसे जानते हो?",
        "subtitle": "“तुम... मेरा नाम कैसे जानते हो?”",
    },
    # SCENE 6: स्टेशन मास्टर का सच
    {
        "id": "s6_sm",
        "scene": 6,
        "speaker": "STATION_MASTER",
        "text": "मैंने तुम्हें मना किया था बेटा... अब बहुत देर हो चुकी है।",
        "subtitle": "“मैंने तुम्हें मना किया था बेटा... अब बहुत देर हो चुकी है।”",
    },
    {
        "id": "s6_aarav",
        "scene": 6,
        "speaker": "AARAV",
        "text": "आप... यहाँ कैसे आए? आप तो कंट्रोल रूम में थे!",
        "subtitle": "“आप... यहाँ कैसे आए? आप तो कंट्रोल रूम में थे!”",
    },
    {
        "id": "s6_narr",
        "scene": 6,
        "speaker": "NARRATOR",
        "text": "आरव ने पीछे मुड़कर देखा... लेकिन स्टेशन मास्टर के पैर ज़मीन को छू ही नहीं रहे थे।",
        "subtitle": "आरव ने पीछे मुड़कर देखा... लेकिन स्टेशन मास्टर के पैर ज़मीन को छू ही नहीं रहे थे।",
    },
    # SCENE 7: असली रहस्य
    {
        "id": "s7_narr1",
        "scene": 7,
        "speaker": "NARRATOR",
        "text": "तभी ट्रेन के अंदर लगे पुराने अखबार पर उसकी नज़र पड़ी। उसमें बीस साल पहले हुए एक ट्रेन हादसे की खबर थी।",
        "subtitle": "तभी ट्रेन के अंदर लगे पुराने अखबार पर उसकी नज़र पड़ी। उसमें 20 साल पहले हुए एक ट्रेन हादसे की खबर थी।",
    },
    {
        "id": "s7_narr2",
        "scene": 7,
        "speaker": "NARRATOR",
        "text": "खबर में मरने वालों की तस्वीरें थीं... और उनमें एक चेहरा आरव का भी था।",
        "subtitle": "खबर में मरने वालों की तस्वीरें थीं... और उनमें एक चेहरा आरव का भी था।",
    },
    {
        "id": "s7_aarav",
        "scene": 7,
        "speaker": "AARAV",
        "text": "नहीं... ये मैं नहीं हो सकता...",
        "subtitle": "“नहीं... ये मैं नहीं हो सकता...”",
    },
    # SCENE 8: अंतिम ट्विस्ट
    {
        "id": "s8_narr1",
        "scene": 8,
        "speaker": "NARRATOR",
        "text": "अगली सुबह स्टेशन मास्टर कंट्रोल रूम में पहुँचा। वहाँ कोई नहीं था। सिर्फ एक पुराना सी सी टी वी मॉनिटर चल रहा था।",
        "subtitle": "अगली सुबह स्टेशन मास्टर कंट्रोल रूम में पहुँचा। वहाँ कोई नहीं था। सिर्फ एक पुराना CCTV मॉनिटर चल रहा था।",
    },
    {
        "id": "s8_narr2",
        "scene": 8,
        "speaker": "NARRATOR",
        "text": "स्क्रीन पर आरव अपनी कुर्सी पर बैठा था... और उसके पीछे खड़ा था वही स्टेशन मास्टर।",
        "subtitle": "स्क्रीन पर आरव अपनी कुर्सी पर बैठा था... और उसके पीछे खड़ा था वही स्टेशन मास्टर।",
    },
    {
        "id": "s8_unknown",
        "scene": 8,
        "speaker": "UNKNOWN",
        "text": "अगली ट्रेन... तुम्हारे लिए है।",
        "subtitle": "“अगली ट्रेन... तुम्हारे लिए है।”",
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


def synth_voice_clip(line: dict) -> tuple[Path, float]:
    lid = line["id"]
    spk = line["speaker"]
    raw = SFX_DIR / f"{lid}_raw.mp3"
    fx = SFX_DIR / f"{lid}_fx.wav"

    if spk == "NARRATOR":
        rate = "+16%" if lid not in ("s7_narr2", "s8_narr2") else "+10%"
        run(["edge-tts", "--voice", "hi-IN-MadhurNeural", f"--rate={rate}", "--pitch=-3Hz", "--text", line["text"], "--write-media", str(raw)])
        af = (
            "aresample=48000,highpass=f=70,equalizer=f=125:t=q:w=1.0:g=3.5,"
            "equalizer=f=3100:t=q:w=1.3:g=1.8,acompressor=threshold=-17dB:ratio=3:attack=8:release=140,"
            "silenceremove=start_periods=1:start_threshold=-44dB:stop_periods=-1:stop_duration=0.20:stop_threshold=-44dB,"
            "volume=1.18"
        )
        run(["ffmpeg", "-y", "-i", str(raw), "-af", af, "-ar", str(SR), "-ac", "2", str(fx)])

    elif spk == "AARAV":
        # Distinct YOUNGER male timbre via true vocal-tract formant shift up (+8%)
        rate = "+16%" if lid in ("s1_aarav", "s2_aarav") else "+18%"
        pitch = "+6Hz" if lid in ("s1_aarav", "s2_aarav") else "+10Hz"
        run(["edge-tts", "--voice", "hi-IN-MadhurNeural", f"--rate={rate}", f"--pitch={pitch}", "--text", line["text"], "--write-media", str(raw)])
        af = (
            "aresample=48000,asetrate=48000*1.08,atempo=0.926,aresample=48000,"
            "highpass=f=110,equalizer=f=2400:t=q:w=1.4:g=2.8,"
            "acompressor=threshold=-18dB:ratio=3:attack=6:release=120,"
            "silenceremove=start_periods=1:start_threshold=-44dB:stop_periods=-1:stop_duration=0.18:stop_threshold=-44dB,"
            "volume=1.16"
        )
        run(["ffmpeg", "-y", "-i", str(raw), "-af", af, "-ar", str(SR), "-ac", "2", str(fx)])

    elif spk == "STATION_MASTER":
        # COMPLETELY DIFFERENT ACTOR: mr-IN-ManoharNeural + mature rough formant drop (-9%)
        rate = "+12%" if lid != "s6_sm" else "+8%"
        run(["edge-tts", "--voice", "mr-IN-ManoharNeural", f"--rate={rate}", "--pitch=-6Hz", "--text", line["text"], "--write-media", str(raw)])
        if lid == "s6_sm":
            af = (
                "aresample=48000,asetrate=48000*0.90,atempo=1.11,aresample=48000,"
                "highpass=f=55,equalizer=f=95:t=q:w=0.9:g=5.0,equalizer=f=1450:t=q:w=1.3:g=2.5,"
                "aecho=0.82:0.84:55:0.20,acompressor=threshold=-16dB:ratio=3.5:attack=10:release=160,"
                "silenceremove=start_periods=1:start_threshold=-44dB:stop_periods=-1:stop_duration=0.20:stop_threshold=-44dB,"
                "volume=1.22"
            )
        else:
            af = (
                "aresample=48000,asetrate=48000*0.91,atempo=1.10,aresample=48000,"
                "highpass=f=60,equalizer=f=100:t=q:w=0.9:g=4.5,equalizer=f=1500:t=q:w=1.3:g=2.2,"
                "acompressor=threshold=-16dB:ratio=3.2:attack=10:release=150,"
                "silenceremove=start_periods=1:start_threshold=-44dB:stop_periods=-1:stop_duration=0.20:stop_threshold=-44dB,"
                "volume=1.24"
            )
        run(["ffmpeg", "-y", "-i", str(raw), "-af", af, "-ar", str(SR), "-ac", "2", str(fx)])

    else:  # UNKNOWN PASSENGER / FINAL WHISPER: eerie dual-layer (Madhur + softly high-passed Swara halo!)
        raw2 = SFX_DIR / f"{lid}_raw2.mp3"
        run(["edge-tts", "--voice", "hi-IN-MadhurNeural", "--rate=+8%", "--pitch=-6Hz", "--text", line["text"], "--write-media", str(raw)])
        run(["edge-tts", "--voice", "hi-IN-SwaraNeural", "--rate=+8%", "--pitch=-12Hz", "--text", line["text"], "--write-media", str(raw2)])
        fc = (
            "[0:a]aresample=48000,highpass=f=240,lowpass=f=3600,volume=0.88[m];"
            "[1:a]aresample=48000,asetrate=48000*0.78,atempo=1.28,aresample=48000,"
            "highpass=f=700,lowpass=f=4500,volume=0.38,aecho=0.8:0.86:48:0.22[f];"
            "[m][f]amix=inputs=2:normalize=0:duration=first,"
            "aecho=0.82:0.86:68:0.22,"
            "silenceremove=start_periods=1:start_threshold=-44dB:stop_periods=-1:stop_duration=0.22:stop_threshold=-44dB,"
            "volume=1.38[out]"
        )
        run(["ffmpeg", "-y", "-i", str(raw), "-i", str(raw2), "-filter_complex", fc, "-map", "[out]", "-ar", str(SR), "-ac", "2", str(fx)])

    return fx, round(probe_duration(fx), 3)


def extract_lipsync_curve(wav_path: Path) -> list[int]:
    """Compute crisp 30fps mouth viseme index (0=closed, 1=small, 2=mid, 3=wide) from real WAV RMS energy."""
    with wave.open(str(wav_path), "rb") as wf:
        ch = wf.getnchannels()
        sr = wf.getframerate()
        raw = wf.readframes(wf.getnframes())
    samples = struct.unpack("<" + "h" * (len(raw) // 2), raw)
    mono = samples[::ch]
    hop = sr // FPS
    rms_list = []
    for i in range(0, len(mono), hop):
        chunk = mono[i : i + hop]
        if not chunk:
            break
        r = math.sqrt(sum(s * s for s in chunk) / len(chunk)) / 32768.0
        rms_list.append(r)
    peak = max(rms_list) if rms_list else 1e-6
    vis = []
    for r in rms_list:
        n = r / peak if peak > 0 else 0.0
        if n < 0.08:
            vis.append(0)
        elif n < 0.24:
            vis.append(1)
        elif n < 0.50:
            vis.append(2)
        else:
            vis.append(3)
    return vis


def clamp(v: float) -> int:
    return int(max(-1.0, min(1.0, v)) * 32767.0)


def write_wav_stereo(path: Path, bl: list[float], br: list[float]) -> None:
    n = min(len(bl), len(br))
    buf = bytearray(n * 4)
    for i in range(n):
        struct.pack_into("<hh", buf, i * 4, clamp(bl[i]), clamp(br[i]))
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(buf)


def add_stereo(bl: list[float], br: list[float], t0: float, s: list[float], gl: float = 1.0, gr: float | None = None) -> None:
    if gr is None:
        gr = gl
    i0 = max(0, int(t0 * SR))
    end = min(len(bl), i0 + len(s))
    for i in range(i0, end):
        val = s[i - i0]
        bl[i] += val * gl
        br[i] += val * gr


def synth_train_horn(dur: float = 3.0, loud: bool = False, rng: random.Random | None = None) -> list[float]:
    n = int(dur * SR)
    out = [0.0] * n
    # Classic Indian railway dual-tone diesel horn (slightly dissonant chord!)
    freqs = [184.0, 231.0, 276.0] if loud else [176.0, 222.0]
    amp = 0.78 if loud else 0.34
    for i in range(n):
        t = i / SR
        att = min(1.0, t / (0.04 if loud else 0.35))
        rel = min(1.0, max(0.0, (dur - t) / (0.45 if loud else 0.85)))
        v = 0.0
        for fi, f in enumerate(freqs):
            f_mod = f * (1.0 - 0.012 * (t / dur))
            v += math.sin(2 * math.pi * f_mod * t) * 0.55
            v += math.sin(2 * math.pi * f_mod * 2.0 * t) * 0.24
            v += math.sin(2 * math.pi * f_mod * 3.0 * t) * (0.14 if loud else 0.07)
        if loud and rng is not None:
            v += rng.uniform(-0.14, 0.14) * math.exp(-t * 1.4)
        out[i] = math.tanh(v * (1.3 if loud else 0.9)) * att * rel * amp
    return out


def synth_footstep(rng: random.Random, pitch: float = 1.0) -> list[float]:
    n = int(0.22 * SR)
    out = [0.0] * n
    lp = 0.0
    for i in range(n):
        t = i / SR
        lp = lp * 0.86 + rng.uniform(-1.0, 1.0) * 0.14
        out[i] = (math.sin(2 * math.pi * 86 * pitch * t) * math.exp(-t * 34) * 0.5 + lp * math.exp(-t * 20) * 0.7) * 0.45
    return out


def synth_tick(rng: random.Random) -> list[float]:
    n = int(0.07 * SR)
    return [(math.sin(2 * math.pi * 1720 * (i / SR)) * 0.65 + rng.uniform(-0.18, 0.18)) * math.exp(-(i / SR) * 105) * 0.28 for i in range(n)]


def synth_static(dur: float, rng: random.Random, amp: float = 0.25) -> list[float]:
    n = int(dur * SR)
    out = [0.0] * n
    prev = 0.0
    for i in range(n):
        t = i / SR
        w = rng.uniform(-1.0, 1.0)
        hp = w - prev * 0.78
        prev = w
        env = min(1.0, t / 0.02) * min(1.0, (dur - t) / 0.05)
        out[i] = hp * env * amp * (0.35 if ((i // 1100) % 4 == 1) else 1.0)
    return out


def synth_heartbeat(amp: float = 0.58) -> list[float]:
    n = int(0.54 * SR)
    out = [0.0] * n
    for i in range(n):
        t = i / SR
        lub = math.sin(2 * math.pi * 56 * t) * math.exp(-t * 22)
        t2 = t - 0.20
        dub = math.sin(2 * math.pi * 48 * t2) * math.exp(-t2 * 25) * 0.78 if t2 >= 0 else 0.0
        out[i] = math.tanh((lub + dub) * 1.65) * amp
    return out


def synth_paper(rng: random.Random) -> list[float]:
    dur = 0.55
    n = int(dur * SR)
    out = [0.0] * n
    prev = 0.0
    for i in range(n):
        t = i / SR
        w = rng.uniform(-1.0, 1.0)
        bp = (w - prev * 0.68) * 0.8
        prev = w
        out[i] = bp * (math.sin(math.pi * t / dur) ** 1.3) * 0.28
    return out


def synth_powerdown() -> list[float]:
    n = int(1.1 * SR)
    out = [0.0] * n
    ph = 0.0
    for i in range(n):
        t = i / SR
        ph += 2 * math.pi * (340 * math.exp(-t * 2.8) + 28) / SR
        out[i] = math.sin(ph) * math.exp(-t * 1.8) * 0.40
    return out


def synth_stinger(dur: float = 2.0, amp: float = 0.36) -> list[float]:
    n = int(dur * SR)
    out = [0.0] * n
    for i in range(n):
        t = i / SR
        env = min(1.0, t / 0.03) * math.exp(-t * 1.25)
        v = sum(math.sin(2 * math.pi * f * t) for f in (110.0, 116.5, 233.1, 311.1)) * 0.22
        sub = math.sin(2 * math.pi * (52 - 10 * t / dur) * t) * 0.6
        out[i] = math.tanh((v + sub) * 1.2) * env * amp
    return out


def synth_rail_rumble(dur: float, rng: random.Random) -> list[float]:
    n = int(dur * SR)
    out = [0.0] * n
    lp = 0.0
    for i in range(n):
        t = i / SR
        lp = lp * 0.96 + rng.uniform(-1.0, 1.0) * 0.04
        env = min(1.0, t / 1.4) * min(1.0, (dur - t) / 1.2)
        chug = 0.65 + 0.35 * math.sin(2 * math.pi * 2.6 * t)
        out[i] = (lp * 3.0 + math.sin(2 * math.pi * 42 * t) * 0.22) * env * chug * 0.48
    return out


def main() -> None:
    rng = random.Random(20261228)

    durations: dict[str, float] = {}
    lipsync: dict[str, list[int]] = {}
    print("=== Generating 4-Voice Hindi Dialogue ===", flush=True)
    for line in LINES:
        fx, dur = synth_voice_clip(line)
        durations[line["id"]] = dur
        if line["speaker"] != "NARRATOR":
            lipsync[line["id"]] = extract_lipsync_curve(fx)
        words = len(line["text"].split())
        wpm = words / max(0.2, dur) * 60
        print(f"  {line['id']:12s} [{line['speaker']:14s}] {dur:5.2f}s | {words:2d}w | {wpm:5.1f} WPM", flush=True)

    # Exact sequential timing driven by ACTUAL spoken durations (tight, suspenseful, ZERO dead air!)
    def place(seq_t: float, lid: str, gap_after: float = 0.35) -> tuple[float, float, float]:
        t0 = round(seq_t, 2)
        t1 = round(t0 + durations[lid], 2)
        return t0, t1, round(t1 + gap_after, 2)

    cues: dict[str, dict] = {}
    cur = 0.0

    # SCENE 1
    s1_start = 0.0
    t0, t1, cur = place(0.45, "s1_narr", 0.22); cues["s1_narr"] = {"start": t0, "end": t1}
    t0, t1, cur = place(cur, "s1_aarav", 0.30); cues["s1_aarav"] = {"start": t0, "end": t1}

    # SCENE 2
    s2_start = cur
    t0, t1, cur = place(cur + 0.15, "s2_sm1", 0.18); cues["s2_sm1"] = {"start": t0, "end": t1}
    t0, t1, cur = place(cur, "s2_aarav", 0.18); cues["s2_aarav"] = {"start": t0, "end": t1}
    t0, t1, cur = place(cur, "s2_sm2", 0.30); cues["s2_sm2"] = {"start": t0, "end": t1}

    # SCENE 3 (02:13 AM CCTV monitor flicker on)
    s3_start = cur
    s3_monitor_on = round(s3_start + 0.25, 2)
    t0, t1, cur = place(s3_start + 0.28, "s3_narr", 0.18); cues["s3_narr"] = {"start": t0, "end": t1}
    t0, t1, cur = place(cur, "s3_aarav", 0.32); cues["s3_aarav"] = {"start": t0, "end": t1}

    # SCENE 4 (lights go OUT -> approaching train on no tracks!)
    s4_start = cur
    s4_blackout = round(s4_start + 0.15, 2)
    t0, t1, cur = place(s4_start + 0.25, "s4_narr", 0.20); cues["s4_narr"] = {"start": t0, "end": t1}
    t0, t1, cur = place(cur, "s4_aarav", 0.32); cues["s4_aarav"] = {"start": t0, "end": t1}

    # SCENE 5 (train stops -> motionless passengers -> Unknown Passenger turns!)
    s5_start = cur
    s5_turn = round(s5_start + 0.35, 2)
    t0, t1, cur = place(s5_start + 0.45, "s5_pass", 0.20); cues["s5_pass"] = {"start": t0, "end": t1}
    t0, t1, cur = place(cur, "s5_aarav", 0.32); cues["s5_aarav"] = {"start": t0, "end": t1}

    # SCENE 6 (Station Master floating in dark corridor!)
    s6_start = cur
    t0, t1, cur = place(s6_start + 0.25, "s6_sm", 0.18); cues["s6_sm"] = {"start": t0, "end": t1}
    t0, t1, cur = place(cur, "s6_aarav", 0.18); cues["s6_aarav"] = {"start": t0, "end": t1}
    s6_feet_reveal = round(cur - 0.05, 2)
    t0, t1, cur = place(cur, "s6_narr", 0.30); cues["s6_narr"] = {"start": t0, "end": t1}

    # SCENE 7 (Old newspaper -> Aarav's photo!)
    s7_start = cur
    t0, t1, cur = place(s7_start + 0.22, "s7_narr1", 0.20); cues["s7_narr1"] = {"start": t0, "end": t1}
    s7_photo = round(cur, 2)
    t0, t1, cur = place(cur, "s7_narr2", 0.22); cues["s7_narr2"] = {"start": t0, "end": t1}
    t0, t1, cur = place(cur, "s7_aarav", 0.32); cues["s7_aarav"] = {"start": t0, "end": t1}

    # SCENE 8 (Next morning empty control room -> CCTV -> sudden horn -> black -> logo!)
    s8_start = cur
    t0, t1, cur = place(s8_start + 0.25, "s8_narr1", 0.18); cues["s8_narr1"] = {"start": t0, "end": t1}
    s8_cctv = round(cur, 2)
    t0, t1, cur = place(cur, "s8_narr2", 0.30); cues["s8_narr2"] = {"start": t0, "end": t1}
    s8_silence = round(cur - 0.25, 2)
    t0, t1, cur = place(cur + 0.18, "s8_unknown", 0.14); cues["s8_unknown"] = {"start": t0, "end": t1}
    s8_horn = round(t1 + 0.15, 2)
    s8_black = round(s8_horn + 0.38, 2)
    s8_title = round(s8_black + 0.18, 2)
    s8_logo = round(s8_title + 2.0, 2)
    total_dur = round(s8_logo + 2.2, 2)

    print(f"\n=== Total Duration: {total_dur:.2f}s (target 90-105s) ===", flush=True)

    # Build immersive ambient drone bed + strategic silence windows
    silence_windows = [
        (s6_feet_reveal - 0.2, s6_feet_reveal + 0.3),
        (s7_photo - 0.15, s7_photo + 0.35),
        (s8_silence, s8_horn - 0.05),
        (s8_black + 1.2, total_dur + 1.0),
    ]
    n = int(total_dur * SR)
    bl = [0.0] * n
    br = [0.0] * n
    lpl = 0.0; lpr = 0.0
    for i in range(n):
        t = i / SR
        env = min(1.0, t / 0.8) * min(1.0, max(0.0, (total_dur - t) / 1.2))
        for a, b in silence_windows:
            if a <= t <= b:
                env *= 0.04
        # Sub-bass + eerie station wind + faint electrical hum
        lpl = lpl * 0.992 + rng.uniform(-1, 1) * 0.008
        lpr = lpr * 0.992 + rng.uniform(-1, 1) * 0.008
        lfo = 0.65 + 0.35 * math.sin(2 * math.pi * 0.16 * t)
        sub = math.sin(2 * math.pi * 48 * t) * 0.16 + math.sin(2 * math.pi * 51.2 * t) * 0.12
        hum = math.sin(2 * math.pi * 100 * t) * 0.022
        bl[i] = (sub + hum + lpl * 1.9 * lfo) * env * 0.42
        br[i] = (sub + hum + lpr * 1.9 * lfo) * env * 0.42

    # Scene-specific spatial SFX
    # Scene 1: footsteps & faint distant wind/horn
    for i in range(6):
        add_stereo(bl, br, 0.5 + i * 0.62, synth_footstep(rng, 0.98), 0.42 if i % 2 == 0 else 0.30, 0.30 if i % 2 == 0 else 0.42)
    add_stereo(bl, br, 1.8, synth_train_horn(2.6, loud=False), 0.18, 0.24)

    # Scene 2: ticking clock across office scene
    t_tick = s2_start + 0.3
    ti = 0
    while t_tick < s3_start - 0.3:
        add_stereo(bl, br, t_tick, synth_tick(rng), 0.38 if ti % 2 == 0 else 0.22, 0.22 if ti % 2 == 0 else 0.38)
        t_tick += 0.92; ti += 1

    # Scene 3: monitor switch-on static + distant horn
    add_stereo(bl, br, s3_monitor_on, synth_static(0.95, rng, 0.30), 0.55, 0.55)
    add_stereo(bl, br, cues["s3_narr"]["start"] + 2.8, synth_train_horn(2.8, loud=False), 0.26, 0.32)

    # Scene 4: blackout power-down + approaching train rumble + loud horn
    add_stereo(bl, br, s4_blackout, synth_powerdown(), 0.62, 0.62)
    add_stereo(bl, br, s4_blackout + 0.3, synth_rail_rumble(s5_start - s4_blackout, rng), 0.58, 0.62)
    add_stereo(bl, br, cues["s4_narr"]["start"] + 3.2, synth_train_horn(2.5, loud=False), 0.44, 0.38)

    # Scene 5: eerie glass vibration / stinger
    add_stereo(bl, br, s5_turn, synth_stinger(2.2, 0.32), 0.52, 0.52)

    # Scene 6: floating reveal stinger
    add_stereo(bl, br, s6_feet_reveal, synth_stinger(2.4, 0.38), 0.56, 0.56)

    # Scene 7: newspaper rustle + escalating heartbeat
    add_stereo(bl, br, s7_start + 0.2, synth_paper(rng), 0.65, 0.55)
    for hi in range(5):
        add_stereo(bl, br, s7_photo + hi * 0.85, synth_heartbeat(0.45 + hi * 0.08), 0.72, 0.72)

    # Scene 8: CCTV static + SUDDEN LOUD TRAIN HORN SLAM!
    add_stereo(bl, br, s8_cctv, synth_static(0.65, rng, 0.24), 0.48, 0.48)
    add_stereo(bl, br, s8_horn, synth_train_horn(2.2, loud=True, rng=rng), 0.96, 0.96)
    add_stereo(bl, br, s8_logo, synth_static(0.32, rng, 0.28), 0.42, 0.42)

    sfx_wav = SFX_DIR / "sfx_bed.wav"
    write_wav_stereo(sfx_wav, bl, br)

    # Mix all 20 speech clips + SFX bed -> dialogue clearly prominent over ambience, -14.1 LUFS
    inputs = ["-i", str(sfx_wav)]
    fparts = ["[0:a]volume=0.58[bed]"]
    labels = ["[bed]"]
    for idx, line in enumerate(LINES, start=1):
        lid = line["id"]
        inputs += ["-i", str(SFX_DIR / f"{lid}_fx.wav")]
        ms = int(round(cues[lid]["start"] * 1000))
        fparts.append(f"[{idx}:a]adelay={ms}|{ms},volume=1.35[v{idx}]")
        labels.append(f"[v{idx}]")
    fparts.append(f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0:duration=first,loudnorm=I=-14.1:TP=-1.0:LRA=8[out]")

    audio_mp3 = ASSETS / "audio.mp3"
    run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(fparts), "-map", "[out]", "-ar", str(SR), "-ac", "2", "-c:a", "libmp3lame", "-b:a", "192k", str(audio_mp3)])

    final_dur = round(probe_duration(audio_mp3), 3)
    timeline = {
        "duration": final_dur,
        "scenes": {
            "s1_start": s1_start, "s2_start": s2_start,
            "s3_start": s3_start, "s3_monitor_on": s3_monitor_on,
            "s4_start": s4_start, "s4_blackout": s4_blackout,
            "s5_start": s5_start, "s5_turn": s5_turn,
            "s6_start": s6_start, "s6_feet_reveal": s6_feet_reveal,
            "s7_start": s7_start, "s7_photo": s7_photo,
            "s8_start": s8_start, "s8_cctv": s8_cctv, "s8_silence": s8_silence,
            "s8_horn": s8_horn, "s8_black": s8_black, "s8_title": s8_title, "s8_logo": s8_logo,
        },
        "lines": [
            {
                "id": ln["id"],
                "scene": ln["scene"],
                "speaker": ln["speaker"],
                "start": cues[ln["id"]]["start"],
                "end": cues[ln["id"]]["end"],
                "subtitle": ln["subtitle"],
            }
            for ln in LINES
        ],
    }
    (PROJ_DIR / "timeline.json").write_text(json.dumps(timeline, indent=2, ensure_ascii=False), encoding="utf-8")
    (PROJ_DIR / "lipsync.json").write_text(json.dumps(lipsync), encoding="utf-8")
    print(f"DONE! Audio: {audio_mp3} ({final_dur:.2f}s) | timeline.json & lipsync.json saved.", flush=True)


if __name__ == "__main__":
    main()
