# Troubleshooting

## DevSuite does not launch

Confirm the intended Python environment is active and dependencies are installed:

```bash
python --version
python -m pip show devsuite-installer PyQt6 psutil
python -m devsuite --version
python -m devsuite
```

Python 3.10 or newer is required.

## `devsuite` command not found

Activate the virtual environment used for installation, or use `python -m devsuite`. On Windows, ensure the environment's `Scripts` directory is available; on macOS and Linux, check its `bin` directory.

## Qt platform-plugin error

Reinstall PyQt6 in the active environment. Linux desktop environments may need additional X11/Wayland libraries. In headless CI, use `xvfb-run -a python -m pytest`.

## A tool is installed but shown as missing

1. Open a new terminal so PATH changes are loaded.
2. Run the tool's version command directly.
3. Run `devsuite scan` again.
4. Use `devsuite guide <tool-key>` for tool-specific recovery checks.
5. Confirm the executable is installed for the same user account running DevSuite.

## An install plan is unavailable

DevSuite only presents recipes it knows for the current platform. Confirm Winget, Homebrew, or APT is available. Some tools intentionally lack a recipe where an official or trustworthy package is unavailable.

## Package manager reports failure

Copy the exact previewed command, review it, and run the package manager's own diagnostic commands. Common causes include stale indexes, elevation requirements, vendor repository outages, regional availability, or a conflicting existing installation.

DevSuite captures package-manager output in Activity. Remove credentials and private paths before sharing logs.

## AI tool asks for sign-in or an API key

This is expected for provider-backed clients. Follow the official provider login flow shown in `devsuite guide <tool-key>`. DevSuite does not collect or store provider credentials.

## Configuration problems

Use a temporary portable configuration to isolate local state:

```bash
devsuite --config ./clean-config.json status
```

The default local configuration is ignored by Git. Do not commit configuration files containing machine-specific paths.

## Still blocked?

Read [SUPPORT.md](../SUPPORT.md) and open the appropriate issue form with the DevSuite version, operating system, reproduction steps, and sanitized output.
