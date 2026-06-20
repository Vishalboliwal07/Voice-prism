#!/bin/bash
set -e

echo "=========================================="
echo " VoicePrism - Phase 0 Environment Setup"
echo "=========================================="

echo ""
echo "[1/6] Updating system packages..."
sudo apt update && sudo apt upgrade -y

echo ""
echo "[2/6] Installing system dependencies..."
sudo apt install -y python3-pip python3-venv git build-essential \
  ffmpeg sox libsndfile1 cmake curl wget unzip

echo ""
echo "[3/6] Creating Python virtual environment..."
python3 -m venv ~/voiceprism-env
source ~/voiceprism-env/bin/activate

echo ""
echo "[4/6] Installing PyTorch (CPU build)..."
pip install --upgrade pip
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu

echo ""
echo "[5/6] Installing audio/ML stack..."
pip install asteroid speechbrain librosa soundfile scipy numpy noisereduce \
  pyroomacoustics faster-whisper vosk scikit-learn resemblyzer jiwer \
  onnxruntime outlines streamlit matplotlib aiortc websockets fastapi uvicorn \
  datasets

echo ""
echo "[6/6] Installing Ollama for local LLM..."
curl -fsSL https://ollama.com/install.sh | sh

echo ""
echo "=========================================="
echo " Setup complete!"
echo ""
echo " To activate the environment in future sessions, run:"
echo "   source ~/voiceprism-env/bin/activate"
echo ""
echo " Next: run the verification script:"
echo "   python verify_setup.py"
echo "=========================================="
