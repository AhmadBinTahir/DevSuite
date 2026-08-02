from __future__ import annotations

from devsuite.models import ToolState, ToolStatus


class ConflictResolver:
    def detect_conflicts(self, state: dict[str, ToolState]) -> list[str]:
        issues: list[str] = []
        if state.get("docker") and state.get("kubectl") and state["kubectl"].installed and not state["docker"].installed:
            issues.append("kubectl is installed without a detected local container runtime.")
        for key, tool_state in state.items():
            if tool_state.status in {ToolStatus.BROKEN, ToolStatus.CONFLICT}:
                issues.append(f"{key} appears misconfigured: {', '.join(tool_state.notes) if tool_state.notes else tool_state.status.value}")
        return issues

    def suggest_fixes(self, issues: list[str]) -> list[str]:
        fixes: list[str] = []
        for issue in issues:
            if "PATH" in issue:
                fixes.append("Repair PATH entries and restart shell.")
            elif "misconfigured" in issue:
                fixes.append("Run reinstall with auto-fix enabled.")
            elif "container runtime" in issue:
                fixes.append("Install Docker or disable Kubernetes integration.")
            else:
                fixes.append("Re-run diagnostics and apply recommended updates.")
        return fixes

