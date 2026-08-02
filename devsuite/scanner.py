from __future__ import annotations

import platform
import re
import shutil
import subprocess
from dataclasses import asdict
from dataclasses import dataclass

try:
    import winreg
except ImportError:  # pragma: no cover
    winreg = None

from devsuite.models import ToolState, ToolStatus
from devsuite.registry import ToolRegistry


@dataclass(frozen=True, slots=True)
class ScanOptions:
    path: bool = True
    registry: bool = True
    versions: bool = True
    timeout: float = 8.0


def _extract_version(text: str) -> str | None:
    match = re.search(r"(\d+\.\d+(?:\.\d+)?)", text)
    return match.group(1) if match else None


def _parse_version(version: str | None) -> tuple[int, ...]:
    if not version:
        return ()
    parts = re.findall(r"\d+", version)
    return tuple(int(p) for p in parts)


class SystemScanner:
    def __init__(self, registry: ToolRegistry) -> None:
        self.registry = registry
        self._registry_names: list[str] | None = None

    def _windows_registry_names(self) -> list[str]:
        if self._registry_names is not None:
            return self._registry_names
        names: list[str] = []
        if platform.system().lower() != "windows" or winreg is None:
            self._registry_names = names
            return names
        locations = (
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
            (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
        )
        for hive, path in locations:
            try:
                with winreg.OpenKey(hive, path) as hkey:
                    for index in range(winreg.QueryInfoKey(hkey)[0]):
                        try:
                            with winreg.OpenKey(hkey, winreg.EnumKey(hkey, index)) as subkey:
                                name, _ = winreg.QueryValueEx(subkey, "DisplayName")
                                names.append(str(name).lower())
                        except OSError:
                            continue
            except OSError:
                continue
        self._registry_names = names
        return names

    def _detect_via_registry_windows(self, display_name: str) -> bool:
        needle = display_name.lower()
        if needle.isalnum() and len(needle) <= 3:
            pattern = re.compile(rf"\b{re.escape(needle)}\b")
            return any(pattern.search(name) for name in self._windows_registry_names())
        return any(needle in name for name in self._windows_registry_names())

    def _probe_tool(
        self,
        key: str,
        display_name: str,
        binaries: list[str],
        min_version: str | None,
        version_command: list[str],
        detect_command: list[str] | None,
        options: ScanOptions,
    ) -> ToolState:
        found_binary = next((binary for binary in binaries if options.path and shutil.which(binary)), None)
        path_bin = shutil.which(found_binary) if found_binary else None
        if not path_bin and options.registry and self._detect_via_registry_windows(display_name):
            return ToolState(key=key, installed=True, status=ToolStatus.BROKEN, source="registry", notes=["Installed but not on PATH"])

        if not path_bin:
            return ToolState(key=key, installed=False, status=ToolStatus.MISSING)

        if detect_command:
            try:
                presence = subprocess.run(
                    [path_bin, *detect_command], shell=False, capture_output=True, text=True, check=False, timeout=options.timeout
                )
                if presence.returncode != 0:
                    return ToolState(key=key, installed=False, status=ToolStatus.MISSING)
                detected_version = _extract_version(presence.stdout + presence.stderr)
                return ToolState(key=key, installed=True, version=detected_version, status=ToolStatus.OK, source="runtime")
            except (OSError, subprocess.TimeoutExpired):
                return ToolState(key=key, installed=False, status=ToolStatus.MISSING)

        if not options.versions:
            return ToolState(key=key, installed=True, status=ToolStatus.OK, source="PATH")
        version = None
        try:
            output = subprocess.run(
                [path_bin, *version_command],
                shell=False,
                capture_output=True,
                text=True,
                check=False,
                timeout=options.timeout,
            )
            version = _extract_version(output.stdout + output.stderr)
            if output.returncode != 0:
                return ToolState(
                    key=key,
                    installed=True,
                    version=version,
                    status=ToolStatus.BROKEN,
                    source="PATH",
                    notes=[f"Version command exited with code {output.returncode}"],
                )
        except subprocess.TimeoutExpired:
            return ToolState(key=key, installed=True, status=ToolStatus.BROKEN, source="PATH", notes=["Version probe timed out"])
        except Exception as exc:  # noqa: BLE001
            return ToolState(key=key, installed=True, status=ToolStatus.BROKEN, source="PATH", notes=[f"Version probe failed: {exc}"])
        status = ToolStatus.OK
        if min_version and _parse_version(version) and _parse_version(version) < _parse_version(min_version):
            status = ToolStatus.OUTDATED
        return ToolState(key=key, installed=True, version=version, status=status, source="PATH")

    def package_manager_presence(self) -> dict[str, bool]:
        probes = ["winget", "choco", "brew", "apt", "dnf", "pacman"]
        return {probe: bool(shutil.which(probe)) for probe in probes}

    def scan(self, options: ScanOptions | None = None) -> dict[str, ToolState]:
        scan_options = options or ScanOptions()
        self._registry_names = None
        state: dict[str, ToolState] = {}
        for tool in self.registry.all_tools():
            key = tool.key
            binaries = tool.detect_binaries or [key]
            state[key] = self._probe_tool(
                key, tool.name, binaries, tool.min_version, tool.version_command, tool.detect_command, scan_options
            )
        return state

    def scan_json(self, options: ScanOptions | None = None) -> dict:
        output: dict = {}
        for key, item in self.scan(options).items():
            payload = asdict(item)
            payload["status"] = item.status.value
            output[key] = payload
        return output

