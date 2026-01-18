#!/bin/bash
set -e

echo "=========================================="
echo "  MusicGen Installation Script"
echo "=========================================="
echo ""

# Check Python version
echo "[1/8] Checking Python version..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python 3 not found. Please install Python 3.10 or higher."
    exit 1
fi

python_version=$(python3 --version | awk '{print $2}')
required_version="3.10"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "❌ Error: Python 3.10+ required, found $python_version"
    exit 1
fi

echo "✅ Python $python_version detected"
echo ""

# Create virtual environment
echo "[2/8] Creating virtual environment..."
if [ -d ".venv" ]; then
    echo "⚠️  Virtual environment already exists, skipping..."
else
    python3 -m venv .venv
    echo "✅ Virtual environment created"
fi
echo ""

# Activate virtual environment
echo "[3/8] Activating virtual environment..."
source .venv/bin/activate
echo "✅ Virtual environment activated"
echo ""

# Upgrade pip
echo "[4/8] Upgrading pip..."
pip install --upgrade pip --quiet
echo "✅ Pip upgraded"
echo ""

# Install Python dependencies
echo "[5/8] Installing Python dependencies..."
echo "This may take several minutes..."
pip install -r requirements.txt --quiet
echo "✅ Python dependencies installed"
echo ""

# Install system dependencies (macOS)
if [[ "$OSTYPE" == "darwin"* ]]; then
    echo "[6/8] Installing system dependencies (macOS)..."

    if ! command -v brew &> /dev/null; then
        echo "❌ Error: Homebrew not found. Please install from https://brew.sh/"
        exit 1
    fi

    echo "Installing FluidSynth..."
    brew install fluidsynth 2>&1 | grep -v "Warning:" || true

    echo "Installing Poppler..."
    brew install poppler 2>&1 | grep -v "Warning:" || true

    echo "✅ System dependencies installed"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo "[6/8] Detecting Linux distribution..."
    echo "⚠️  Please install system dependencies manually:"
    echo "    sudo apt-get install fluidsynth poppler-utils  # Debian/Ubuntu"
    echo "    sudo yum install fluidsynth poppler-utils      # RHEL/CentOS"
else
    echo "[6/8] Unknown OS, skipping system dependencies..."
    echo "⚠️  Please install FluidSynth and Poppler manually"
fi
echo ""

# Download default SoundFont
echo "[7/8] Setting up SoundFont..."
mkdir -p resources/soundfonts

if [ -f resources/soundfonts/default.sf2 ]; then
    echo "✅ SoundFont already exists, skipping..."
else
    echo "⚠️  Default SoundFont not included in repository"
    echo "   You can download a SoundFont from:"
    echo "   - https://musical-artifacts.com/artifacts/738 (FluidR3_GM)"
    echo "   - https://sites.google.com/site/soundfonts4u/"
    echo "   And place it in resources/soundfonts/default.sf2"
fi
echo ""

# Install package in editable mode
echo "[8/8] Installing musicgen package..."
pip install -e . --quiet
echo "✅ Package installed"
echo ""

# Setup environment file
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "✅ .env file created"
    echo ""
    echo "=========================================="
    echo "⚠️  IMPORTANT: Configure your API keys"
    echo "=========================================="
    echo ""
    echo "Please edit .env and add your API keys:"
    echo "  - SUNO_API_KEY    (get from https://suno.ai/api)"
    echo "  - GEMINI_API_KEY  (get from https://ai.google.dev/)"
    echo ""
    echo "Command: nano .env"
    echo ""
else
    echo "✅ .env file already exists"
    echo ""
fi

echo "=========================================="
echo "  ✅ Installation Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Activate virtual environment:"
echo "   source .venv/bin/activate"
echo ""
echo "2. Configure API keys (if not done):"
echo "   nano .env"
echo ""
echo "3. Test CLI:"
echo "   musicgen --help"
echo ""
echo "4. Run Web UI:"
echo "   streamlit run musicgen/ui/app.py"
echo ""
echo "For more information, see README.md"
echo ""
