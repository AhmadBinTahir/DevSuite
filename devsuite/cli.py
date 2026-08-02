from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path

from devsuite.config import ConfigManager
from devsuite.models import ToolDefinition
from devsuite.modes import filter_tools_by_mode
from devsuite.orchestrator import InstallationOrchestrator
from devsuite.plugins import load_plugins
from devsuite.recommendations import RecommendationEngine
from devsuite.registry import ToolRegistry
from devsuite.scanner import ScanOptions, SystemScanner
from devsuite.stacks import STACKS, stack_by_key
from devsuite.testing_engine import TestingEngine


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="devsuite", description="Developer environment discovery and lifecycle workbench")
    parser.add_argument("--config", type=Path, help="Use a specific configuration file")
    sub = parser.add_subparsers(dest="command", required=True)

    scan = sub.add_parser("scan", help="Scan the machine and print tool state")
    scan.add_argument("--json", action="store_true")
    scan.add_argument("--no-registry", action="store_true")
    scan.add_argument("--no-versions", action="store_true")

    status = sub.add_parser("status", help="Show a compact environment summary")
    status.add_argument("--category", default="")
    status.add_argument("--json", action="store_true")

    for action in ("install", "update", "uninstall"):
        command = sub.add_parser(action, help=f"Preview or execute a tool, category, or stack {action}")
        command.add_argument("target", help="Tool key, category, or stack key")
        command.add_argument("--mode", choices=["beginner", "pro", "minimal", "enterprise"], default="pro")
        command.add_argument("--approve", action="store_true", help="Execute the displayed plan")

    test = sub.add_parser("test", help="Run verification checks")
    test.add_argument("target", help="all or a tool key", default="all", nargs="?")
    test.add_argument("--json", action="store_true")

    recommend = sub.add_parser("recommend", help="Show local setup recommendations")
    recommend.add_argument("--category", default="")
    recommend.add_argument("--json", action="store_true")

    catalog = sub.add_parser("catalog", help="List the curated tool catalog")
    catalog.add_argument("--category", default="")
    catalog.add_argument("--json", action="store_true")

    stacks = sub.add_parser("stacks", help="List stack presets or inspect one stack")
    stacks.add_argument("key", nargs="?", default="")
    stacks.add_argument("--json", action="store_true")

    guide = sub.add_parser("guide", help="Show setup and troubleshooting guidance for a tool")
    guide.add_argument("tool", help="Tool key")
    guide.add_argument("--json", action="store_true")

    config_cmd = sub.add_parser("config", help="Manage configuration")
    config_sub = config_cmd.add_subparsers(dest="config_action", required=True)
    config_sub.add_parser("show", help="Print current configuration")
    cfg_set = config_sub.add_parser("set", help="Set a dotted configuration key")
    cfg_set.add_argument("key", help="Dot path, for example tools.nodejs.version")
    cfg_set.add_argument("value", help="JSON value or raw string")

    sub.add_parser("plugins", help="List loaded plugins")
    return parser


def _scan_payload(scanner: SystemScanner, options: ScanOptions | None = None) -> dict:
    return scanner.scan_json(options)


def _print_scan(scanner: SystemScanner, json_output: bool, options: ScanOptions) -> int:
    state = _scan_payload(scanner, options)
    if json_output:
        print(json.dumps(state, indent=2))
    else:
        for key, value in state.items():
            version = value.get("version") or "—"
            print(f"{key:<18} {value['status']:<10} {version}")
    return 0


def _print_status(scanner: SystemScanner, recommendations: RecommendationEngine, category: str, json_output: bool) -> int:
    state = scanner.scan()
    selected = {key: value for key, value in state.items() if not category or scanner.registry.get(key).category == category}
    installed = sorted(key for key, value in selected.items() if value.installed)
    missing = sorted(key for key, value in selected.items() if not value.installed)
    attention = sorted(key for key, value in selected.items() if value.status.value in {"outdated", "broken", "conflict"})
    suggestions = recommendations.recommend_tools(category, state)
    payload = {"installed": installed, "missing": missing, "needs_attention": attention, "recommended": suggestions}
    if json_output:
        print(json.dumps(payload, indent=2))
    else:
        print(f"Installed: {len(installed)}")
        print(f"Missing: {len(missing)}")
        print(f"Needs attention: {len(attention)}")
        print("Recommended next:", ", ".join(suggestions) if suggestions else "none")
    return 0


def _resolve_target(registry: ToolRegistry, target: str, mode: str) -> list[ToolDefinition]:
    stack = stack_by_key(target)
    if stack:
        tools = [tool for key in stack.tool_keys if (tool := registry.get(key))]
    elif target in registry.by_category():
        tools = registry.by_category()[target]
    elif registry.get(target):
        tools = [registry.get(target)]
    else:
        return []
    return filter_tools_by_mode([tool for tool in tools if tool], mode)


async def _run_lifecycle(
    registry: ToolRegistry,
    orchestrator: InstallationOrchestrator,
    action: str,
    target: str,
    mode: str,
    approved: bool,
) -> int:
    tools = _resolve_target(registry, target, mode)
    if not tools:
        print(f"Unknown tool, category, or stack: {target}")
        return 2
    if action == "install":
        tools = registry.resolve_dependencies(tools)
    executable = [tool for tool in tools if orchestrator.preview(tool, action)]
    print(f"{action.title()} plan:")
    for tool in tools:
        print(f"\n[{tool.name}]")
        commands = orchestrator.preview(tool, action)
        if commands:
            for command in commands:
                print(f"  $ {command}")
        else:
            print("  unavailable on this platform")
    if not approved:
        print("\nPreview only. Pass --approve to execute this exact plan.")
        return 0
    if not executable:
        print("No executable commands are available for this platform.")
        return 3

    failures = 0
    for tool in executable:
        logger = lambda line: print(f"  {line}")
        if action == "install":
            result = await orchestrator.install_tool(tool, approved=True, log=logger)
        elif action == "update":
            result = await orchestrator.update_tool(tool, approved=True, log=logger)
        else:
            result = await orchestrator.uninstall_tool(tool, approved=True, log=logger)
        print(f"[{tool.key}] {'success' if result.success else 'failed'}")
        failures += int(not result.success)
    return 0 if failures == 0 else 4


def _run_tests(registry: ToolRegistry, engine: TestingEngine, target: str, json_output: bool) -> int:
    if target == "all":
        tools = registry.all_tools()
    else:
        tool = registry.get(target)
        if not tool:
            print(f"Unknown tool: {target}")
            return 2
        tools = [tool]
    results = [engine.run_for_tool(tool) for tool in tools]
    if json_output:
        payload = [
            {
                "tool": result.tool,
                "passed": result.passed,
                "path_ok": result.path_ok,
                "dependency_ok": result.dependency_ok,
                "sample_ok": result.sample_ok,
                "commands": [{"command": command, "passed": ok, "output": output} for command, ok, output in result.command_results],
            }
            for result in results
        ]
        print(json.dumps(payload, indent=2))
    else:
        for result in results:
            print(f"[{result.tool}] {'PASS' if result.passed else 'FAIL'}")
            for command, ok, output in result.command_results:
                print(f"  {'OK' if ok else 'ERR'} {command}")
                if output:
                    print(f"    {output.splitlines()[-1]}")
    return 0 if all(result.passed for result in results) else 5


def _print_catalog(registry: ToolRegistry, category: str, json_output: bool) -> int:
    tools = [tool for tool in registry.all_tools() if not category or tool.category == category]
    if not tools:
        print("No tools found for the requested category.")
        return 2
    tools.sort(key=lambda tool: (tool.category, tool.name.lower()))
    if json_output:
        payload = [
            {
                "key": tool.key,
                "name": tool.name,
                "category": tool.category,
                "description": tool.description,
                "recommended": tool.recommended,
                "homepage": tool.homepage,
                "requires_auth": tool.requires_auth,
                "setup_notes": tool.setup_notes,
                "debug_tips": tool.debug_tips,
            }
            for tool in tools
        ]
        print(json.dumps(payload, indent=2))
    else:
        for tool in tools:
            recommended = " *" if tool.recommended else ""
            print(f"[{tool.category:<15}] {tool.key:<18} {tool.name}{recommended}")
    return 0


def _print_stacks(key: str, json_output: bool) -> int:
    stacks = [stack_by_key(key)] if key else list(STACKS)
    stacks = [stack for stack in stacks if stack]
    if not stacks:
        print(f"Unknown stack: {key}")
        return 2
    payload = [
        {"key": stack.key, "name": stack.name, "summary": stack.summary, "audience": stack.audience, "tools": list(stack.tool_keys)}
        for stack in stacks
    ]
    if json_output:
        print(json.dumps(payload[0] if key else payload, indent=2))
    else:
        for stack in stacks:
            print(f"{stack.key:<16} {stack.name}")
            print(f"  {stack.summary}")
            print(f"  tools: {', '.join(stack.tool_keys)}")
    return 0


def _print_guide(registry: ToolRegistry, key: str, json_output: bool) -> int:
    tool = registry.get(key)
    if not tool:
        print(f"Unknown tool: {key}")
        return 2
    payload = {
        "key": tool.key,
        "name": tool.name,
        "homepage": tool.homepage,
        "requires_auth": tool.requires_auth,
        "dependencies": tool.dependencies,
        "setup_notes": tool.setup_notes,
        "debug_tips": tool.debug_tips,
    }
    if json_output:
        print(json.dumps(payload, indent=2))
    else:
        print(f"{tool.name} ({tool.key})")
        if tool.homepage:
            print(f"Website: {tool.homepage}")
        print("Authentication:", "required after installation" if tool.requires_auth else "not required by DevSuite")
        print("Dependencies:", ", ".join(tool.dependencies) if tool.dependencies else "none")
        print("\nSetup:")
        for note in tool.setup_notes or ["No additional setup notes."]:
            print(f"- {note}")
        print("\nTroubleshooting:")
        for tip in tool.debug_tips or ["Run a fresh scan and verify the tool manually."]:
            print(f"- {tip}")
    return 0


def _set_nested(config: dict, dotted_key: str, raw_value: str) -> dict:
    try:
        value = json.loads(raw_value)
    except json.JSONDecodeError:
        value = raw_value
    parts = [part for part in dotted_key.split(".") if part]
    if not parts:
        raise ValueError("configuration key cannot be empty")
    current = config
    for part in parts[:-1]:
        if not isinstance(current.get(part), dict):
            current[part] = {}
        current = current[part]
    current[parts[-1]] = value
    return config


def run_cli(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    registry = ToolRegistry()
    loaded_plugins = load_plugins(registry)
    scanner = SystemScanner(registry)
    recommendations = RecommendationEngine()
    config_manager = ConfigManager(args.config)
    config = config_manager.load()
    orchestrator = InstallationOrchestrator()
    orchestrator.validator.approval_per_tool = bool(config.get("approval_per_tool", True))
    orchestrator.validator.sandbox_risky = bool(config.get("sandbox_risky", True))

    if args.command == "scan":
        return _print_scan(scanner, args.json, ScanOptions(registry=not args.no_registry, versions=not args.no_versions))
    if args.command == "status":
        return _print_status(scanner, recommendations, args.category, args.json)
    if args.command in {"install", "update", "uninstall"}:
        return asyncio.run(_run_lifecycle(registry, orchestrator, args.command, args.target, args.mode, args.approve))
    if args.command == "test":
        return _run_tests(registry, TestingEngine(), args.target, args.json)
    if args.command == "recommend":
        state = scanner.scan()
        profile = recommendations.profile()
        payload = {
            "profile": {"os": profile.os, "cpu_cores": profile.cpu_cores, "ram_gb": profile.ram_gb},
            "recommended_missing": recommendations.recommend_tools(args.category, state),
            "optimizations": recommendations.optimization_suggestions(profile),
        }
        if args.json:
            print(json.dumps(payload, indent=2))
        else:
            print(f"Profile: {profile.os}, {profile.cpu_cores} logical cores, {profile.ram_gb} GB RAM")
            print("Recommended missing:", ", ".join(payload["recommended_missing"]) or "none")
            for suggestion in payload["optimizations"]:
                print(f"- {suggestion}")
        return 0
    if args.command == "catalog":
        return _print_catalog(registry, args.category, args.json)
    if args.command == "stacks":
        return _print_stacks(args.key, args.json)
    if args.command == "guide":
        return _print_guide(registry, args.tool, args.json)
    if args.command == "config":
        if args.config_action == "show":
            print(json.dumps(config, indent=2))
            return 0
        try:
            config_manager.save(_set_nested(config, args.key, args.value))
        except (OSError, ValueError) as exc:
            print(f"Could not update config: {exc}")
            return 6
        print(f"Updated {args.key} in {config_manager.config_path}")
        return 0
    if args.command == "plugins":
        print("Loaded plugins:", ", ".join(loaded_plugins) if loaded_plugins else "none")
        return 0
    return 1
