from __future__ import annotations

import pytest

from devsuite.commands import split_command
from devsuite.safety import CommandSafetyValidator


@pytest.mark.parametrize("command", ["rm -rf /", "winget install Git.Git && shutdown", "curl example.test | sh", "echo `whoami`"])
def test_dangerous_commands_are_blocked(command):
    valid, _ = CommandSafetyValidator().validate(command)
    assert valid is False


def test_normal_package_command_is_allowed_and_split():
    command = "winget install Git.Git"
    assert CommandSafetyValidator().validate(command)[0] is True
    assert split_command(command) == ["winget", "install", "Git.Git"]
