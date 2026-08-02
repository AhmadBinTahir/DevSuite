<div align="center">
  <img src=".github/assets/devsuite-hero.svg" width="100%" alt="DevSuite — one workbench for your complete development environment" />
</div>

<div align="center">

[![CI](https://github.com/AhmadBinTahir/DevSuite/actions/workflows/ci.yml/badge.svg)](https://github.com/AhmadBinTahir/DevSuite/actions/workflows/ci.yml)
[![CodeQL](https://github.com/AhmadBinTahir/DevSuite/actions/workflows/codeql.yml/badge.svg)](https://github.com/AhmadBinTahir/DevSuite/actions/workflows/codeql.yml)
[![Release](https://img.shields.io/github/v/release/AhmadBinTahir/DevSuite?display_name=tag&sort=semver&color=7657ff)](https://github.com/AhmadBinTahir/DevSuite/releases)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Qt](https://img.shields.io/badge/UI-PyQt6-41CD52?logo=qt&logoColor=white)](https://www.riverbankcomputing.com/software/pyqt/)
[![License](https://img.shields.io/github/license/AhmadBinTahir/DevSuite?color=22c55e)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-25%20passing-22c55e)](tests)
[![Catalog](https://img.shields.io/badge/catalog-123%20tools-0ea5e9)](#tool-catalog)
[![Stacks](https://img.shields.io/badge/stacks-21-f59e0b)](#curated-stacks)
[![Contributions](https://img.shields.io/badge/contributions-welcome-ec4899)](CONTRIBUTING.md)

**A safe, open-source desktop and CLI workbench for discovering, installing, validating, and troubleshooting complete developer environments.**

[Get started](#quick-start) · [Explore features](#why-devsuite) · [Browse the catalog](#tool-catalog) · [Read the docs](#documentation) · [Contribute](CONTRIBUTING.md)

</div>

---

## Why DevSuite?

Setting up a development machine usually means searching for dozens of installers, remembering package-manager IDs, resolving dependencies, and debugging PATH problems. DevSuite puts that workflow in one transparent, cross-platform environment manager.

It scans the machine, explains what is missing or unhealthy, builds dependency-aware installation plans, and verifies the result. Every system-changing command is shown before it runs and requires explicit approval.

| Capability | What you get |
| :--- | :--- |
| **Environment intelligence** | Fast PATH and Windows registry discovery with installed, missing, outdated, broken, and conflicting states. |
| **123-tool catalog** | Developer runtimes, AI coding agents, local AI, editors, office apps, cloud CLIs, browsers, communication apps, and diagnostics. |
| **21 curated stacks** | Install coherent workstation profiles instead of collecting tools one at a time. |
| **Safe orchestration** | Preview-first lifecycle plans, dependency ordering, command validation, no-shell execution, timeouts, and captured logs. |
| **Built-in recovery** | Setup notes, authentication guidance, verification commands, and practical troubleshooting for every catalog entry. |
| **Desktop + CLI** | A polished PyQt6 workbench for people and a JSON-capable CLI for scripts and automation. |
| **Private by design** | Machine scans and recommendations remain local; DevSuite does not upload your environment inventory. |

## Product tour

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/devsuite-dark-3.1.png">
  <source media="(prefers-color-scheme: light)" srcset="docs/devsuite-overview.png">
  <img src="docs/devsuite-overview.png" alt="DevSuite desktop overview showing environment health and recommended actions" width="100%">
</picture>

<table>
  <tr>
    <td width="50%">
      <img src="docs/devsuite-ai-catalog-light.png" alt="DevSuite AI catalog with Codex setup and recovery guidance" />
      <br /><strong>AI catalog and recovery guidance</strong>
    </td>
    <td width="50%">
      <img src="docs/devsuite-compact-light.png" alt="DevSuite compact responsive light theme" />
      <br /><strong>Compact, responsive light workspace</strong>
    </td>
  </tr>
</table>

DevSuite includes persistent **Dark**, **Graphite**, and **Light** themes. The theme switcher sits in the top bar and saves your choice immediately.

## Quick start

### Requirements

- Python 3.10 or newer
- Windows 10/11, macOS, or a modern Linux distribution
- A supported system package manager for installation actions: Winget, Homebrew, or APT

### Install from source

```bash
git clone https://github.com/AhmadBinTahir/DevSuite.git
cd DevSuite
python -m venv .venv
```

Activate the virtual environment:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

Install and launch:

```bash
python -m pip install -e .
devsuite
```

You can also launch the desktop explicitly with `devsuite-gui`, or run without installing:

```bash
python -m devsuite
```

> [!IMPORTANT]
> DevSuite never silently installs software. Installation, update, and removal plans are previews until you explicitly add `--approve` or approve them in the desktop app.

## Tool catalog

The built-in catalog covers **123 tools across 14 categories**. A source-tree plugin demonstrates how teams can extend it without changing the core package.

<details open>
<summary><strong>AI coding agents and assistants</strong></summary>

- OpenAI Codex CLI, Claude Code, Gemini CLI, GitHub Copilot CLI, OpenCode, and Qwen Code
- Cursor, Windsurf, Zed, Claude Desktop, ChatGPT, Poe, Msty, Cherry Studio, Chatbox, and AI Shell
- Ollama, LM Studio, Jan, GPT4All, and other local/private AI workflows

</details>

<details>
<summary><strong>Development runtimes and frameworks</strong></summary>

- Node.js, Python, Go, Rust, Java, PHP, Ruby, .NET, Flutter, Android tooling, and package managers
- React/Next.js, Vue/Nuxt, Angular, Laravel, Django, FastAPI, data science, mobile, and game-development stacks

</details>

<details>
<summary><strong>Editors, terminals, databases, and APIs</strong></summary>

- Visual Studio Code, Visual Studio, JetBrains Toolbox, Sublime Text, Neovim, and Notepad++
- Git, GitHub CLI, GitLab CLI, Docker, DBeaver, Postman, Insomnia, HTTPie, jq, ripgrep, fd, fzf, and just

</details>

<details>
<summary><strong>Cloud, DevOps, and infrastructure</strong></summary>

- AWS CLI, Azure CLI, Google Cloud CLI, doctl, Kubernetes, Helm, Minikube, kind, Terraform, OpenTofu, and Pulumi

</details>

<details>
<summary><strong>Office and everyday workstation</strong></summary>

- Microsoft 365, LibreOffice, ONLYOFFICE, Acrobat Reader, Thunderbird, Notion, Obsidian, and Joplin
- Slack, Microsoft Teams, Zoom, Discord, Chrome, Firefox, Brave, Vivaldi, VLC, PowerToys, ShareX, 7-Zip, Bitwarden, and Everything

</details>

<details>
<summary><strong>Debugging and diagnostics</strong></summary>

- WinDbg, Sysinternals Suite, mitmproxy, ILSpy, Fiddler Classic, and catalog-specific verification checks

</details>

Use the CLI to search or inspect the catalog:

```bash
devsuite catalog --category ai_agents
devsuite catalog --category office --json
devsuite guide codex
devsuite guide ollama
```

## Curated stacks

Stacks are reviewed, dependency-aware workstation profiles. They use the same catalog and safety model as individual tools.

| Focus | Included presets |
| :--- | :--- |
| **AI** | AI Coding Studio, AI Desktop Lab, Local AI Lab |
| **Web & app** | Modern Web, Python Backend, Mobile Development, Game Development |
| **Office** | Microsoft Office Setup, Open Office Setup, Everyday Workstation |
| **Cloud & data** | Multi-Cloud Platform, Cloud Native, Data Professional, Data Science |
| **Developer experience** | Terminal Power User, Debug Workstation, Security Workstation, Creator Workstation |
| **Collaboration** | Communication Essentials and Git/GitHub workflows |

```bash
devsuite stacks
devsuite stacks ai-coding
devsuite install ai-coding       # preview only
devsuite install ai-coding --approve
```

## CLI reference

| Command | Purpose |
| :--- | :--- |
| `devsuite scan` | Detect installed tools and versions. |
| `devsuite status` | Summarize machine health and next actions. |
| `devsuite catalog` | Browse tools, optionally by category. |
| `devsuite stacks [key]` | List or inspect curated workstation stacks. |
| `devsuite guide <tool>` | Show setup, authentication, and recovery guidance. |
| `devsuite install <target>` | Preview or approve a tool, category, or stack install. |
| `devsuite update <target>` | Preview or approve catalog-supported updates. |
| `devsuite uninstall <target>` | Preview or approve removals. |
| `devsuite test [all\|tool]` | Run tool and environment verification. |
| `devsuite recommend` | Generate private local recommendations. |
| `devsuite config show\|set` | Inspect or update configuration. |
| `devsuite plugins` | List discovered source-tree plugins. |

Most read commands support `--json`. Use a portable configuration file with:

```bash
devsuite --config ./devsuite.config.json status --json
```

The `DEVSUITE_CONFIG` environment variable provides the same override. See the [complete CLI guide](docs/CLI.md) for examples and exit-code behavior.

## Safety architecture

```text
selection → dependency resolution → command preview → explicit approval
          → safety validation → no-shell execution → verification → re-scan
```

DevSuite rejects shell chaining, command substitution, and download-to-shell patterns. Commands execute sequentially without a shell, with timeouts and captured logs. Package managers can still request native operating-system elevation; DevSuite does not bypass those prompts.

Read [SECURITY.md](SECURITY.md) for vulnerability reporting and [docs/SAFETY.md](docs/SAFETY.md) for the complete trust model.

## Architecture

```text
devsuite/
├── gui.py              desktop shell and workflows
├── theme.py            design tokens and Qt stylesheet
├── widgets.py          reusable interface primitives
├── registry.py         core cross-platform tool catalog
├── catalog_extra.py    AI, office, cloud, productivity, and debug catalog
├── stacks.py           curated stack definitions
├── scanner.py          detection and version probing
├── orchestrator.py     approved lifecycle execution
├── testing_engine.py   verification checks
├── advisor.py          private local setup guidance
├── cli.py              scriptable command-line interface
└── plugins.py          isolated source plugin loader
```

The desktop and CLI share the same registry, scanner, safety checks, orchestration engine, and configuration. There is no hidden installer path unique to the GUI.

## Development

```bash
python -m pip install -e ".[dev]"
python -m pytest
python -m compileall -q devsuite plugins tests
```

The test suite includes registry integrity, CLI behavior, configuration migration, command safety, scanner behavior, orchestration failures, and headless GUI smoke coverage.

## Documentation

| Guide | Description |
| :--- | :--- |
| [CLI reference](docs/CLI.md) | Commands, JSON output, configuration, and automation examples. |
| [Catalog guide](docs/CATALOG.md) | Tool metadata, package recipes, dependencies, and verification. |
| [Plugin guide](docs/PLUGINS.md) | Extend DevSuite safely with source-tree plugins. |
| [Safety model](docs/SAFETY.md) | Execution boundaries, approvals, and threat assumptions. |
| [Troubleshooting](docs/TROUBLESHOOTING.md) | Common install, PATH, Qt, and package-manager issues. |
| [Roadmap](ROADMAP.md) | Current priorities and future directions. |
| [Changelog](CHANGELOG.md) | Released changes by version. |

## Contributing

Contributions are welcome—especially verified package recipes, platform coverage, accessibility improvements, tests, and translations.

1. Read [CONTRIBUTING.md](CONTRIBUTING.md).
2. Choose an existing issue or open a focused proposal.
3. Create a branch and include tests for behavioral changes.
4. Open a pull request using the repository template.

Please use the dedicated [tool request](https://github.com/AhmadBinTahir/DevSuite/issues/new?template=tool-request.yml) form for catalog additions and the private security channel described in [SECURITY.md](SECURITY.md) for vulnerabilities.

## Community and support

- [Ask for help](SUPPORT.md)
- [Report a bug](https://github.com/AhmadBinTahir/DevSuite/issues/new?template=bug-report.yml)
- [Request a feature](https://github.com/AhmadBinTahir/DevSuite/issues/new?template=feature-request.yml)
- [Review project governance](GOVERNANCE.md)
- [Read the code of conduct](CODE_OF_CONDUCT.md)

## Platform support

| Platform | Detection | Package recipes | GUI | CI |
| :--- | :---: | :---: | :---: | :---: |
| Windows 10/11 | ✅ | Winget | ✅ | ✅ |
| Ubuntu / Debian | ✅ | APT | ✅ | ✅ |
| macOS | ✅ | Homebrew | ✅ | Planned |

Not every third-party tool has a trustworthy recipe on every platform. When a safe recipe is unavailable, DevSuite marks the action unavailable instead of inventing a command.

## License

DevSuite is released under the [MIT License](LICENSE). Third-party products discovered or installed through the catalog retain their own licenses, terms, and trademarks.

---

<div align="center">
  Built for developers who want a powerful workstation without mystery installers.
  <br /><br />
  <a href="https://github.com/AhmadBinTahir/DevSuite">⭐ Star DevSuite</a> ·
  <a href="https://github.com/AhmadBinTahir/DevSuite/issues">Help shape the roadmap</a>
</div>
