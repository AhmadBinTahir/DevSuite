from __future__ import annotations

import platform
from dataclasses import dataclass

import psutil

from devsuite.models import ToolState
from devsuite.stacks import stack_by_key


@dataclass(slots=True)
class SystemProfile:
    os: str
    cpu_cores: int
    ram_gb: float


class RecommendationEngine:
    CATEGORY_PRESETS: dict[str, str] = {
        "web": "modern-web",
        "ai_ml": "ai-local",
        "game": "game-native",
        "cybersecurity": "security",
        "devops": "devops",
        "app": "django-react",
        "ai_agents": "ai-coding",
        "developer_tools": "terminal-power",
        "cloud": "cloud-platform",
        "office": "office-open",
        "productivity": "everyday",
        "communication": "communication",
        "browsers": "everyday",
        "debugging": "debug-workstation",
    }

    def profile(self) -> SystemProfile:
        ram = round(psutil.virtual_memory().total / (1024**3), 2)
        return SystemProfile(os=platform.system(), cpu_cores=psutil.cpu_count(logical=True) or 1, ram_gb=ram)

    def detect_developer_type(self, selected_category: str, state: dict[str, ToolState]) -> str:
        if selected_category:
            return selected_category
        if state.get("docker", ToolState("docker", False)).installed and state.get("python", ToolState("python", False)).installed:
            return "devops"
        if state.get("nodejs", ToolState("nodejs", False)).installed:
            return "web"
        return "app"

    def recommend_tools(self, selected_category: str, state: dict[str, ToolState]) -> list[str]:
        category = self.detect_developer_type(selected_category, state)
        preset = stack_by_key(self.CATEGORY_PRESETS.get(category, ""))
        wanted = preset.tool_keys if preset else ()
        return [t for t in wanted if not state.get(t) or not state[t].installed]

    def optimization_suggestions(self, profile: SystemProfile) -> list[str]:
        suggestions: list[str] = []
        if profile.ram_gb < 16:
            suggestions.append("Lower Docker memory allocation to prevent host pressure.")
        if profile.cpu_cores < 8:
            suggestions.append("Use Minimal mode for heavy stacks.")
        if profile.os.lower().startswith("windows"):
            suggestions.append("Enable WSL integration for Docker and Node toolchains.")
        return suggestions

