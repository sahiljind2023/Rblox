---
name: edgetts-narrator
description: Generate deep, suspenseful Hindi or English horror storytelling voiceovers with EdgeTTS matched to stickman.mp4 (median F0 ~109 Hz, ~156 WPM).
---
# EdgeTTS Narrator (Stickman Engine)

## Voice Presets
- **Hindi Horror Male (matches `stickman.mp4`):**
  ```bash
  edge-tts --voice hi-IN-MadhurNeural --rate=-8% --pitch=-10Hz \
    --text "रात के दो बजे... तीसरे फ्लोर का दरवाज़ा अपने आप खुल गया।" \
    --write-media voice-raw.mp3 --write-subtitles voice-raw.vtt
  ```
- **English Horror Male:**
  ```bash
  edge-tts --voice en-US-GuyNeural --rate=-8% --pitch=-10Hz \
    --text "At 2:04 AM, the door to room 309 opened on its own." \
    --write-media voice-raw.mp3 --write-subtitles voice-raw.vtt
  ```
- **Note:** Avoid `en-US-AndrewNeural` on cloud servers (may close WebSocket before sending audio). Use `en-US-GuyNeural`, `en-US-AriaNeural`, or `hi-IN-MadhurNeural` / `hi-IN-SwaraNeural`.
