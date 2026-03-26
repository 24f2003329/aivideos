#!/bin/bash
echo "========================================="
echo "  AI Reel Generator - Setup Script"
echo "========================================="

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Create directories
mkdir -p outputs temp assets/fonts assets/music backend/services frontend

# Install FFmpeg (required by MoviePy)
if ! command -v ffmpeg &> /dev/null; then
    echo "Installing FFmpeg..."
    # Ubuntu/Debian
    sudo apt-get update && sudo apt-get install -y ffmpeg
    # macOS: brew install ffmpeg
    # Windows: download from ffmpeg.org
fi

# Install Ollama (for local LLM)
if ! command -v ollama &> /dev/null; then
    echo "Installing Ollama..."
    curl -fsSL https://ollama.com/install.sh | sh
fi

# Pull LLM model
echo "Pulling Llama 3.1 model..."
ollama pull llama3.1

# Optional: Pull smaller model for slower machines
# ollama pull mistral

echo ""
echo "========================================="
echo "  Setup Complete!"
echo "  Run: source venv/bin/activate"
echo "  Then: python backend/main.py"
echo "========================================="