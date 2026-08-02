# Command-line reference

The DevSuite CLI exposes the same catalog, scanner, safety checks, lifecycle planning, and configuration used by the desktop application.

## Entry points

```bash
devsuite <command>
python -m devsuite <command>
devsuite --cli <command>  # compatibility form
```

Running `devsuite` with no command opens the desktop interface.

## Global options

```text
--config PATH   use a specific configuration file
--version       print the DevSuite version
--help          show command help
```

Set `DEVSUITE_CONFIG` to define a portable configuration path for every command in the current environment.

## Inspect the machine

```bash
devsuite scan
devsuite scan --json
devsuite scan --no-registry
devsuite scan --no-versions
devsuite status
devsuite status --json
```

`scan` refreshes tool states. `status` presents the latest environment summary and recommendations.

## Browse tools and stacks

```bash
devsuite catalog
devsuite catalog --category ai_agents
devsuite catalog --category office --json
devsuite stacks
devsuite stacks ai-coding
devsuite guide codex
devsuite guide ollama --json
```

Tool keys and stack keys are stable automation identifiers. Display names can change without changing those keys.

## Lifecycle operations

```bash
devsuite install modern-web
devsuite install codex
devsuite update node
devsuite uninstall cursor
```

These commands print a plan and do not modify the machine. Execute only after reviewing the plan:

```bash
devsuite install modern-web --approve
```

Dependencies are resolved before execution. Each command is validated and run sequentially without a shell.

## Verification

```bash
devsuite test all
devsuite test node
devsuite test codex --json
```

Verification can include command discovery, version probing, and catalog-specific checks. A package-manager success does not replace verification.

## Recommendations

```bash
devsuite recommend
devsuite recommend --json
```

Recommendations are deterministic and local. DevSuite does not send the machine inventory to an AI service.

## Configuration

```bash
devsuite config show
devsuite config show --json
devsuite config set theme light
```

The desktop writes through the same configuration layer. Unknown or malformed configuration data is handled defensively and does not prevent startup.

## Plugins

```bash
devsuite plugins
devsuite plugins --json
```

Source-tree plugins are intended for development and trusted local extensions. Review plugin code before running it.

## JSON automation

Commands with `--json` write machine-readable data to standard output. Human diagnostics and failures use standard error where practical. Scripts should also check the process exit code rather than parsing prose.

PowerShell example:

```powershell
$status = devsuite status --json | ConvertFrom-Json
$status
```

Shell example:

```bash
devsuite catalog --category ai_agents --json | jq '.[].key'
```

## Troubleshooting

If the executable is unavailable after installation, activate the intended virtual environment or run `python -m devsuite`. See [Troubleshooting](TROUBLESHOOTING.md) for package-manager, PATH, Qt, and permissions issues.
