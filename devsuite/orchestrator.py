from __future__ import annotations

import asyncio
import platform
import shutil
from collections.abc import Callable

from devsuite.commands import split_command
from devsuite.models import InstallTaskResult, ToolDefinition
from devsuite.safety import CommandSafetyValidator

LogCallback = Callable[[str], None]


class InstallationOrchestrator:
    def __init__(self, validator: CommandSafetyValidator | None = None, retries: int = 1, timeout: float = 1800) -> None:
        self.validator = validator or CommandSafetyValidator()
        self.retries = retries
        self.timeout = timeout

    @staticmethod
    def _os_key() -> str:
        system = platform.system().lower()
        if system.startswith("win"):
            return "windows"
        if system.startswith("darwin"):
            return "darwin"
        return "linux"

    async def _run_command(self, command: str, log: LogCallback | None) -> tuple[bool, str]:
        if log:
            log(f"$ {command}")
        args = split_command(command)
        executable = shutil.which(args[0]) or args[0]
        args[0] = executable
        try:
            process = await asyncio.create_subprocess_exec(
                *args,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.STDOUT,
            )
        except OSError as exc:
            output = f"Could not start command: {exc}"
            if log:
                log(output)
            return False, output
        try:
            output_bytes, _ = await asyncio.wait_for(process.communicate(), timeout=self.timeout)
        except TimeoutError:
            process.kill()
            await process.wait()
            output = f"Command timed out after {int(self.timeout)} seconds."
            if log:
                log(output)
            return False, output
        output = output_bytes.decode(errors="replace").strip()
        if output and log:
            log(output)
        return process.returncode == 0, output

    async def _execute_with_retry(self, command: str, log: LogCallback | None) -> tuple[bool, str]:
        final_out = ""
        for attempt in range(self.retries + 1):
            ok, out = await self._run_command(command, log)
            final_out = out
            if ok:
                return True, final_out
            if log:
                log(f"Command failed (attempt {attempt + 1}/{self.retries + 1}).")
        return False, final_out

    async def install_tool(
        self,
        tool: ToolDefinition,
        approved: bool = True,
        log: LogCallback | None = None,
    ) -> InstallTaskResult:
        if self.validator.approval_per_tool and not approved:
            return InstallTaskResult(tool=tool.key, success=False, logs=["Install not approved."], attempted_commands=[])

        os_key = self._os_key()
        commands = tool.install_commands.get(os_key, [])
        attempted: list[str] = []
        logs: list[str] = []
        if not commands:
            return InstallTaskResult(tool=tool.key, success=False, logs=["No install command for this platform."], attempted_commands=[])

        for command in commands:
            valid, reason = self.validator.validate(command)
            if not valid:
                logs.append(f"Blocked: {reason}")
                return InstallTaskResult(tool=tool.key, success=False, logs=logs, attempted_commands=attempted)
            attempted.append(command)
            ok, out = await self._execute_with_retry(command, log)
            if out:
                logs.append(out)
            if not ok:
                logs.append("Install failed.")
                return InstallTaskResult(tool=tool.key, success=False, logs=logs, attempted_commands=attempted)

        logs.append("Install completed.")
        return InstallTaskResult(tool=tool.key, success=True, logs=logs, attempted_commands=attempted)

    async def update_tool(
        self,
        tool: ToolDefinition,
        approved: bool = False,
        log: LogCallback | None = None,
    ) -> InstallTaskResult:
        if self.validator.approval_per_tool and not approved:
            return InstallTaskResult(tool=tool.key, success=False, logs=["Update not approved."], attempted_commands=[])
        return await self._run_lifecycle(tool, "update", log)

    async def uninstall_tool(
        self,
        tool: ToolDefinition,
        approved: bool = False,
        log: LogCallback | None = None,
    ) -> InstallTaskResult:
        if not approved:
            return InstallTaskResult(tool=tool.key, success=False, logs=["Uninstall not approved."], attempted_commands=[])
        return await self._run_lifecycle(tool, "uninstall", log)

    def preview(self, tool: ToolDefinition, action: str = "install") -> list[str]:
        command_map = {
            "install": tool.install_commands,
            "update": tool.update_commands,
            "uninstall": tool.uninstall_commands,
        }.get(action)
        if command_map is None:
            raise ValueError(f"Unsupported lifecycle action: {action}")
        return list(command_map.get(self._os_key(), []))

    async def _run_lifecycle(self, tool: ToolDefinition, action: str, log: LogCallback | None = None) -> InstallTaskResult:
        os_key = self._os_key()
        command_map = tool.update_commands if action == "update" else tool.uninstall_commands
        commands = command_map.get(os_key, [])
        attempted: list[str] = []
        logs: list[str] = []
        if not commands:
            return InstallTaskResult(tool=tool.key, success=False, logs=[f"No {action} command for this platform."], attempted_commands=[])
        for command in commands:
            valid, reason = self.validator.validate(command)
            if not valid:
                logs.append(f"Blocked: {reason}")
                return InstallTaskResult(tool=tool.key, success=False, logs=logs, attempted_commands=attempted)
            attempted.append(command)
            ok, out = await self._execute_with_retry(command, log)
            if out:
                logs.append(out)
            if not ok:
                return InstallTaskResult(tool=tool.key, success=False, logs=logs, attempted_commands=attempted)
        logs.append(f"{action.title()} completed.")
        return InstallTaskResult(tool=tool.key, success=True, logs=logs, attempted_commands=attempted)

    async def rollback(self, tool: ToolDefinition, log: LogCallback | None = None) -> bool:
        os_key = self._os_key()
        commands = tool.rollback_commands.get(os_key, [])
        for command in commands:
            valid, _ = self.validator.validate(command)
            if not valid:
                return False
            ok, _ = await self._run_command(command, log)
            if not ok:
                return False
        return bool(commands)

