"""
Configuration management for SENTINEL system.

Handles loading, saving, and accessing configuration parameters from YAML files.
"""

import yaml
from pathlib import Path
from typing import Any, Dict, Optional
from copy import deepcopy
import threading


class ConfigManager:
    """Thread-safe configuration manager for SENTINEL system."""

    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize configuration manager.

        Args:
            config_path: Path to main configuration file
        """
        self._config: Dict[str, Any] = {}
        self._lock = threading.RLock()
        self._config_path = Path(config_path) if config_path else None

        if config_path:
            self.load_config(config_path)

    def load_config(self, path: str) -> None:
        """
        Load configuration from YAML file.

        Args:
            path: Path to YAML configuration file
        """
        config_file = Path(path)

        if not config_file.exists():
            raise FileNotFoundError(f"Configuration file not found: {path}")

        with self._lock:
            with open(config_file, 'r') as f:
                self._config = yaml.safe_load(f)

            self._config_path = config_file

    def save_config(self, path: Optional[str] = None) -> None:
        """
        Save current configuration to YAML file.

        Args:
            path: Path to save configuration (uses loaded path if not specified)
        """
        save_path = Path(path) if path else self._config_path

        if not save_path:
            raise ValueError("No save path specified")

        # Ensure directory exists
        save_path.parent.mkdir(parents=True, exist_ok=True)

        with self._lock:
            with open(save_path, 'w') as f:
                yaml.dump(self._config, f, default_flow_style=False, sort_keys=False)

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value using dot notation.

        Args:
            key: Configuration key (e.g., 'cameras.interior.resolution')
            default: Default value if key not found

        Returns:
            Configuration value or default
        """
        with self._lock:
            keys = key.split('.')
            value = self._config

            try:
                for k in keys:
                    value = value[k]
                return deepcopy(value)
            except (KeyError, TypeError):
                return default

    def set(self, key: str, value: Any) -> None:
        """
        Set configuration value using dot notation.

        Args:
            key: Configuration key (e.g., 'cameras.interior.resolution')
            value: Value to set
        """
        with self._lock:
            keys = key.split('.')
            config = self._config

            # Navigate to parent
            for k in keys[:-1]:
                if k not in config:
                    config[k] = {}
                config = config[k]

            # Set value
            config[keys[-1]] = value

    def update(self, updates: Dict[str, Any]) -> None:
        """
        Update multiple configuration values.

        Args:
            updates: Dictionary of key-value pairs to update
        """
        with self._lock:
            for key, value in updates.items():
                self.set(key, value)

    def get_all(self) -> Dict[str, Any]:
        """Get complete configuration dictionary."""
        with self._lock:
            return deepcopy(self._config)

    def has(self, key: str) -> bool:
        """
        Check if configuration key exists.

        Args:
            key: Configuration key to check

        Returns:
            True if key exists, False otherwise
        """
        return self.get(key) is not None

    def merge(self, other_config: Dict[str, Any]) -> None:
        """
        Merge another configuration dictionary into current config.

        Args:
            other_config: Configuration dictionary to merge
        """
        with self._lock:
            self._merge_recursive(self._config, other_config)

    def _merge_recursive(self, base: Dict, update: Dict) -> None:
        """Recursively merge update dict into base dict."""
        for key, value in update.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._merge_recursive(base[key], value)
            else:
                base[key] = value

    def __getitem__(self, key: str) -> Any:
        """Dictionary-style access to configuration."""
        return self.get(key)

    def __setitem__(self, key: str, value: Any) -> None:
        """Dictionary-style setting of configuration."""
        self.set(key, value)

    def __contains__(self, key: str) -> bool:
        """Support 'in' operator."""
        return self.has(key)


# Global configuration instance
_global_config: Optional[ConfigManager] = None
_config_lock = threading.Lock()


def get_config() -> ConfigManager:
    """Get or create global configuration instance."""
    global _global_config

    if _global_config is None:
        with _config_lock:
            if _global_config is None:
                _global_config = ConfigManager()

    return _global_config


def init_config(config_path: str) -> ConfigManager:
    """
    Initialize global configuration from file.

    Args:
        config_path: Path to configuration file

    Returns:
        Global configuration instance
    """
    global _global_config

    with _config_lock:
        _global_config = ConfigManager(config_path)

    return _global_config
