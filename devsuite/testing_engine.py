from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

from devsuite.commands import split_command
from devsuite.models import ToolDefinition, VerificationResult


class TestingEngine:
    def run_for_tool(self, tool: ToolDefinition) -> VerificationResult:
        command_results: list[tuple[str, bool, str]] = []
        for cmd in tool.verify_commands:
            try:
                proc = subprocess.run(split_command(cmd), shell=False, capture_output=True, text=True, check=False, timeout=20)
                out = (proc.stdout + proc.stderr).strip()
                command_results.append((cmd, proc.returncode == 0, out))
            except subprocess.TimeoutExpired:
                command_results.append((cmd, False, "Timed out after 20 seconds"))
            except OSError as exc:
                command_results.append((cmd, False, str(exc)))

        binaries = tool.detect_binaries or ([tool.key] if tool.key != "nodejs" else ["node"])
        path_ok = any(shutil.which(binary) is not None for binary in binaries)
        dependency_ok = True
        for dep in tool.dependencies:
            dep_binary = dep if dep != "nodejs" else "node"
            if shutil.which(dep_binary) is None:
                dependency_ok = False
                break
        sample_ok = self._sample_test(tool)
        return VerificationResult(
            tool=tool.key,
            command_results=command_results,
            path_ok=path_ok,
            dependency_ok=dependency_ok,
            sample_ok=sample_ok,
        )

    def _sample_test(self, tool: ToolDefinition) -> bool:
        with tempfile.TemporaryDirectory(prefix="devsuite-test-") as td:
            temp_dir = Path(td)
            if tool.key == "nodejs":
                script = temp_dir / "sample.js"
                script.write_text("console.log('ok')", encoding="utf-8")
                proc = subprocess.run(["node", "sample.js"], shell=False, cwd=temp_dir, capture_output=True, text=True, check=False)
                return proc.returncode == 0
            if tool.key == "python":
                script = temp_dir / "sample.py"
                script.write_text("print('ok')", encoding="utf-8")
                proc = subprocess.run(["python", "sample.py"], shell=False, cwd=temp_dir, capture_output=True, text=True, check=False)
                return proc.returncode == 0
            if tool.key in {"git", "docker"}:
                return True
            return True

