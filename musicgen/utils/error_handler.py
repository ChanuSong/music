"""Error handling utilities and custom exceptions."""
import traceback
from pathlib import Path
from typing import Optional
import logging


class PipelineError(Exception):
    """Base exception for pipeline errors."""

    def __init__(
        self,
        stage: str,
        message: str,
        original_error: Optional[Exception] = None
    ):
        self.stage = stage
        self.message = message
        self.original_error = original_error
        super().__init__(f"[{stage}] {message}")


class OMRError(PipelineError):
    """Error during Optical Music Recognition."""

    def __init__(self, message: str, original_error: Optional[Exception] = None):
        super().__init__("omr", message, original_error)


class SunoAPIError(PipelineError):
    """Error during SunoAPI interaction."""

    def __init__(self, message: str, original_error: Optional[Exception] = None):
        super().__init__("suno_api", message, original_error)


class GeminiAPIError(PipelineError):
    """Error during Gemini API interaction."""

    def __init__(self, message: str, original_error: Optional[Exception] = None):
        super().__init__("gemini_api", message, original_error)


class PDFProcessingError(PipelineError):
    """Error during PDF processing."""

    def __init__(self, message: str, original_error: Optional[Exception] = None):
        super().__init__("pdf_processing", message, original_error)


class MIDIProcessingError(PipelineError):
    """Error during MIDI processing."""

    def __init__(self, message: str, original_error: Optional[Exception] = None):
        super().__init__("midi_processing", message, original_error)


class LyricsExtractionError(PipelineError):
    """Error during lyrics extraction."""

    def __init__(self, message: str, original_error: Optional[Exception] = None):
        super().__init__("lyrics_extraction", message, original_error)


def handle_pipeline_error(
    error: Exception,
    run_dir: Path,
    logger: logging.Logger,
    stage: Optional[str] = None
) -> dict:
    """
    Handle pipeline error by logging and creating error metadata.

    Args:
        error: The exception that occurred
        run_dir: Run directory for saving error information
        logger: Logger instance
        stage: Pipeline stage where error occurred

    Returns:
        Error metadata dictionary
    """
    # Get full traceback
    tb = traceback.format_exc()

    # Extract error details
    error_type = type(error).__name__
    error_message = str(error)

    if isinstance(error, PipelineError):
        stage = error.stage
        if error.original_error:
            error_type = f"{error_type} (caused by {type(error.original_error).__name__})"

    # Log the error
    logger.error(
        f"Pipeline failed at stage '{stage}': {error_message}",
        exc_info=True
    )

    # Create error metadata
    error_metadata = {
        "error_type": error_type,
        "error_message": error_message,
        "failed_stage": stage,
        "traceback": tb,
        "recovery_suggestions": get_recovery_suggestions(error, stage),
    }

    return error_metadata


def get_recovery_suggestions(error: Exception, stage: Optional[str] = None) -> list:
    """Get recovery suggestions based on error type and stage."""
    suggestions = []

    if isinstance(error, OMRError):
        suggestions = [
            "Check if the image quality is sufficient (minimum 300 DPI recommended)",
            "Try converting PDF at higher DPI using --dpi flag",
            "Ensure the sheet music is clearly visible and not blurry",
            "Consider using alternative OMR tool (audiveris) if oemer fails consistently",
            "Verify that the image contains standard musical notation",
        ]

    elif isinstance(error, SunoAPIError):
        suggestions = [
            "Verify that your SUNO_API_KEY is valid and not expired",
            "Check if you have sufficient API credits",
            "Try increasing the timeout value with --timeout flag",
            "Check SunoAPI service status",
            "Review the API response in logs for specific error codes",
        ]

    elif isinstance(error, GeminiAPIError):
        suggestions = [
            "Verify that your GEMINI_API_KEY is valid",
            "Check Gemini API quota and rate limits",
            "Try again after a brief wait (rate limiting)",
            "Ensure the input size is within Gemini's limits",
            "Check Google AI Studio for service status",
        ]

    elif isinstance(error, PDFProcessingError):
        suggestions = [
            "Verify that the PDF file is not corrupted",
            "Try opening the PDF in a viewer to confirm it's valid",
            "Check if poppler-utils is properly installed",
            "Try using a different PDF or convert it using another tool first",
            "Ensure the PDF is not password-protected",
        ]

    elif isinstance(error, MIDIProcessingError):
        suggestions = [
            "Verify that FluidSynth is installed (brew install fluidsynth)",
            "Check if the MIDI file is valid",
            "Verify that the soundfont path is correct",
            "Try using a different soundfont",
            "Check system audio configuration",
        ]

    elif isinstance(error, LyricsExtractionError):
        suggestions = [
            "Check if the sheet music contains readable lyrics",
            "Try using higher quality images",
            "Verify Gemini API connectivity",
            "Consider manually creating a lyrics file",
        ]

    elif stage == "timeout":
        suggestions = [
            "The operation timed out. You can resume using the task_id",
            "Try increasing the timeout with --timeout flag",
            "Check network connectivity",
            "Generation may still complete - check SunoAPI dashboard",
        ]

    else:
        suggestions = [
            "Check the full error traceback in logs",
            "Verify all dependencies are installed correctly",
            "Try running with --verbose flag for more details",
            "Check the error.json file in the run directory",
        ]

    return suggestions
