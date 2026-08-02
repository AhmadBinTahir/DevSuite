from __future__ import annotations

import shlex
import re


BLOCKED_PATTERNS = [
    "rm -rf /",
    "rm -rf ~",
    "mkfs",
    "dd if=",
    ":(){",
    "shutdown",
    "format c:",
    "diskpart",
    "remove-item -recurse",
]
RISKY_PATTERNS = [
    re.compile(r"\|\s*(?:sh|bash)\b", re.IGNORECASE),
    re.compile(r"\bpowershell(?:\.exe)?\s+-command\s+iex\b", re.IGNORECASE),
    re.compile(r"\binvoke-expression\b", re.IGNORECASE),
    re.compile(r"^\s*(?:curl|wget)\b", re.IGNORECASE),
]
SHELL_INJECTION = re.compile(r"(?:\r|\n|`|\$\(|\|\||\&\&|;)")


class CommandSafetyValidator:
    def __init__(self, approval_per_tool: bool = True, sandbox_risky: bool = True) -> None:
        self.approval_per_tool = approval_per_tool
        self.sandbox_risky = sandbox_risky

    def validate(self, command: str) -> tuple[bool, str]:
        normalized = command.strip().lower()
        if any(blocked in normalized for blocked in BLOCKED_PATTERNS):
            return False, "Blocked dangerous pattern."
        if self.sandbox_risky and any(pattern.search(command) for pattern in RISKY_PATTERNS):
            return False, "Blocked risky command while sandbox mode is enabled."
        if SHELL_INJECTION.search(command):
            return False, "Blocked shell chaining or substitution."
        if not command.strip():
            return False, "Empty command."
        try:
            shlex.split(command)
        except ValueError as exc:
            return False, f"Invalid command syntax: {exc}"
        return True, "ok"

