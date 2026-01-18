"""Output data models for pipelines."""
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Literal
from pydantic import BaseModel, Field


class PipelineResult(BaseModel):
    """Result model for pipeline execution."""

    run_id: str = Field(..., description="Unique run identifier")
    case: str = Field(..., description="Pipeline case (idea/lyrics/score)")
    status: Literal["SUCCESS", "FAILED", "TIMEOUT"] = Field(..., description="Execution status")
    run_dir: Path = Field(..., description="Directory containing all output files")

    audio_files: List[Path] = Field(default_factory=list, description="Generated audio files")
    metadata_path: Path = Field(..., description="Path to metadata JSON file")

    error: Optional[str] = Field(None, description="Error message if failed")

    # Case 3 specific
    intermediate_files: Optional[Dict[str, Path]] = Field(
        None,
        description="Intermediate processing files (Case 3 only)"
    )

    timestamp_start: datetime = Field(..., description="Execution start time")
    timestamp_end: Optional[datetime] = Field(None, description="Execution end time")
    execution_time_seconds: Optional[float] = Field(None, description="Total execution time")

    model_config = {"json_schema_extra": {
        "examples": [{
            "run_id": "20260118_143022_idea_a1b2c3d4",
            "case": "idea",
            "status": "SUCCESS",
            "run_dir": "/Users/user/music/output/runs/20260118_143022_idea_a1b2c3d4",
            "audio_files": [
                "/Users/user/music/output/runs/20260118_143022_idea_a1b2c3d4/final_track_1.mp3",
                "/Users/user/music/output/runs/20260118_143022_idea_a1b2c3d4/final_track_2.mp3"
            ],
            "metadata_path": "/Users/user/music/output/runs/20260118_143022_idea_a1b2c3d4/result.json",
            "error": None,
            "intermediate_files": None,
            "timestamp_start": "2026-01-18T14:30:22",
            "timestamp_end": "2026-01-18T14:32:15",
            "execution_time_seconds": 113.5
        }]
    }}


class RunMetadata(BaseModel):
    """Metadata for a pipeline run."""

    run_id: str
    case: str
    timestamp_start: datetime
    timestamp_end: Optional[datetime] = None
    status: str

    user_inputs: Dict = Field(default_factory=dict, description="User-provided inputs")
    derived_inputs: Optional[Dict] = Field(None, description="Derived/generated inputs")

    suno_data: Optional[Dict] = Field(None, description="SunoAPI interaction data")
    gemini_data: Optional[Dict] = Field(None, description="Gemini API interaction data")

    file_paths: Dict[str, str] = Field(default_factory=dict, description="Relative file paths")

    execution_time_seconds: Optional[float] = None
    error: Optional[Dict] = Field(None, description="Error details if failed")

    model_config = {"json_schema_extra": {
        "examples": [{
            "run_id": "20260118_143022_idea_a1b2c3d4",
            "case": "idea",
            "timestamp_start": "2026-01-18T14:30:22",
            "timestamp_end": "2026-01-18T14:32:15",
            "status": "SUCCESS",
            "user_inputs": {
                "prompt": "A happy summer song",
                "style": "Pop"
            },
            "derived_inputs": None,
            "suno_data": {
                "task_id": "suno_12345678",
                "track_ids": ["track_1", "track_2"],
                "polling_attempts": 5,
                "total_wait_seconds": 95.3
            },
            "gemini_data": None,
            "file_paths": {
                "audio_1": "final_track_1.mp3",
                "audio_2": "final_track_2.mp3",
                "metadata": "result.json"
            },
            "execution_time_seconds": 113.5,
            "error": None
        }]
    }}
