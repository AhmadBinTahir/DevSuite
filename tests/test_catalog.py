from __future__ import annotations

from devsuite.registry import ToolRegistry
from devsuite.safety import CommandSafetyValidator
from devsuite.stacks import STACKS


def test_catalog_keys_are_unique_and_modern_baseline_is_present():
    tools = ToolRegistry().all_tools()
    keys = [tool.key for tool in tools]
    assert len(keys) == len(set(keys))
    assert len(tools) >= 120
    assert {
        "nodejs", "python", "git", "docker", "uv", "pnpm", "mongodb", "ollama",
        "codex", "claudecode", "geminicli", "copilotcli", "microsoft365", "libreoffice",
        "powertoys", "chrome", "sysinternals",
    }.issubset(keys)


def test_plugins_cannot_silently_replace_builtin_tools():
    registry = ToolRegistry()
    tool = registry.get("git")
    try:
        registry.register(tool)
    except ValueError as exc:
        assert "already registered" in str(exc)
    else:
        raise AssertionError("duplicate registration should fail")


def test_every_stack_references_known_tools():
    registry = ToolRegistry()
    missing = {key for stack in STACKS for key in stack.tool_keys if registry.get(key) is None}
    assert missing == set()


def test_builtin_lifecycle_commands_pass_safety_validation():
    registry = ToolRegistry()
    validator = CommandSafetyValidator()
    failures = []
    for tool in registry.all_tools():
        for command_map in (tool.install_commands, tool.update_commands, tool.uninstall_commands):
            for commands in command_map.values():
                for command in commands:
                    valid, reason = validator.validate(command)
                    if not valid:
                        failures.append((tool.key, command, reason))
    assert failures == []


def test_no_catalog_command_uses_shell_chaining():
    for tool in ToolRegistry().all_tools():
        commands = [command for mapping in (tool.install_commands, tool.update_commands, tool.uninstall_commands) for group in mapping.values() for command in group]
        assert all("&&" not in command and ";" not in command for command in commands)


def test_ai_agents_have_setup_and_recovery_guidance():
    agents = [tool for tool in ToolRegistry().all_tools() if tool.category == "ai_agents"]
    assert len(agents) >= 15
    assert all(tool.homepage for tool in agents)
    assert all(tool.debug_tips for tool in agents)


def test_every_catalog_tool_has_recovery_guidance():
    assert all(tool.debug_tips for tool in ToolRegistry().all_tools())


def test_dependency_resolution_places_node_before_codex():
    registry = ToolRegistry()
    resolved = registry.resolve_dependencies([registry.get("codex")])
    assert [tool.key for tool in resolved] == ["nodejs", "codex"]
