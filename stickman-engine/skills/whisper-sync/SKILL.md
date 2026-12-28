---
name: whisper-sync
description: Transcribe voiceovers into word-level timestamps, JSON, and SRT captions using Whisper for Hindi and English stickman shorts.
---
# Whisper Sync (Stickman Engine)

## Commands
- **English (fast CPU):**
  ```bash
  whisper mixed.mp3 --model base.en --word_timestamps True --language en \
    --output_format all --output_dir whisper/
  ```
- **Hindi (multilingual model required):**
  ```bash
  whisper mixed.mp3 --model small --word_timestamps True --language hi \
    --output_format all --output_dir whisper/
  ```
- **HyperFrames built-in alternative (`whisper.cpp`):**
  ```bash
  hyperframes transcribe mixed.mp3 --engine whisper --model small.en --to srt --json
  ```

## Output Usage
The pipeline parses `whisper/mixed.json` into `transcript.json` (`[{word, start, end}]`) and syncs animated caption phrases plus scene transitions (door reveal, CCTV cut, end card) directly to narration timing.
