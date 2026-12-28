---
name: ffmpeg-audio-mix
description: Synthesize dark horror drone ambience, mix with EdgeTTS narration, normalize to -14.1 LUFS, and probe duration using FFmpeg/FFprobe.
---
# FFmpeg Audio Mix (Stickman Engine)

## 1. Synthesize Dark Corridor Drone Bed
Creates an eerie fluorescent hum + low sub-bass tension drone (no external music downloads required):
```bash
ffmpeg -y -f lavfi -i "sine=frequency=55:duration=15" \
  -f lavfi -i "sine=frequency=58.5:duration=15" \
  -f lavfi -i "anoisesrc=color=brown:amplitude=0.04:duration=15" \
  -filter_complex "[0:a]volume=0.14[a0];[1:a]volume=0.10[a1];[2:a]lowpass=f=240,volume=0.28[a2];[a0][a1][a2]amix=inputs=3:normalize=0,afade=t=in:d=0.6,afade=t=out:st=13.8:d=1.2[bed]" \
  -map "[bed]" -ar 48000 -ac 2 drone.wav
```

## 2. Mix Voice + Drone & Loudness-Normalize to `-14.1 LUFS`
Matches the reference `stickman.mp4` loudness target:
```bash
ffmpeg -y -i voice-raw.mp3 -i drone.wav \
  -filter_complex "[0:a]aresample=48000,aformat=channel_layouts=stereo,volume=1.0[v];[1:a]volume=0.35[d];[v][d]amix=inputs=2:duration=first:dropout_transition=2,loudnorm=I=-14.1:TP=-1.5:LRA=7[out]" \
  -map "[out]" -ar 48000 -ac 2 -c:a libmp3lame -b:a 192k mixed.mp3
```

## 3. Probe Duration
```bash
ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 mixed.mp3
```
