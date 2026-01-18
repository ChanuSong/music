"""Input data models for pipelines."""
from pathlib import Path
from typing import Optional
from pydantic import BaseModel, Field, field_validator


class BaseInput(BaseModel):
    """Base input model for all pipelines."""

    style: str = Field(..., min_length=1, description="Musical style/genre")
    verbose: bool = Field(default=False, description="Enable verbose logging")
    dry_run: bool = Field(default=False, description="Validate without API calls")


class IdeaInput(BaseInput):
    """Input model for Case 1: Idea to music generation."""

    prompt: str = Field(..., min_length=1, description="Musical idea/concept")

    model_config = {"json_schema_extra": {
        "examples": [{
            "prompt": "A melancholic piano piece about autumn rain",
            "style": "Classical",
            "verbose": False,
            "dry_run": False,
        }]
    }}


class LyricsInput(BaseInput):
    """Input model for Case 2: Lyrics to music generation."""

    lyrics: str = Field(..., min_length=1, description="Song lyrics")
    title: Optional[str] = Field(None, description="Song title (auto-generated if not provided)")

    model_config = {"json_schema_extra": {
        "examples": [{
            "lyrics": "Verse 1:\nIn the morning light...\n\nChorus:\nWe dance together...",
            "style": "Pop",
            "title": "Morning Dance",
            "verbose": False,
            "dry_run": False,
        }]
    }}


class ScoreInput(BaseInput):
    """Input model for Case 3: Sheet music to music generation."""

    score_file: Path = Field(..., description="Path to PDF or image file")

    @field_validator('score_file')
    @classmethod
    def validate_file_exists(cls, v: Path) -> Path:
        """Validate that the file exists and is supported format."""
        if not v.exists():
            raise ValueError(f"File not found: {v}")

        if not v.is_file():
            raise ValueError(f"Path is not a file: {v}")

        supported_extensions = {'.pdf', '.png', '.jpg', '.jpeg'}
        if v.suffix.lower() not in supported_extensions:
            raise ValueError(
                f"Unsupported file type: {v.suffix}. "
                f"Supported: {', '.join(supported_extensions)}"
            )

        return v

    model_config = {"json_schema_extra": {
        "examples": [{
            "score_file": "/path/to/sheet_music.pdf",
            "style": "Jazz",
            "verbose": False,
            "dry_run": False,
        }]
    }}
