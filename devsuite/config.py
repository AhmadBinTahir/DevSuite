from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from devsuite.models import InstallMode


DEFAULT_CONFIG: dict[str, Any] = {
    "mode": InstallMode.PRO.value,
    "auto_fix": True,
    "approval_per_tool": True,
    "sandbox_risky": True,
    "ui": {
        "theme": "obsidian",
        "accent": "#7c5cff",
        "font_scale": 1.0,
        "compact_mode": False,
        "show_animations": True,
    },
    "tools": {
        "nodejs": {"version": "latest", "package_manager": "npm", "global_packages": ["typescript", "nodemon"]},
        "python": {"version": "latest", "venv_default": True, "package_presets": ["requests", "pytest"]},
        "php": {"version": "latest", "composer_global_packages": ["laravel/installer"]},
        "composer": {"preferred_mirror": "packagist"},
        "mysql": {"version": "latest", "port": 3306},
        "postgresql": {"version": "latest", "port": 5432},
        "docker": {"wsl_integration": True, "kubernetes": False, "resources": {"cpus": 2, "memory_gb": 4}},
        "git": {"default_branch": "main"},
    },
}


def _clone(value: dict[str, Any]) -> dict[str, Any]:
    return json.loads(json.dumps(value))


def _deep_merge(defaults: dict[str, Any], value: dict[str, Any]) -> dict[str, Any]:
    """Return a migrated config without discarding user-defined keys."""
    result = _clone(defaults)
    for key, item in value.items():
        if isinstance(item, dict) and isinstance(result.get(key), dict):
            result[key] = _deep_merge(result[key], item)
        else:
            result[key] = item
    return result


def default_config_path() -> Path:
    override = os.environ.get("DEVSUITE_CONFIG")
    if override:
        return Path(override).expanduser()
    if os.name == "nt":
        base = Path(os.environ.get("APPDATA", Path.home()))
        return base / "DevSuite" / "config.json"
    base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return base / "devsuite" / "config.json"


class ConfigManager:
    def __init__(self, config_path: Path | None = None) -> None:
        self.config_path = config_path or default_config_path()
        self.last_error: str | None = None
        self.volatile = False

    def load(self) -> dict[str, Any]:
        if not self.config_path.exists():
            config = _clone(DEFAULT_CONFIG)
            try:
                self.save(config)
            except OSError as exc:
                # Read-only and portable environments should still be usable.
                self.last_error = str(exc)
                self.volatile = True
            return config
        try:
            raw = json.loads(self.config_path.read_text(encoding="utf-8"))
            if not isinstance(raw, dict):
                raise ValueError("configuration root must be an object")
            return _deep_merge(DEFAULT_CONFIG, raw)
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            self.last_error = str(exc)
            self.volatile = True
            return _clone(DEFAULT_CONFIG)

    def save(self, config: dict[str, Any]) -> None:
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(config, indent=2, sort_keys=True) + "\n"
        temp_path = self.config_path.with_name(f".{self.config_path.name}.{os.getpid()}.tmp")
        try:
            with temp_path.open("w", encoding="utf-8") as stream:
                stream.write(payload)
                stream.flush()
                os.fsync(stream.fileno())
            temp_path.replace(self.config_path)
            self.last_error = None
            self.volatile = False
        except OSError:
            temp_path.unlink(missing_ok=True)
            raise

