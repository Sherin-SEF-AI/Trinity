"""
SENTINEL - Smart Environment & Driver Intelligence System

A contextual safety intelligence platform for vehicles that combines 360° Bird's Eye View
perception, multi-camera sensor fusion, and driver monitoring.
"""

__version__ = "1.0.0"
__author__ = "Sherin-SEF-AI"

from sentinel.core.config import ConfigManager
from sentinel.core.logger import get_logger

__all__ = ["ConfigManager", "get_logger", "__version__"]
