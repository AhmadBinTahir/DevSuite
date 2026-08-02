# Catalog contributor guide

The DevSuite catalog describes how tools are detected, installed, verified, explained, and recovered. Metadata is executable infrastructure and should be reviewed with the same care as code.

## Catalog structure

Core entries live in `devsuite/registry.py`. The expanded AI, office, cloud, productivity, communication, browser, developer-tool, and debugging entries live in `devsuite/catalog_extra.py`.

Each `ToolDefinition` can describe:

- stable key, name, description, and category;
- detection commands and version arguments;
- platform-specific install, update, and uninstall recipes;
- dependency keys and minimum versions;
- homepage and authentication requirement;
- setup notes and recovery tips;
- verification behavior.

## Package recipe rules

1. Prefer an official package-manager source.
2. Verify the exact identifier against the live registry.
3. Use argument arrays, never shell strings.
4. Do not chain commands or use command substitution.
5. Do not download a script and pipe it into a shell.
6. Leave unsupported platforms empty instead of guessing.
7. Preserve native elevation and consent prompts.

Useful registry checks include:

```powershell
winget search --id Vendor.Package --exact
npm view package-name name version bin
```

```bash
brew info package-name
apt-cache show package-name
```

## Detection and verification

Detection commands should uniquely identify the tool and return quickly. Version parsing must tolerate common prefixes and surrounding text. Avoid commands that open a GUI, require authentication, or modify local state.

Verification should answer whether the tool can start correctly, not merely whether a directory exists.

## Dependencies

Dependencies use catalog keys. The registry resolves them topologically, removes duplicates, and detects cycles. Add tests whenever a new dependency relationship is introduced.

## Guidance quality

Setup notes should explain prerequisites, sign-in, first-run actions, and platform caveats. Recovery tips should provide concrete checks for PATH, package-manager state, permissions, services, and known verification failures.

DevSuite never asks contributors to embed credentials. Provider authentication belongs to the installed tool.

## Validation checklist

```bash
python -m pytest tests/test_catalog.py
devsuite catalog --json
devsuite guide <new-key>
devsuite install <new-key>
```

Confirm the preview uses the expected package identifier and includes dependencies in the right order. Never add `--approve` while validating new metadata unless you explicitly intend to install the software.
