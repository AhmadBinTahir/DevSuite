from __future__ import annotations

import os
import shlex


def split_command(command: str) -> list[str]:
    """Split a trusted catalog command without invoking a platform shell."""
    parts = shlex.split(command, posix=os.name != "nt")
    if os.name == "nt":
        return [part[1:-1] if len(part) >= 2 and part[0] == part[-1] == '"' else part for part in parts]
    return parts
