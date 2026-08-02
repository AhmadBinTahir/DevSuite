from __future__ import annotations

from devsuite.cli import run_cli


def test_catalog_json(tmp_path, capsys):
    code = run_cli(["--config", str(tmp_path / "config.json"), "catalog", "--category", "ai_ml", "--json"])
    output = capsys.readouterr().out
    assert code == 0
    assert '"ollama"' in output


def test_stack_preview_never_executes_without_approval(tmp_path, capsys):
    code = run_cli(["--config", str(tmp_path / "config.json"), "install", "modern-web"])
    output = capsys.readouterr().out
    assert code == 0
    assert "Preview only" in output
    assert "winget install" in output or "apt-get install" in output or "brew install" in output


def test_unknown_target_has_nonzero_exit(tmp_path, capsys):
    code = run_cli(["--config", str(tmp_path / "config.json"), "install", "not-a-real-tool"])
    assert code == 2
    assert "Unknown" in capsys.readouterr().out


def test_guide_exposes_auth_and_debug_help(tmp_path, capsys):
    code = run_cli(["--config", str(tmp_path / "config.json"), "guide", "codex"])
    output = capsys.readouterr().out
    assert code == 0
    assert "Authentication: required" in output
    assert "Troubleshooting:" in output
