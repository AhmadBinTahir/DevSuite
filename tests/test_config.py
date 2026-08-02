from __future__ import annotations

import json

from devsuite.config import DEFAULT_CONFIG, ConfigManager


def test_new_config_is_created_and_independent(tmp_path):
    path = tmp_path / "config.json"
    manager = ConfigManager(path)
    config = manager.load()
    assert path.exists()
    assert config["mode"] == DEFAULT_CONFIG["mode"]
    config["mode"] = "minimal"
    assert DEFAULT_CONFIG["mode"] == "pro"


def test_partial_config_is_migrated_without_losing_custom_keys(tmp_path):
    path = tmp_path / "config.json"
    path.write_text(json.dumps({"mode": "minimal", "custom": {"enabled": True}, "ui": {"theme": "light"}}), encoding="utf-8")
    config = ConfigManager(path).load()
    assert config["mode"] == "minimal"
    assert config["custom"]["enabled"] is True
    assert config["ui"]["theme"] == "light"
    assert "accent" in config["ui"]


def test_invalid_config_falls_back_without_overwriting(tmp_path):
    path = tmp_path / "config.json"
    path.write_text("{broken", encoding="utf-8")
    manager = ConfigManager(path)
    config = manager.load()
    assert config["mode"] == "pro"
    assert manager.volatile is True
    assert path.read_text(encoding="utf-8") == "{broken"
