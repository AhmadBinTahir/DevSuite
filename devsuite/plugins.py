from __future__ import annotations

import importlib.util
import logging
from abc import ABC, abstractmethod
from pathlib import Path
from types import ModuleType

from devsuite.models import ToolDefinition, ToolState, VerificationResult
from devsuite.registry import ToolRegistry

LOGGER = logging.getLogger(__name__)


class DevToolPlugin(ABC):
    name: str

    @abstractmethod
    def definition(self) -> ToolDefinition:
        raise NotImplementedError

    @abstractmethod
    def detect(self) -> ToolState:
        raise NotImplementedError

    @abstractmethod
    def install(self) -> list[str]:
        raise NotImplementedError

    @abstractmethod
    def verify(self) -> VerificationResult:
        raise NotImplementedError

    @abstractmethod
    def configure(self, options: dict) -> None:
        raise NotImplementedError


def _load_module(file_path: Path) -> ModuleType | None:
    spec = importlib.util.spec_from_file_location(file_path.stem, file_path)
    if spec is None or spec.loader is None:
        return None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_plugins(registry: ToolRegistry, plugins_dir: Path | None = None) -> list[str]:
    loaded: list[str] = []
    folder = plugins_dir or (Path(__file__).resolve().parent.parent / "plugins")
    if not folder.exists():
        return loaded

    for plugin_file in folder.glob("*.py"):
        try:
            module = _load_module(plugin_file)
            if not module:
                continue
            register_fn = getattr(module, "register_plugin", None)
            if callable(register_fn):
                register_fn(registry)
                loaded.append(plugin_file.name)
        except Exception:  # noqa: BLE001 - a third-party plugin must not crash the app
            LOGGER.exception("Could not load plugin %s", plugin_file)
    return loaded

