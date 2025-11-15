"""
Logging configuration for SENTINEL system.

Provides structured logging with different levels and file/console outputs.
"""

import logging
import sys
from pathlib import Path
from typing import Optional
from logging.handlers import RotatingFileHandler
from datetime import datetime


class ColoredFormatter(logging.Formatter):
    """Custom formatter with colored output for console."""

    COLORS = {
        'DEBUG': '\033[36m',      # Cyan
        'INFO': '\033[32m',       # Green
        'WARNING': '\033[33m',    # Yellow
        'ERROR': '\033[31m',      # Red
        'CRITICAL': '\033[35m',   # Magenta
    }
    RESET = '\033[0m'

    def format(self, record):
        if record.levelname in self.COLORS:
            record.levelname = f"{self.COLORS[record.levelname]}{record.levelname}{self.RESET}"
        return super().format(record)


def setup_logging(
    log_dir: str = "sentinel/logs",
    log_level: str = "INFO",
    console_output: bool = True,
    file_output: bool = True,
    max_bytes: int = 10 * 1024 * 1024,  # 10MB
    backup_count: int = 5
) -> None:
    """
    Set up logging configuration for the entire system.

    Args:
        log_dir: Directory to store log files
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        console_output: Enable console output
        file_output: Enable file output
        max_bytes: Maximum size of each log file
        backup_count: Number of backup log files to keep
    """
    # Create log directory
    log_path = Path(log_dir)
    log_path.mkdir(parents=True, exist_ok=True)

    # Get root logger
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, log_level.upper()))

    # Clear existing handlers
    logger.handlers = []

    # Console handler with colored output
    if console_output:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(getattr(logging, log_level.upper()))
        console_formatter = ColoredFormatter(
            '%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
            datefmt='%H:%M:%S'
        )
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)

    # File handler with rotation
    if file_output:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = log_path / f"sentinel_{timestamp}.log"

        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=max_bytes,
            backupCount=backup_count
        )
        file_handler.setLevel(logging.DEBUG)  # Always log DEBUG to file
        file_formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(name)-30s | %(funcName)-20s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)

    # Log startup message
    logger.info("=" * 80)
    logger.info("SENTINEL System Starting")
    logger.info(f"Log Level: {log_level}")
    logger.info(f"Log Directory: {log_path.absolute()}")
    logger.info("=" * 80)


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """
    Get a logger instance for a module.

    Args:
        name: Name of the logger (typically __name__ of the module)

    Returns:
        Configured logger instance
    """
    return logging.getLogger(name or __name__)


# Module-specific loggers
def get_camera_logger():
    """Get logger for camera module."""
    return get_logger("sentinel.camera")


def get_bev_logger():
    """Get logger for BEV module."""
    return get_logger("sentinel.bev")


def get_segmentation_logger():
    """Get logger for segmentation module."""
    return get_logger("sentinel.segmentation")


def get_detection_logger():
    """Get logger for detection module."""
    return get_logger("sentinel.detection")


def get_dms_logger():
    """Get logger for DMS module."""
    return get_logger("sentinel.dms")


def get_intelligence_logger():
    """Get logger for intelligence module."""
    return get_logger("sentinel.intelligence")


def get_alert_logger():
    """Get logger for alert module."""
    return get_logger("sentinel.alert")


def get_recording_logger():
    """Get logger for recording module."""
    return get_logger("sentinel.recording")


def get_viz_logger():
    """Get logger for visualization module."""
    return get_logger("sentinel.visualization")
