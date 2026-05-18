"""
ClipVault Configuration Management
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional


class Config:
    """Configuration manager for ClipVault"""
    
    DEFAULT_CONFIG = {
        "monitor": {
            "enabled": True,
            "interval": 0.5,  # seconds
            "max_history": 1000,
            "auto_clear_days": 30,
        },
        "storage": {
            "db_path": None,  # Will be set to default
            "export_dir": None,  # Will be set to default
        },
        "detection": {
            "sensitive_patterns": True,
            "alert_on_sensitive": True,
        },
        "tui": {
            "theme": "dark",
            "page_size": 20,
            "show_preview": True,
        },
        "shortcuts": {
            "up": "k",
            "down": "j",
            "search": "/",
            "copy": "c",
            "delete": "d",
            "quit": "q",
            "help": "h",
        },
    }
    
    def __init__(self, config_path: Optional[Path] = None):
        """Initialize configuration"""
        self.config_path = config_path or self._get_default_config_path()
        self.config: Dict[str, Any] = {}
        self._load_config()
    
    def _get_default_config_path(self) -> Path:
        """Get default configuration file path"""
        config_dir = Path.home() / ".config" / "clipvault"
        config_dir.mkdir(parents=True, exist_ok=True)
        return config_dir / "config.json"
    
    def _get_default_db_path(self) -> Path:
        """Get default database path"""
        data_dir = Path.home() / ".local" / "share" / "clipvault"
        data_dir.mkdir(parents=True, exist_ok=True)
        return data_dir / "clipboard.db"
    
    def _get_default_export_dir(self) -> Path:
        """Get default export directory"""
        export_dir = Path.home() / "Downloads" / "clipvault_exports"
        export_dir.mkdir(parents=True, exist_ok=True)
        return export_dir
    
    def _load_config(self) -> None:
        """Load configuration from file"""
        # Start with defaults
        self.config = self.DEFAULT_CONFIG.copy()
        
        # Set default paths
        self.config["storage"]["db_path"] = str(self._get_default_db_path())
        self.config["storage"]["export_dir"] = str(self._get_default_export_dir())
        
        # Load from file if exists
        if self.config_path.exists():
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    user_config = json.load(f)
                    self._merge_config(user_config)
            except (json.JSONDecodeError, IOError):
                pass
    
    def _merge_config(self, user_config: Dict[str, Any]) -> None:
        """Merge user configuration with defaults"""
        def merge(base: dict, update: dict) -> dict:
            for key, value in update.items():
                if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                    base[key] = merge(base[key], value)
                else:
                    base[key] = value
            return base
        
        merge(self.config, user_config)
    
    def save(self) -> None:
        """Save configuration to file"""
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, "w", encoding="utf-8") as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by dot-notation key"""
        keys = key.split(".")
        value = self.config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value
    
    def set(self, key: str, value: Any) -> None:
        """Set configuration value by dot-notation key"""
        keys = key.split(".")
        config = self.config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value
    
    @property
    def db_path(self) -> Path:
        """Get database path"""
        return Path(self.config["storage"]["db_path"])
    
    @property
    def export_dir(self) -> Path:
        """Get export directory"""
        return Path(self.config["storage"]["export_dir"])
    
    @property
    def max_history(self) -> int:
        """Get maximum history items"""
        return self.config["monitor"]["max_history"]
    
    @property
    def monitor_interval(self) -> float:
        """Get monitor interval in seconds"""
        return self.config["monitor"]["interval"]
    
    @property
    def page_size(self) -> int:
        """Get TUI page size"""
        return self.config["tui"]["page_size"]


# Global config instance
_config: Optional[Config] = None


def get_config() -> Config:
    """Get global configuration instance"""
    global _config
    if _config is None:
        _config = Config()
    return _config
