from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class ToolStatus(str, Enum):
    OK = "ok"
    MISSING = "missing"
    OUTDATED = "outdated"
    BROKEN = "broken"
    CONFLICT = "conflict"


class InstallMode(str, Enum):
    BEGINNER = "beginner"
    PRO = "pro"
    MINIMAL = "minimal"
    ENTERPRISE = "enterprise"


@dataclass(slots=True)
class ToolDefinition:
    key: str
    name: str
    category: str
    description: str
    install_commands: dict[str, list[str]]
    update_commands: dict[str, list[str]]
    uninstall_commands: dict[str, list[str]]
    verify_commands: list[str]
    config_options: dict[str, Any] = field(default_factory=dict)
    dependencies: list[str] = field(default_factory=list)
    detect_binaries: list[str] = field(default_factory=list)
    detect_command: list[str] | None = None
    version_command: list[str] = field(default_factory=lambda: ["--version"])
    min_version: str | None = None
    recommended: bool = False
    rollback_commands: dict[str, list[str]] = field(default_factory=dict)
    homepage: str | None = None
    setup_notes: list[str] = field(default_factory=list)
    debug_tips: list[str] = field(default_factory=list)
    requires_auth: bool = False


@dataclass(slots=True)
class ToolState:
    key: str
    installed: bool
    version: str | None = None
    status: ToolStatus = ToolStatus.MISSING
    source: str | None = None
    notes: list[str] = field(default_factory=list)


@dataclass(slots=True)
class VerificationResult:
    tool: str
    command_results: list[tuple[str, bool, str]]
    path_ok: bool
    dependency_ok: bool
    sample_ok: bool

    @property
    def passed(self) -> bool:
        return all(ok for _, ok, _ in self.command_results) and self.path_ok and self.dependency_ok and self.sample_ok


@dataclass(slots=True)
class InstallTaskResult:
    tool: str
    success: bool
    logs: list[str]
    attempted_commands: list[str]
    rolled_back: bool = False

