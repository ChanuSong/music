# MusicGen - AI Music Generation System

AI-powered music generation system using SunoAPI and Gemini, supporting three generation workflows:

1. 💡 **Idea to Music**: Generate from text prompts and style
2. 📝 **Lyrics to Music**: Generate from lyrics and style
3. 🎼 **Score to Music**: Extract melody/lyrics from sheet music and create covers

## Features

- **Multiple Input Methods**: Text prompts, lyrics, or sheet music (PDF/images)
- **CLI & Web UI**: Command-line interface and local Streamlit UI
- **Complete Pipeline**: PDF → OMR → MusicXML → MIDI → Audio → Cover generation
- **Automatic Lyrics Processing**: Extract from sheet music and structure (Verse/Chorus)
- **Robust Error Handling**: Preserves intermediate files, detailed error reports
- **Metadata Tracking**: Complete execution logs and file provenance

## Prerequisites

- **Python**: 3.10 or higher
- **Operating System**: macOS or Linux (macOS prioritized)
- **API Keys**:
  - [SunoAPI Account](https://suno.ai/api) - for music generation
  - [Google Gemini API Key](https://ai.google.dev/) - for LLM operations
- **System Dependencies**:
  - FluidSynth (MIDI to audio rendering)
  - Poppler (PDF processing)

## Installation

### Quick Start (macOS)

```bash
# Clone the repository
git clone https://github.com/yourusername/musicgen.git
cd musicgen

# Run installation script
bash install.sh

# Configure API keys
cp .env.example .env
# Edit .env and add your SUNO_API_KEY and GEMINI_API_KEY

# Activate virtual environment
source .venv/bin/activate
```

### Manual Installation

```bash
# 1. Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. Install Python dependencies
pip install --upgrade pip
pip install -r requirements.txt

# 3. Install musicgen package
pip install -e .

# 4. Install system dependencies (macOS)
brew install fluidsynth poppler

# 5. Configure environment
cp .env.example .env
# Edit .env with your API keys
```

### System Dependencies

**macOS (Homebrew)**:
```bash
brew install fluidsynth poppler
```

**Ubuntu/Debian**:
```bash
sudo apt-get update
sudo apt-get install fluidsynth poppler-utils
```

## Usage

### Command Line Interface (CLI)

#### Case 1: Generate from Idea

```bash
musicgen idea \
  --prompt "A melancholic piano piece about autumn rain" \
  --style "Classical"
```

#### Case 2: Generate from Lyrics

```bash
musicgen lyrics \
  --lyrics "Verse 1: In the morning light we dance..." \
  --style "Pop" \
  --title "Morning Dance"
```

Or from a file:
```bash
musicgen lyrics \
  --lyrics "$(cat my_lyrics.txt)" \
  --style "Rock"
```

#### Case 3: Generate from Sheet Music

```bash
musicgen score \
  --file /path/to/sheet_music.pdf \
  --style "Jazz"
```

#### Common Options

All commands support these options:

- `--outdir DIR`: Output directory (default: `./output`)
- `--poll-interval SECONDS`: Polling interval (default: 5)
- `--timeout SECONDS`: Total timeout (default: 900)
- `--verbose`: Enable verbose logging
- `--dry-run`: Validate inputs without API calls

Example with options:
```bash
musicgen idea \
  --prompt "Happy summer song" \
  --style "Electronic" \
  --outdir ./my_music \
  --timeout 1200 \
  --verbose
```

### Web UI

Start the Streamlit web interface:

```bash
streamlit run musicgen/ui/app.py
```

Then open your browser to `http://localhost:8501`

The UI provides:
- **3 Tabs**: Idea, Lyrics, Score
- **Progress Tracking**: Real-time status updates for each pipeline stage
- **Results History**: View and download previous generations
- **Audio Playback**: Play generated music directly in browser

## Output Structure

Each run creates a timestamped directory with all outputs:

```
output/runs/20260118_143022_idea_a1b2c3d4/
├── input.json              # User inputs
├── result.json             # Complete metadata
├── final_track_1.mp3       # Generated audio
└── final_track_2.mp3

# Case 3 (Score) additional files:
├── score_original.pdf      # Original input
├── pages/
│   ├── page_001.png
│   └── page_002.png
├── score.musicxml          # OMR output
├── melody.mid              # Extracted melody
├── melody_demo.wav         # Rendered demo audio
└── lyrics_structured.txt   # Extracted and structured lyrics
```

## Configuration

### Environment Variables

Create a `.env` file (see `.env.example`):

```bash
# Required
SUNO_API_KEY=your_suno_api_key_here
GEMINI_API_KEY=your_gemini_api_key_here

# Optional
SUNO_API_BASE_URL=https://api.suno.ai/v1
GEMINI_MODEL=gemini-3-flash-preview
OUTPUT_DIR=./output
SOUNDFONT_PATH=/path/to/soundfont.sf2
LOG_LEVEL=INFO
```

### Custom Configuration

Edit `musicgen/config.py` or override via environment variables.

## Architecture

### Tech Stack

- **CLI**: Click framework
- **Web UI**: Streamlit
- **Music Processing**: oemer (OMR), music21 (MusicXML/MIDI), midi2audio (FluidSynth)
- **APIs**: SunoAPI (music generation), Gemini (LLM operations)
- **PDF**: pdf2image + Poppler

### Pipeline Overview

#### Case 1: Idea → Music
```
User Input (prompt + style)
  → SunoAPI Text Generation
  → Poll for Completion
  → Download Audio
```

#### Case 2: Lyrics → Music
```
User Input (lyrics + style)
  → [Optional] Gemini Title Generation
  → SunoAPI Lyrics Mode
  → Poll & Download
```

#### Case 3: Score → Music
```
PDF/Image
  → PDF to Images
  → OMR (oemer) → MusicXML
  → Extract Melody → MIDI
  → Render MIDI → Demo Audio
  → Extract Lyrics (MusicXML or Gemini Vision)
  → Structure Lyrics (Gemini)
  → Upload Demo to Suno
  → SunoAPI Cover Mode
  → Poll & Download Final Audio
```

## Development

### Running Tests

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest tests/ --cov=musicgen --cov-report=html

# Run specific test file
pytest tests/test_case1.py -v
```

### Code Quality

```bash
# Format code
black musicgen/

# Lint
ruff check musicgen/

# Type check
mypy musicgen/
```

## Troubleshooting

### Common Issues

**1. "SUNO_API_KEY not found"**
- Ensure `.env` file exists in the project root
- Verify API key is correctly set in `.env`

**2. "FluidSynth not found"**
```bash
# macOS
brew install fluidsynth

# Ubuntu
sudo apt-get install fluidsynth
```

**3. "OMR failed to detect staves"**
- Ensure image quality is at least 300 DPI
- Try converting PDF at higher DPI: `--dpi 600`
- Verify sheet music is clearly visible

**4. "Gemini API quota exceeded"**
- Check your Gemini API quota at [Google AI Studio](https://ai.google.dev/)
- Wait and retry, or upgrade your quota

**5. Timeout errors**
- Increase timeout: `--timeout 1800`
- Check network connectivity
- Generation may still complete - check SunoAPI dashboard

### Getting Help

- Check `error.json` in the run directory for detailed error info
- Run with `--verbose` flag for debug logs
- Review [requirements.md](requirements.md) for detailed specifications

## Project Structure

```
musicgen/
├── cli/              # Command-line interface
├── ui/               # Streamlit web interface
├── core/             # Pipeline implementations
├── clients/          # SunoAPI and Gemini clients
├── processing/       # Music processing modules (OMR, MIDI, etc.)
├── utils/            # Utilities (storage, logging, errors)
└── models/           # Data models (Pydantic)
```

## Implementation Status

✅ **Completed Foundation**:
- Project structure and configuration
- Data models (inputs, outputs, metadata)
- Error handling and logging
- Storage management
- Requirements and documentation

🚧 **To Be Implemented** (refer to plan file):
- API clients (Suno, Gemini)
- Pipeline implementations (Cases 1-3)
- Processing modules (OMR, MIDI, PDF)
- CLI commands
- Streamlit UI

See [implementation plan](/Users/chanwoosong/.claude/plans/linear-conjuring-giraffe.md) for details.

## License

MIT License

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## Acknowledgments

- [SunoAPI](https://suno.ai/) - Music generation
- [Google Gemini](https://ai.google.dev/) - LLM capabilities
- [oemer](https://github.com/BreezeWhite/oemer) - Optical Music Recognition
- [music21](https://web.mit.edu/music21/) - Music analysis library
- [FluidSynth](https://www.fluidsynth.org/) - MIDI synthesis

## Security

- Never commit `.env` files or API keys
- API keys are sanitized from logs
- Review `.gitignore` before committing

## Contact

For issues and questions:
- GitHub Issues: [github.com/yourusername/musicgen/issues](https://github.com/yourusername/musicgen/issues)
- Email: your.email@example.com
