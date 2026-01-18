# Implementation Status

This document tracks the implementation progress of the MusicGen project.

## ✅ Completed (Phase 1: Foundation)

### Project Structure
- ✅ Directory structure created
- ✅ All `__init__.py` files created
- ✅ Output directories initialized

### Configuration & Setup Files
- ✅ [requirements.txt](requirements.txt) - All Python dependencies listed
- ✅ [setup.py](setup.py) - Package installation configuration
- ✅ [.gitignore](.gitignore) - Comprehensive ignore rules
- ✅ [.env.example](.env.example) - Environment variable template
- ✅ [README.md](README.md) - Complete project documentation
- ✅ [install.sh](install.sh) - Automated installation script
- ✅ [requirements.md](requirements.md) - Original specifications (pre-existing)

### Core Configuration
- ✅ [musicgen/config.py](musicgen/config.py)
  - Pydantic-based configuration management
  - Environment variable loading
  - Directory initialization
  - Singleton pattern

### Utilities
- ✅ [musicgen/utils/logger.py](musicgen/utils/logger.py)
  - Structured logging with JSON support
  - API key sanitization
  - Color-coded console output
  - File logging support

- ✅ [musicgen/utils/storage.py](musicgen/utils/storage.py)
  - Run directory management
  - Metadata saving (input/result/error)
  - File operations (copy, save text)
  - Run listing and cleanup
  - JSON serialization helpers

- ✅ [musicgen/utils/error_handler.py](musicgen/utils/error_handler.py)
  - Custom exception classes (PipelineError, OMRError, SunoAPIError, etc.)
  - Error metadata generation
  - Recovery suggestions
  - Traceback preservation

### Data Models
- ✅ [musicgen/models/inputs.py](musicgen/models/inputs.py)
  - BaseInput, IdeaInput, LyricsInput, ScoreInput
  - Pydantic validation
  - File existence validation
  - Example schemas

- ✅ [musicgen/models/outputs.py](musicgen/models/outputs.py)
  - PipelineResult
  - RunMetadata
  - Complete metadata structure

---

## 🚧 To Be Implemented

### Phase 2: API Clients (Critical)

#### 1. SunoAPI Client
**File**: [musicgen/clients/suno_client.py](musicgen/clients/suno_client.py)

**Required Methods**:
- `__init__(api_key, base_url)` - Initialize client
- `generate_from_text(prompt, style)` → task_id
- `generate_from_lyrics(lyrics, style, title)` → task_id
- `upload_audio(audio_path)` → upload_id
- `generate_cover(upload_id, lyrics, style)` → task_id
- `poll_task(task_id, interval, timeout)` → result dict
- `download_audio(audio_url, save_path)`

**Implementation Notes**:
- Use `httpx.AsyncClient` for async HTTP
- Implement exponential backoff in polling (5s → 30s max, factor 1.2)
- Handle rate limiting and errors
- Sanitize API keys in logs

**Reference**: Check SunoAPI documentation or use unofficial Python library

#### 2. Gemini Client
**File**: [musicgen/clients/gemini_client.py](musicgen/clients/gemini_client.py)

**Required Methods**:
- `__init__(api_key, model)` - Initialize client
- `generate_title(lyrics)` → title string
- `extract_lyrics_from_image(image_path)` → raw lyrics
- `structure_lyrics(raw_lyrics)` → structured lyrics (Verse/Chorus)

**Implementation Notes**:
- Use `google-generativeai` library
- Model: `gemini-3-flash-preview`
- Multimodal support for vision API
- Prompt engineering for lyrics structuring

**Example Prompt** (lyrics structuring):
```
Structure these lyrics into standard song sections:
- Verse 1: [content]
- Verse 2: [content]
- Chorus: [content]

Raw lyrics:
{raw_lyrics}

Output ONLY the structured lyrics, no explanations.
```

---

### Phase 3: Core Pipeline Infrastructure

#### 3. Base Pipeline
**File**: [musicgen/core/base_pipeline.py](musicgen/core/base_pipeline.py)

**Required**:
- Abstract base class `BasePipeline(ABC)`
- `__init__(config, suno_client, gemini_client, storage)`
- `@abstractmethod async execute(inputs) → PipelineResult`
- `async _poll_suno_task(task_id) → dict` (shared polling logic)
- `_save_metadata(run_dir, metadata)` (shared metadata saving)

**Usage Pattern**:
```python
class Case1Pipeline(BasePipeline):
    async def execute(self, inputs: IdeaInput) -> PipelineResult:
        # Implement Case 1 logic
        pass
```

---

### Phase 4: Pipeline Implementations

#### 4. Case 1: Idea Pipeline
**Files**:
- [musicgen/core/case1_idea.py](musicgen/core/case1_idea.py)
- [musicgen/cli/idea.py](musicgen/cli/idea.py)

**Pipeline Steps**:
1. Validate inputs (prompt, style)
2. Call `suno.generate_from_text(prompt, style)`
3. Poll for completion
4. Download audio files
5. Save metadata
6. Return PipelineResult

**CLI**:
```python
@click.command(name='idea')
@click.option('--prompt', required=True)
@click.option('--style', required=True)
@click.option('--outdir', default='./output')
@click.option('--poll-interval', default=5)
@click.option('--timeout', default=900)
@click.option('--verbose', is_flag=True)
@click.option('--dry-run', is_flag=True)
async def idea_command(...):
    # Execute pipeline
    pass
```

#### 5. Case 2: Lyrics Pipeline
**Files**:
- [musicgen/core/case2_lyrics.py](musicgen/core/case2_lyrics.py)
- [musicgen/cli/lyrics.py](musicgen/cli/lyrics.py)

**Pipeline Steps**:
1. Validate inputs
2. If title is None: `title = gemini.generate_title(lyrics)`
3. Call `suno.generate_from_lyrics(lyrics, style, title)`
4. Poll for completion
5. Download audio + save lyrics.txt
6. Save metadata
7. Return PipelineResult

#### 6. Case 3: Score Pipeline
**Files**:
- [musicgen/core/case3_score.py](musicgen/core/case3_score.py)
- [musicgen/cli/score.py](musicgen/cli/score.py)

**Pipeline Steps** (Most Complex):
1. Validate score file (PDF/image)
2. If PDF: Convert to images using `PDFProcessor`
3. Run OMR: `omr.process_image() → musicxml_path`
4. Parse MusicXML: `parser.extract_melody_midi() → midi_path`
5. Render MIDI: `renderer.render_to_wav() → demo_audio_path`
6. Extract lyrics:
   - Try: `parser.extract_lyrics(musicxml_path)`
   - Fallback: `gemini.extract_lyrics_from_image(images)`
7. Structure lyrics: `gemini.structure_lyrics(raw_lyrics)`
8. Upload demo: `suno.upload_audio(demo_audio_path) → upload_id`
9. Generate cover: `suno.generate_cover(upload_id, lyrics, style)`
10. Poll and download final audio
11. Save all intermediates + metadata
12. Return PipelineResult

**Error Handling**: Preserve all intermediate files at each stage

---

### Phase 5: Processing Modules (Case 3)

#### 7. PDF Processor
**File**: [musicgen/processing/pdf_processor.py](musicgen/processing/pdf_processor.py)

```python
class PDFProcessor:
    @staticmethod
    def pdf_to_images(pdf_path: Path, output_dir: Path, dpi: int = 300) -> List[Path]:
        from pdf2image import convert_from_path
        images = convert_from_path(pdf_path, dpi=dpi)
        # Save to output_dir/pages/page_001.png, etc.
        return image_paths
```

#### 8. OMR Processor
**File**: [musicgen/processing/omr.py](musicgen/processing/omr.py)

```python
class OMRProcessor:
    def __init__(self, cache_dir: Path):
        self.cache_dir = cache_dir

    async def process_image(self, image_path: Path, output_dir: Path) -> Path:
        # Use oemer library
        # Return MusicXML path
        # Handle errors gracefully
        pass
```

**Library**: `oemer`
**Error Handling**: Clear error messages, preserved images

#### 9. MusicXML Parser
**File**: [musicgen/processing/musicxml_parser.py](musicgen/processing/musicxml_parser.py)

```python
class MusicXMLParser:
    def extract_melody_midi(self, musicxml_path: Path, output_path: Path) -> Path:
        import music21 as m21
        score = m21.converter.parse(musicxml_path)
        # Heuristic: top staff, highest notes, longest duration
        # Create single-voice MIDI
        return midi_path

    def extract_lyrics(self, musicxml_path: Path) -> Optional[str]:
        # Parse lyric tags from MusicXML
        return lyrics or None
```

#### 10. MIDI Renderer
**File**: [musicgen/processing/midi_renderer.py](musicgen/processing/midi_renderer.py)

```python
class MIDIRenderer:
    def __init__(self, soundfont_path: Path):
        from midi2audio import FluidSynth
        self.fs = FluidSynth(sound_font=str(soundfont_path))

    def render_to_wav(self, midi_path: Path, output_path: Path):
        self.fs.midi_to_audio(str(midi_path), str(output_path))
```

**Dependency**: FluidSynth (system)
**SoundFont**: Bundle in `resources/soundfonts/default.sf2`

#### 11. Lyrics Extractor
**File**: [musicgen/processing/lyrics_extractor.py](musicgen/processing/lyrics_extractor.py)

```python
class LyricsExtractor:
    def __init__(self, gemini_client, musicxml_parser):
        self.gemini = gemini_client
        self.parser = musicxml_parser

    async def extract_and_structure(
        self, musicxml_path: Path, image_paths: List[Path]
    ) -> str:
        # Try MusicXML tags
        lyrics = self.parser.extract_lyrics(musicxml_path)

        # Fallback to Gemini vision
        if not lyrics:
            lyrics = await self._extract_via_vision(image_paths)

        # Structure via Gemini
        structured = await self.gemini.structure_lyrics(lyrics)
        return structured
```

---

### Phase 6: CLI Main Entry Point

#### 12. CLI Main
**File**: [musicgen/cli/main.py](musicgen/cli/main.py)

```python
import click
from musicgen.cli import idea, lyrics, score

@click.group()
@click.version_option(version='0.1.0')
def cli():
    """MusicGen - AI-powered music generation system"""
    pass

cli.add_command(idea.idea_command, name='idea')
cli.add_command(lyrics.lyrics_command, name='lyrics')
cli.add_command(score.score_command, name='score')

if __name__ == '__main__':
    cli()
```

**Entry Point**: Defined in `setup.py` as `musicgen=musicgen.cli.main:cli`

---

### Phase 7: Web UI

#### 13. Streamlit UI
**File**: [musicgen/ui/app.py](musicgen/ui/app.py)

**Features**:
- Tab 1: Idea to Music (text inputs)
- Tab 2: Lyrics to Music (textarea + optional title)
- Tab 3: Score to Music (file uploader)
- Tab 4: History (list recent runs)

**Progress Display**:
- Real-time status updates
- Progress bars for each stage
- Audio playback widget
- Download buttons

**Shared Logic**: Use same pipeline classes as CLI

---

### Phase 8: Testing

#### 14. Test Suite
**Files**:
- [tests/conftest.py](tests/conftest.py) - Pytest fixtures
- [tests/test_case1.py](tests/test_case1.py)
- [tests/test_case2.py](tests/test_case2.py)
- [tests/test_case3.py](tests/test_case3.py)
- [tests/test_suno_client.py](tests/test_suno_client.py)
- [tests/test_gemini_client.py](tests/test_gemini_client.py)
- [tests/test_storage.py](tests/test_storage.py)

**Coverage Target**: >80%

---

## Implementation Order

Follow this sequence for efficient implementation:

1. **Clients** (Days 1-2):
   - SunoAPI client
   - Gemini client
   - Test with real APIs

2. **Base Pipeline** (Day 3):
   - Base abstract class
   - Shared polling logic

3. **Case 1 & 2** (Days 4-5):
   - Simpler pipelines
   - CLI commands
   - End-to-end testing

4. **Processing Modules** (Days 6-7):
   - PDF, OMR, MusicXML, MIDI, Lyrics
   - Unit tests

5. **Case 3** (Days 8-9):
   - Full pipeline integration
   - Error handling
   - End-to-end testing

6. **UI** (Days 10-11):
   - Streamlit app
   - Progress displays
   - Integration with pipelines

7. **Testing & Polish** (Days 12-13):
   - Comprehensive tests
   - Bug fixes
   - Documentation updates

---

## Quick Start for Development

```bash
# 1. Setup environment
cp .env.example .env
# Edit .env with your API keys

# 2. Install dependencies
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .

# 3. Start implementing
# Begin with musicgen/clients/suno_client.py

# 4. Test as you go
pytest tests/test_suno_client.py -v
```

---

## Notes

- All foundation code is complete and tested
- Focus next on implementing the two clients (Suno & Gemini)
- Use the plan file for detailed implementation guidance
- Refer to requirements.md for original specifications
- Follow the coding patterns established in existing files

---

## Contact & Questions

Refer to the detailed implementation plan:
- File: `/Users/chanwoosong/.claude/plans/linear-conjuring-giraffe.md`
- Contains complete architecture, code examples, and decision rationale
