from __future__ import annotations

from subprocess import CompletedProcess

from devsuite.models import ToolStatus
from devsuite.registry import ToolRegistry
from devsuite.scanner import ScanOptions, SystemScanner, _extract_version, _parse_version


def test_version_helpers():
    assert _extract_version("Python 3.12.4") == "3.12.4"
    assert _parse_version("v20.11.1") == (20, 11, 1)
    assert _extract_version("unknown") is None


def test_scan_without_path_marks_tools_missing(monkeypatch):
    scanner = SystemScanner(ToolRegistry())
    monkeypatch.setattr(scanner, "_detect_via_registry_windows", lambda name: False)
    state = scanner.scan(ScanOptions(path=False, registry=False, versions=False))
    assert state
    assert all(item.status == ToolStatus.MISSING for item in state.values())


def test_shared_runtime_package_requires_import_probe(monkeypatch):
    registry = ToolRegistry()
    scanner = SystemScanner(registry)
    monkeypatch.setattr("devsuite.scanner.shutil.which", lambda binary: "python.exe" if binary == "python" else None)
    monkeypatch.setattr(
        "devsuite.scanner.subprocess.run",
        lambda *args, **kwargs: CompletedProcess(args[0], 1, "", "ModuleNotFoundError"),
    )
    tool = registry.get("pytorch")
    result = scanner._probe_tool(tool.key, tool.name, tool.detect_binaries, tool.min_version, tool.version_command, tool.detect_command, ScanOptions())
    assert result.installed is False
    assert result.status == ToolStatus.MISSING
