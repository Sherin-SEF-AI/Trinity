"""Core infrastructure modules for SENTINEL system."""

from sentinel.core.config import ConfigManager
from sentinel.core.logger import get_logger, setup_logging
from sentinel.core.interfaces import (
    ICameraManager,
    IBEVGenerator,
    ISemanticSegmentor,
    IObjectDetector,
    IDMS,
    IContextualIntelligence,
    IAlertSystem,
    IScenarioRecorder
)

__all__ = [
    "ConfigManager",
    "get_logger",
    "setup_logging",
    "ICameraManager",
    "IBEVGenerator",
    "ISemanticSegmentor",
    "IObjectDetector",
    "IDMS",
    "IContextualIntelligence",
    "IAlertSystem",
    "IScenarioRecorder",
]
