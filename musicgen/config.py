"""Configuration management using pydantic-settings."""
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Config(BaseSettings):
    """Application configuration loaded from environment variables."""

    # === Required API Keys ===
    suno_api_key: str
    gemini_api_key: str

    # === API Endpoints ===
    suno_api_base_url: str = "https://api.suno.ai/v1"
    suno_upload_base_url: str = "https://upload.suno.ai/v1"

    # === Gemini Configuration ===
    gemini_model: str = "gemini-3-flash-preview"

    # === Paths ===
    output_dir: Path = Path("./output")
    omr_cache_dir: Path = Path.home() / ".cache" / "musicgen_omr"
    soundfont_path: Optional[Path] = None

    # === Execution Defaults ===
    default_poll_interval: int = 5
    default_timeout: int = 900

    # === Logging ===
    log_level: str = "INFO"
    log_file: Optional[Path] = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    def __init__(self, **kwargs):
        """Initialize config and create necessary directories."""
        super().__init__(**kwargs)

        # Ensure output directory exists
        self.output_dir.mkdir(parents=True, exist_ok=True)
        (self.output_dir / "runs").mkdir(parents=True, exist_ok=True)

        # Ensure OMR cache directory exists
        self.omr_cache_dir.mkdir(parents=True, exist_ok=True)

        # Create logs directory if log file is specified
        if self.log_file:
            self.log_file.parent.mkdir(parents=True, exist_ok=True)


# Singleton instance
_config: Optional[Config] = None


def get_config() -> Config:
    """Get or create the singleton config instance."""
    global _config
    if _config is None:
        _config = Config()
    return _config


def reload_config() -> Config:
    """Force reload of configuration (useful for testing)."""
    global _config
    _config = Config()
    return _config
