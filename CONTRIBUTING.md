# Contributing to DevSuite

Thank you for helping make developer-environment setup safer and easier. Contributions of every size are welcome: verified catalog recipes, platform support, bug fixes, accessibility improvements, tests, translations, and documentation.

## Before you start

- Search [existing issues](https://github.com/AhmadBinTahir/DevSuite/issues) and the [roadmap](ROADMAP.md).
- Use a discussion or focused feature issue for changes that alter architecture or safety behavior.
- Use the tool-request form for new catalog entries.
- Never open a public issue for a vulnerability; follow [SECURITY.md](SECURITY.md).

## Development setup

```bash
git clone https://github.com/AhmadBinTahir/DevSuite.git
cd DevSuite
python -m venv .venv
python -m pip install -e ".[dev]"
```

Run the validation suite:

```bash
python -m pytest
python -m compileall -q devsuite plugins tests
```

For GUI work in a headless Linux environment, set `QT_QPA_PLATFORM=offscreen` or use `xvfb-run`.

## Contribution workflow

1. Fork the repository and create a focused branch from `main`.
2. Make one coherent change with tests and documentation.
3. Run the complete local validation suite.
4. Use a clear conventional commit such as `feat(catalog): add Bun runtime`.
5. Open a pull request and complete the validation checklist.

Recommended commit prefixes are `feat`, `fix`, `docs`, `test`, `refactor`, `perf`, `build`, `ci`, `chore`, and `security`.

## Adding a catalog tool

Read [docs/CATALOG.md](docs/CATALOG.md), then add the definition to the appropriate catalog module. Every entry needs:

- a stable lowercase key and human-readable name;
- a focused category and plain-language description;
- detection binaries that uniquely identify the tool;
- a non-interactive verification command;
- package-manager identifiers verified against official registries;
- dependencies and a minimum version when applicable;
- an official homepage, setup notes, and recovery tips;
- an authentication flag when sign-in or an API key is required.

Never use shell chaining, command substitution, download-to-shell installers, or destructive cleanup commands. If a trustworthy recipe is unavailable on a platform, leave it unavailable. Do not guess package IDs.

Add or update catalog integrity tests and stack tests. Preview the result with:

```bash
devsuite catalog --json
devsuite guide <tool-key>
devsuite install <tool-key>
```

## Updating the interface

- Reuse tokens from `devsuite/theme.py` and primitives from `devsuite/widgets.py`.
- Verify Dark, Graphite, and Light themes.
- Check both 1440×900 and compact 1100×720 layouts.
- Preserve keyboard navigation, readable focus states, and sufficient contrast.
- Include before/after screenshots in the pull request.

## Plugins

Source plugins live in `plugins/` during development and expose `register_plugin(registry)`. Plugins execute as Python code with the current user's permissions. A plugin must not perform work at import time beyond defining and registering catalog metadata. See [docs/PLUGINS.md](docs/PLUGINS.md).

## Pull-request expectations

- Keep the change focused and explain the user-facing outcome.
- Include tests for behavior and regression fixes.
- Include screenshots for visible interface changes.
- Update the README, documentation, and changelog when public behavior changes.
- Preserve the preview-first safety model.
- Do not commit local configuration, reports, credentials, virtual environments, or build outputs.

By participating, you agree to follow the [Code of Conduct](CODE_OF_CONDUCT.md).
