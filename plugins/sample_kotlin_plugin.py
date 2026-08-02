from devsuite.models import ToolDefinition


def register_plugin(registry) -> None:
    registry.register(
        ToolDefinition(
            key="kotlin",
            name="Kotlin",
            category="app",
            description="Kotlin compiler",
            install_commands={
                "windows": ["winget install JetBrains.KotlinCompiler"],
                "linux": ["sudo apt-get update", "sudo apt-get install -y kotlin"],
                "darwin": ["brew install kotlin"],
            },
            update_commands={
                "windows": ["winget upgrade JetBrains.KotlinCompiler"],
                "linux": ["sudo apt-get update", "sudo apt-get install -y --only-upgrade kotlin"],
                "darwin": ["brew upgrade kotlin"],
            },
            uninstall_commands={
                "windows": ["winget uninstall JetBrains.KotlinCompiler"],
                "linux": ["sudo apt-get remove -y kotlin"],
                "darwin": ["brew uninstall kotlin"],
            },
            verify_commands=["kotlinc -version"],
            config_options={"jvm_target": "17"},
            dependencies=["git"],
            recommended=False,
            detect_binaries=["kotlinc"],
        )
    )
