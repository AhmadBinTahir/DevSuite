# Plugin guide

DevSuite supports trusted source-tree plugins for local catalog extensions and development experiments.

## Minimal plugin

Create a Python file in `plugins/` that exports `register_plugin(registry)`:

```python
from devsuite.models import ToolDefinition


def register_plugin(registry):
    registry.register(
        ToolDefinition(
            key="example",
            name="Example Tool",
            category="developer_tools",
            description="An example trusted local extension.",
            detect_commands=["example"],
        )
    )
```

Use `plugins/sample_kotlin_plugin.py` as the maintained example and run:

```bash
devsuite plugins
devsuite catalog
```

## Rules

- Registration should be deterministic and fast.
- Do not install software or access the network at import time.
- Do not read credentials or unrelated user files.
- Use unique tool keys that do not shadow built-in entries.
- Follow the same package-recipe rules as the built-in catalog.
- Include clear setup and recovery guidance.

## Security

Plugins are Python code executed with the current user's permissions. DevSuite isolates plugin failures so one broken plugin does not crash startup, but it is not a sandbox. Only run plugins from authors you trust and review their source before use.

## Distribution

The current plugin mechanism is intentionally local and source-based. A signed extension registry is a future roadmap item; do not present source plugins as verified by the DevSuite project.
