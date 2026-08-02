# Security policy

DevSuite manages commands that can install, update, or remove software. Security reports are taken seriously and should be handled privately.

## Supported versions

| Version | Supported |
| :--- | :---: |
| 3.x | ✅ |
| 2.x and earlier | ❌ |

Security fixes are released for the current major version. Users should upgrade to the latest available release before reporting an issue.

## Report a vulnerability

**Do not open a public GitHub issue.** Use [GitHub private vulnerability reporting](https://github.com/AhmadBinTahir/DevSuite/security/advisories/new).

Please include:

- the affected DevSuite version and operating system;
- clear reproduction steps or a minimal proof of concept;
- the expected impact and realistic attack scenario;
- affected files or commands, if known;
- any suggested mitigation;
- whether the report may be shared publicly after a fix.

Do not include real credentials, access tokens, private machine inventories, or unrelated personal data.

## Response process

The maintainer will acknowledge a complete report as soon as practical, validate impact, coordinate a fix and disclosure timeline, and credit the reporter if requested. Please allow time for remediation before public disclosure.

## Trust boundaries

- Lifecycle operations require explicit user approval.
- Commands are validated and executed without a shell.
- Third-party package managers and installers remain outside DevSuite's trust boundary.
- Package identifiers are curated metadata, not a guarantee about third-party software.
- Python plugins are executable code and must be treated like dependencies.
- Exported diagnostic reports can reveal installed tools and versions; review them before sharing.
- Provider credentials for AI tools are owned by those tools; DevSuite does not store them.

The detailed execution model is documented in [docs/SAFETY.md](docs/SAFETY.md).
