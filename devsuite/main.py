from __future__ import annotations

import argparse
from devsuite import __version__


def main() -> int:
    parser = argparse.ArgumentParser(description="DevSuite developer environment workbench")
    parser.add_argument("--cli", action="store_true", help="Run in CLI mode")
    parser.add_argument("--version", action="version", version=f"DevSuite {__version__}")
    args, remaining = parser.parse_known_args()
    commands = {"scan", "status", "install", "update", "uninstall", "test", "recommend", "catalog", "stacks", "guide", "config", "plugins"}
    if args.cli or (remaining and remaining[0] in commands):
        from devsuite.cli import run_cli

        return run_cli(remaining)
    from devsuite.gui import run_gui

    return run_gui()


if __name__ == "__main__":
    raise SystemExit(main())

