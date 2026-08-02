# Safety model

DevSuite can orchestrate system package managers, so transparent consent and constrained execution are core product requirements.

## Lifecycle pipeline

```text
target selection
  → catalog resolution
  → dependency ordering
  → platform recipe selection
  → complete command preview
  → explicit user approval
  → command safety validation
  → sequential no-shell execution
  → verification
  → environment re-scan
```

## Guarantees

- A lifecycle action is a preview unless the user explicitly approves it.
- Commands are represented as executable-and-argument arrays.
- Execution does not invoke a command shell.
- Chaining, substitution, and download-to-shell patterns are rejected.
- Commands run sequentially with timeouts and captured results.
- Missing executables become actionable failures instead of application crashes.
- DevSuite does not suppress native elevation prompts.

## Trust boundaries

DevSuite curates identifiers and commands but does not control third-party repositories, packages, installers, services, accounts, or license terms. Users should review publisher information displayed by their system package manager.

Source plugins execute with normal user permissions and are not sandboxed. Diagnostic exports can contain installed tool names and versions.

## AI tools

Cataloging an AI client does not connect DevSuite to that provider. Authentication, API keys, prompts, model data, telemetry, and subscription terms remain inside the installed client or provider workflow. DevSuite does not store provider credentials.

The built-in advisor is deterministic and local. It does not upload environment inventory.

## Reporting issues

Public bug reports should contain only sanitized logs. Report vulnerabilities privately through the process in [SECURITY.md](../SECURITY.md).
