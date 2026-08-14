"""
Centralized logging configuration for the PII Redaction Tool.

Provides dual-handler logging: formatted Rich output for interactive CLI terminals
and structured text logging for persistent audit trails.
"""

import logging
import sys
from pathlib import Path
from typing import Optional
from rich.logging import RichHandler


def get_logger(name: str = "pii_redactor", log_file: Optional[str] = "pii_redaction.log", level: str = "INFO") -> logging.Logger:
    """
    Constructs and configures a Logger instance with Rich console formatting
    and file output.

    Args:
        name: Name of the logger module.
        log_file: Path to the log file (optional).
        level: Logging severity string ("DEBUG", "INFO", "WARNING", "ERROR").

    Returns:
        Configured logging.Logger instance.
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    
    # Avoid adding duplicate handlers if logger is already configured
    if logger.handlers:
        return logger

    # Rich Console Handler
    console_handler = RichHandler(
        rich_tracebacks=True,
        show_path=False,
        markup=True,
    )
    console_handler.setLevel(getattr(logging, level.upper(), logging.INFO))
    console_formatter = logging.Formatter("%(message)s", datefmt="[%X]")
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    # File Handler
    if log_file:
        log_path = Path(log_file)
        file_handler = logging.FileHandler(log_path, mode="a", encoding="utf-8")
        file_handler.setLevel(logging.DEBUG)  # Always log detailed DEBUG to file
        file_formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s"
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)

    return logger
