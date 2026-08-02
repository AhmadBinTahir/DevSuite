from __future__ import annotations

from devsuite.models import ToolState, ToolStatus
from devsuite.registry import ToolRegistry


class EnvironmentAdvisor:
    """Private, deterministic setup guidance that never sends machine data away."""

    def __init__(self, registry: ToolRegistry) -> None:
        self.registry = registry

    def answer(self, question: str, state: dict[str, ToolState]) -> str:
        query = question.strip().lower()
        installed = {key for key, item in state.items() if item.installed}
        broken = [key for key, item in state.items() if item.status in {ToolStatus.BROKEN, ToolStatus.CONFLICT}]
        outdated = [key for key, item in state.items() if item.status == ToolStatus.OUTDATED]

        if not query or "analy" in query or "health" in query:
            return self._health(installed, broken, outdated)
        if any(word in query for word in ("codex", "claude", "copilot", "coding agent", "ai coding")):
            wanted = ["nodejs", "git", "codex", "claudecode", "geminicli", "copilotcli", "opencode"]
            return self._recommend("AI-assisted coding", wanted, installed)
        if any(word in query for word in ("local ai", "local model", "offline ai", "ollama")):
            wanted = ["python", "uv", "jupyter", "ollama", "pytorch"]
            return self._recommend("local AI development", wanted, installed)
        if any(word in query for word in ("ai", "model", "llm", "machine learning")):
            wanted = ["python", "uv", "ollama", "codex", "claudecode", "geminicli", "jan"]
            return self._recommend("a balanced AI workstation", wanted, installed)
        if any(word in query for word in ("office", "documents", "spreadsheet", "presentation")):
            return self._recommend("office work", ["libreoffice", "acrobatreader", "thunderbird", "sevenzip", "bitwarden"], installed)
        if any(word in query for word in ("debug", "troubleshoot", "diagnose", "crash")):
            return self._recommend("a debugging workstation", ["sysinternals", "windbg", "mitmproxy", "insomnia", "wireshark"], installed)
        if any(word in query for word in ("web", "react", "node", "frontend")):
            return self._recommend("modern web development", ["nodejs", "pnpm", "git", "vscode", "docker"], installed)
        if any(word in query for word in ("devops", "cloud", "kubernetes", "container")):
            return self._recommend("platform engineering", ["docker", "kubectl", "helm", "terraform", "k9s"], installed)
        if any(word in query for word in ("security", "pentest", "network")):
            return self._recommend("an authorized security lab", ["nmap", "wireshark", "burpsuite", "python", "docker"], installed)
        if "missing" in query:
            missing = [tool.name for tool in self.registry.all_tools() if tool.recommended and tool.key not in installed]
            return "Recommended tools still missing:\n\n" + ("\n".join(f"• {name}" for name in missing) if missing else "Your recommended baseline is complete.")
        return (
            "I can inspect this machine's local DevSuite scan and help with setup choices. "
            "Try ‘analyze my setup’, ‘prepare AI coding’, ‘set up an office PC’, ‘build a web stack’, or ‘what is missing?’."
        )

    def _health(self, installed: set[str], broken: list[str], outdated: list[str]) -> str:
        lines = [f"I found {len(installed)} installed tools in the current scan."]
        if broken:
            lines.append(f"Fix these first: {', '.join(broken)}.")
        if outdated:
            lines.append(f"Plan updates for: {', '.join(outdated)}.")
        if not broken and not outdated:
            lines.append("No broken or outdated tools were detected.")
        lines.append("Preview every lifecycle action before approving it, especially system-wide package changes.")
        return "\n\n".join(lines)

    def _recommend(self, label: str, wanted: list[str], installed: set[str]) -> str:
        missing = [key for key in wanted if key not in installed]
        names = [self.registry.get(key).name for key in missing if self.registry.get(key)]
        if not names:
            return f"Your machine already has the suggested baseline for {label}. Run Diagnostics to verify each component."
        return f"For {label}, add these next:\n\n" + "\n".join(f"• {name}" for name in names) + "\n\nOpen Stacks to preview the complete setup before installing."
