from __future__ import annotations

import os
import platform
from pathlib import Path


class EnvironmentBuilder:
    def suggest_exports(self) -> list[str]:
        suggestions: list[str] = []
        home = str(Path.home())
        system = platform.system().lower()
        if system.startswith("win"):
            suggestions.append(f"Add {home}\\AppData\\Roaming\\npm to PATH")
            suggestions.append("Ensure Python Scripts path is present in PATH")
        else:
            suggestions.append(f"Add {home}/.local/bin to PATH")
            suggestions.append("Ensure pyenv shims (if used) are in PATH")
        return suggestions

    def apply_for_process(self, exports: dict[str, str]) -> None:
        for key, value in exports.items():
            os.environ[key] = value

