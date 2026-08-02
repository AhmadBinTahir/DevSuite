from __future__ import annotations

import asyncio

from devsuite.orchestrator import InstallationOrchestrator
from devsuite.registry import ToolRegistry


def test_missing_executable_returns_a_result_instead_of_crashing(monkeypatch):
    async def fail_to_start(*args, **kwargs):
        raise FileNotFoundError("missing executable")

    monkeypatch.setattr("devsuite.orchestrator.asyncio.create_subprocess_exec", fail_to_start)
    orchestrator = InstallationOrchestrator(retries=0)
    tool = ToolRegistry().get("git")
    result = asyncio.run(orchestrator.install_tool(tool, approved=True))
    assert result.success is False
    assert any("Could not start command" in line for line in result.logs)
