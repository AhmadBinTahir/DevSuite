from __future__ import annotations

from devsuite.models import InstallMode, ToolDefinition


ESSENTIALS = {"git", "python"}


def filter_tools_by_mode(tools: list[ToolDefinition], mode: str) -> list[ToolDefinition]:
    if mode == InstallMode.PRO.value:
        return tools
    if mode == InstallMode.BEGINNER.value:
        return [tool for tool in tools if tool.recommended]
    if mode == InstallMode.MINIMAL.value:
        picked = [tool for tool in tools if tool.key in ESSENTIALS]
        return picked if picked else tools[:1]
    if mode == InstallMode.ENTERPRISE.value:
        return tools
    return tools

