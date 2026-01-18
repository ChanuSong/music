"""Logging configuration with API key sanitization."""
import logging
import re
import sys
from pathlib import Path
from typing import Optional
from pythonjsonlogger import jsonlogger


def sanitize_api_key(text: str) -> str:
    """Remove or mask API keys from log messages."""
    # Pattern for common API key formats
    patterns = [
        (r'(suno_api_key["\s:=]+)([A-Za-z0-9_-]{20,})', r'\1***REDACTED***'),
        (r'(gemini_api_key["\s:=]+)([A-Za-z0-9_-]{20,})', r'\1***REDACTED***'),
        (r'(sk_suno_)([A-Za-z0-9_-]+)', r'\1***'),
        (r'(AIzaSy)([A-Za-z0-9_-]+)', r'\1***'),
        (r'("api_key"\s*:\s*")([^"]+)(")', r'\1***REDACTED***\3'),
    ]

    sanitized = text
    for pattern, replacement in patterns:
        sanitized = re.sub(pattern, replacement, sanitized, flags=re.IGNORECASE)

    return sanitized


class SanitizingFormatter(logging.Formatter):
    """Custom formatter that sanitizes API keys from log messages."""

    def format(self, record: logging.LogRecord) -> str:
        """Format the log record and sanitize any API keys."""
        # Sanitize the message
        if hasattr(record, 'msg'):
            record.msg = sanitize_api_key(str(record.msg))

        # Sanitize arguments
        if hasattr(record, 'args') and record.args:
            record.args = tuple(
                sanitize_api_key(str(arg)) if isinstance(arg, str) else arg
                for arg in record.args
            )

        return super().format(record)


class ColoredFormatter(SanitizingFormatter):
    """Colored formatter for console output."""

    # ANSI color codes
    COLORS = {
        'DEBUG': '\033[36m',  # Cyan
        'INFO': '\033[32m',  # Green
        'WARNING': '\033[33m',  # Yellow
        'ERROR': '\033[31m',  # Red
        'CRITICAL': '\033[35m',  # Magenta
    }
    RESET = '\033[0m'

    def format(self, record: logging.LogRecord) -> str:
        """Format with colors if terminal supports it."""
        formatted = super().format(record)

        if sys.stdout.isatty():
            color = self.COLORS.get(record.levelname, '')
            return f"{color}{formatted}{self.RESET}"

        return formatted


def setup_logger(
    name: str,
    level: Optional[str] = None,
    log_file: Optional[Path] = None,
    verbose: bool = False,
) -> logging.Logger:
    """
    Setup a logger with sanitization and optional file output.

    Args:
        name: Logger name (usually module name)
        level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Optional file path for logging
        verbose: If True, use DEBUG level

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)

    # Determine log level
    if verbose:
        log_level = logging.DEBUG
    elif level:
        log_level = getattr(logging, level.upper(), logging.INFO)
    else:
        log_level = logging.INFO

    logger.setLevel(log_level)

    # Remove existing handlers to avoid duplicates
    logger.handlers.clear()

    # Console handler with colored output
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)

    console_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    console_formatter = ColoredFormatter(
        console_format,
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    # File handler with JSON output (if specified)
    if log_file:
        log_file.parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(log_level)

        # Use JSON formatter for file output
        json_formatter = jsonlogger.JsonFormatter(
            '%(asctime)s %(name)s %(levelname)s %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )

        # Wrap with sanitizing formatter
        class SanitizingJsonFormatter(SanitizingFormatter):
            def __init__(self):
                super().__init__()
                self.json_formatter = json_formatter

            def format(self, record):
                # First sanitize
                sanitized_record = super().format(record)
                # Then format as JSON
                record.msg = sanitized_record
                return self.json_formatter.format(record)

        file_handler.setFormatter(SanitizingJsonFormatter())
        logger.addHandler(file_handler)

    # Prevent propagation to root logger
    logger.propagate = False

    return logger


# Convenience function to get logger from config
def get_logger(name: str, verbose: bool = False) -> logging.Logger:
    """Get a logger using the global config."""
    from musicgen.config import get_config

    config = get_config()
    return setup_logger(
        name=name,
        level=config.log_level,
        log_file=config.log_file,
        verbose=verbose,
    )
