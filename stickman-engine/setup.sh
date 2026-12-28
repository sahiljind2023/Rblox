#!/usr/bin/env bash
set -euo pipefail

# Standalone setup for Rblox/stickman-engine (all 4 tools + 5 skills)
ENGINE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "[1/5] Checking FFmpeg & FFprobe..."
if ! command -v ffmpeg >/dev/null 2>&1 || ! command -v ffprobe >/dev/null 2>&1; then
  sudo apt-get update -qq
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq \
    ffmpeg build-essential cmake pkg-config \
    libnss3 libnspr4 libatk1.0-0t64 libatk-bridge2.0-0t64 libcups2t64 \
    libdrm2 libxkbcommon0 libxcomposite1 libxdamage1 libxfixes3 libxrandr2 \
    libgbm1 libasound2t64
fi

echo "[2/5] Checking HyperFrames CLI & headless Chrome..."
if ! command -v hyperframes >/dev/null 2>&1; then
  npm install -g --allow-scripts=esbuild hyperframes
fi
hyperframes browser ensure >/dev/null

echo "[3/5] Checking Python audio/transcription tools (Whisper + EdgeTTS)..."
if ! python3 -c "import torch" >/dev/null 2>&1; then
  pip install --no-input --index-url https://download.pytorch.org/whl/cpu torch
fi
if ! command -v whisper >/dev/null 2>&1 || ! command -v edge-tts >/dev/null 2>&1; then
  pip install --no-input openai-whisper edge-tts
fi

echo "[4/5] Installing all 5 stickman-engine skills into ~/.agents/skills/..."
mkdir -p "${HOME}/.agents/skills"
for s in stickman-horror-style edgetts-narrator ffmpeg-audio-mix whisper-sync hyperframes-2d-stage; do
  if [ -d "${ENGINE_DIR}/skills/${s}" ]; then
    mkdir -p "${HOME}/.agents/skills/${s}"
    cp -r "${ENGINE_DIR}/skills/${s}/"* "${HOME}/.agents/skills/${s}/"
  fi
done

echo "[5/5] Verifying all 4 tools..."
ffmpeg -version | head -n 1
hyperframes --version
python3 -c "import whisper, edge_tts; print('whisper & edge_tts OK')"
echo "stickman-engine ready!"
