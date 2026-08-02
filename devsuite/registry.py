from __future__ import annotations

from collections import defaultdict

from devsuite.catalog_extra import extended_tools
from devsuite.models import ToolDefinition


def _cmds(
    *,
    winget_id: str | None = None,
    apt_pkg: str | None = None,
    brew_pkg: str | None = None,
    brew_cask: bool = False,
    choco_id: str | None = None,
) -> tuple[dict[str, list[str]], dict[str, list[str]], dict[str, list[str]], dict[str, list[str]]]:
    win_install: list[str] = []
    win_update: list[str] = []
    win_uninstall: list[str] = []
    if winget_id:
        win_install.append(f"winget install {winget_id}")
        win_update.append(f"winget upgrade {winget_id}")
        win_uninstall.append(f"winget uninstall {winget_id}")
    elif choco_id:
        win_install.append(f"choco install {choco_id} -y")
        win_update.append(f"choco upgrade {choco_id} -y")
        win_uninstall.append(f"choco uninstall {choco_id} -y")

    linux_install = ["sudo apt-get update", f"sudo apt-get install -y {apt_pkg}"] if apt_pkg else []
    linux_update = ["sudo apt-get update", f"sudo apt-get install -y --only-upgrade {apt_pkg}"] if apt_pkg else []
    linux_uninstall = [f"sudo apt-get remove -y {apt_pkg}"] if apt_pkg else []

    brew_prefix = "brew install --cask" if brew_cask else "brew install"
    brew_upgrade = "brew upgrade --cask" if brew_cask else "brew upgrade"
    brew_uninstall = "brew uninstall --cask" if brew_cask else "brew uninstall"
    mac_install = [f"{brew_prefix} {brew_pkg}"] if brew_pkg else []
    mac_update = [f"{brew_upgrade} {brew_pkg}"] if brew_pkg else []
    mac_uninstall = [f"{brew_uninstall} {brew_pkg}"] if brew_pkg else []

    install = {"windows": win_install, "linux": linux_install, "darwin": mac_install}
    update = {"windows": win_update, "linux": linux_update, "darwin": mac_update}
    uninstall = {"windows": win_uninstall, "linux": linux_uninstall, "darwin": mac_uninstall}
    rollback = {"windows": win_uninstall, "linux": linux_uninstall, "darwin": mac_uninstall}
    return install, update, uninstall, rollback


def _tool(
    *,
    key: str,
    name: str,
    category: str,
    description: str,
    verify_commands: list[str],
    detect_binaries: list[str],
    config_options: dict,
    winget_id: str | None = None,
    apt_pkg: str | None = None,
    brew_pkg: str | None = None,
    brew_cask: bool = False,
    choco_id: str | None = None,
    dependencies: list[str] | None = None,
    min_version: str | None = None,
    recommended: bool = False,
    version_command: list[str] | None = None,
    detect_command: list[str] | None = None,
) -> ToolDefinition:
    install, update, uninstall, rollback = _cmds(
        winget_id=winget_id,
        apt_pkg=apt_pkg,
        brew_pkg=brew_pkg,
        brew_cask=brew_cask,
        choco_id=choco_id,
    )
    return ToolDefinition(
        key=key,
        name=name,
        category=category,
        description=description,
        install_commands=install,
        update_commands=update,
        uninstall_commands=uninstall,
        rollback_commands=rollback,
        verify_commands=verify_commands,
        config_options=config_options,
        dependencies=dependencies or [],
        detect_binaries=detect_binaries,
        detect_command=detect_command,
        min_version=min_version,
        recommended=recommended,
        version_command=version_command or ["--version"],
    )


def _builtin_tools() -> list[ToolDefinition]:
    return [
        # Web Development
        _tool(
            key="nodejs",
            name="Node.js",
            category="web",
            description="JavaScript runtime and package ecosystem",
            verify_commands=["node -v", "npm -v", "node -e \"console.log('devsuite-node-ok')\""],
            detect_binaries=["node"],
            config_options={"version_selector": True, "package_managers": ["npm", "yarn", "pnpm"], "global_packages": ["typescript"]},
            winget_id="OpenJS.NodeJS.LTS",
            apt_pkg="nodejs npm",
            brew_pkg="node",
            recommended=True,
            min_version="18.0.0",
        ),
        _tool(
            key="bun",
            name="Bun",
            category="web",
            description="Fast JavaScript runtime and toolkit",
            verify_commands=["bun --version"],
            detect_binaries=["bun"],
            config_options={"package_manager_default": True},
            winget_id="Oven-sh.Bun",
            brew_pkg="oven-sh/bun/bun",
        ),
        _tool(
            key="pnpm",
            name="pnpm",
            category="web",
            description="Fast, disk-efficient JavaScript package manager",
            verify_commands=["pnpm --version"],
            detect_binaries=["pnpm"],
            config_options={"store_dir": "", "strict_peer_dependencies": False},
            winget_id="pnpm.pnpm",
            brew_pkg="pnpm",
            dependencies=["nodejs"],
            recommended=True,
        ),
        _tool(
            key="yarn",
            name="Yarn",
            category="web",
            description="JavaScript package manager with workspace support",
            verify_commands=["yarn --version"],
            detect_binaries=["yarn"],
            config_options={"node_linker": "node-modules"},
            winget_id="Yarn.Yarn",
            brew_pkg="yarn",
            dependencies=["nodejs"],
        ),
        _tool(
            key="deno",
            name="Deno",
            category="web",
            description="Secure JavaScript/TypeScript runtime",
            verify_commands=["deno --version"],
            detect_binaries=["deno"],
            config_options={"permissions_policy": "strict"},
            winget_id="DenoLand.Deno",
            brew_pkg="deno",
        ),
        _tool(
            key="php",
            name="PHP",
            category="web",
            description="Server-side scripting language",
            verify_commands=["php -v"],
            detect_binaries=["php"],
            config_options={"version_selector": "latest", "extensions": ["mbstring", "curl", "pdo"]},
            winget_id="PHP.PHP.8.3",
            apt_pkg="php php-cli php-common php-curl php-mbstring php-xml php-zip",
            brew_pkg="php",
            recommended=True,
            min_version="8.1.0",
        ),
        _tool(
            key="composer",
            name="Composer",
            category="web",
            description="PHP dependency manager",
            verify_commands=["composer --version"],
            detect_binaries=["composer"],
            config_options={"preferred_install": "dist", "global_packages": ["laravel/installer"]},
            apt_pkg="composer",
            brew_pkg="composer",
            dependencies=["php"],
            recommended=True,
        ),
        _tool(
            key="laravel",
            name="Laravel Installer",
            category="web",
            description="Laravel application installer",
            verify_commands=["laravel --version"],
            detect_binaries=["laravel"],
            config_options={"new_project_preset": "api"},
            brew_pkg="laravel-installer",
            dependencies=["composer", "php"],
        ),
        _tool(
            key="symfony",
            name="Symfony CLI",
            category="web",
            description="Symfony framework tooling",
            verify_commands=["symfony version"],
            detect_binaries=["symfony"],
            config_options={"local_server_tls": True},
            brew_pkg="symfony-cli/tap/symfony-cli",
            dependencies=["php"],
        ),
        _tool(
            key="git",
            name="Git",
            category="web",
            description="Version control system",
            verify_commands=["git --version"],
            detect_binaries=["git"],
            config_options={"default_branch": "main"},
            winget_id="Git.Git",
            apt_pkg="git",
            brew_pkg="git",
            recommended=True,
        ),
        _tool(
            key="vscode",
            name="Visual Studio Code",
            category="web",
            description="Code editor",
            verify_commands=["code --version"],
            detect_binaries=["code"],
            config_options={"extensions": ["ms-python.python", "esbenp.prettier-vscode"]},
            winget_id="Microsoft.VisualStudioCode",
            brew_pkg="visual-studio-code",
            brew_cask=True,
            recommended=True,
        ),
        _tool(
            key="githubcli",
            name="GitHub CLI",
            category="web",
            description="GitHub workflows, pull requests, and releases from the terminal",
            verify_commands=["gh --version"],
            detect_binaries=["gh"],
            config_options={"git_protocol": "https"},
            winget_id="GitHub.cli",
            apt_pkg="gh",
            brew_pkg="gh",
            dependencies=["git"],
            recommended=True,
        ),
        _tool(
            key="postman",
            name="Postman",
            category="web",
            description="API client and test platform",
            verify_commands=["postman --version"],
            detect_binaries=["postman"],
            config_options={"collections_sync": True},
            winget_id="Postman.Postman",
            brew_pkg="postman",
            brew_cask=True,
        ),
        _tool(
            key="nginx",
            name="Nginx",
            category="web",
            description="High-performance web server",
            verify_commands=["nginx -v"],
            detect_binaries=["nginx"],
            config_options={"http_port": 80, "php_fpm_integration": True},
            winget_id="nginxinc.nginx",
            apt_pkg="nginx",
            brew_pkg="nginx",
        ),
        _tool(
            key="apache",
            name="Apache HTTP Server",
            category="web",
            description="HTTP server for web workloads",
            verify_commands=["httpd -v"],
            detect_binaries=["httpd", "apache2"],
            config_options={"http_port": 80, "modules": ["rewrite"]},
            apt_pkg="apache2",
            brew_pkg="httpd",
        ),
        # App Development
        _tool(
            key="python",
            name="Python",
            category="app",
            description="Python runtime and package tooling",
            verify_commands=["python --version", "pip --version", "python -c \"print('devsuite-python-ok')\""],
            detect_binaries=["python", "python3"],
            config_options={"pyenv_support": True, "venv_default": True, "package_presets": ["requests", "pytest"]},
            winget_id="Python.Python.3.12",
            apt_pkg="python3 python3-pip python3-venv",
            brew_pkg="python",
            recommended=True,
            min_version="3.10.0",
        ),
        _tool(
            key="java",
            name="OpenJDK",
            category="app",
            description="Java runtime and compiler",
            verify_commands=["java -version", "javac -version"],
            detect_binaries=["java"],
            config_options={"jdk_version": "21"},
            winget_id="Microsoft.OpenJDK.21",
            apt_pkg="openjdk-21-jdk",
            brew_pkg="openjdk@21",
            recommended=True,
        ),
        _tool(
            key="uv",
            name="uv",
            category="app",
            description="Fast Python project, environment, and package manager",
            verify_commands=["uv --version"],
            detect_binaries=["uv"],
            config_options={"managed_python": True},
            winget_id="astral-sh.uv",
            brew_pkg="uv",
            recommended=True,
        ),
        _tool(
            key="ruff",
            name="Ruff",
            category="app",
            description="Fast Python linter and formatter",
            verify_commands=["ruff --version"],
            detect_binaries=["ruff"],
            config_options={"line_length": 100, "format_on_save": True},
            winget_id="astral-sh.ruff",
            brew_pkg="ruff",
            dependencies=["python"],
        ),
        _tool(
            key="poetry",
            name="Poetry",
            category="app",
            description="Python dependency and packaging workflow",
            verify_commands=["poetry --version"],
            detect_binaries=["poetry"],
            config_options={"virtualenvs_in_project": True},
            brew_pkg="poetry",
            dependencies=["python"],
        ),
        _tool(
            key="dotnet",
            name=".NET SDK",
            category="app",
            description=".NET development SDK",
            verify_commands=["dotnet --version"],
            detect_binaries=["dotnet"],
            config_options={"sdk_version": "latest"},
            winget_id="Microsoft.DotNet.SDK.8",
            apt_pkg="dotnet-sdk-8.0",
            brew_pkg="dotnet",
            recommended=True,
        ),
        _tool(
            key="golang",
            name="Go",
            category="app",
            description="Go language toolchain",
            verify_commands=["go version"],
            detect_binaries=["go"],
            config_options={"gopath": "", "module_proxy": "https://proxy.golang.org"},
            winget_id="GoLang.Go",
            apt_pkg="golang-go",
            brew_pkg="go",
        ),
        _tool(
            key="rust",
            name="Rust",
            category="app",
            description="Rust compiler and Cargo",
            verify_commands=["rustc --version", "cargo --version"],
            detect_binaries=["rustc", "cargo"],
            config_options={"toolchain": "stable"},
            winget_id="Rustlang.Rustup",
            apt_pkg="rustc cargo",
            brew_pkg="rust",
        ),
        _tool(
            key="flutter",
            name="Flutter",
            category="app",
            description="Cross-platform app SDK",
            verify_commands=["flutter --version"],
            detect_binaries=["flutter"],
            config_options={"android_toolchain": True, "ios_toolchain": True},
            brew_pkg="flutter",
        ),
        _tool(
            key="androidstudio",
            name="Android Studio",
            category="app",
            description="Android IDE and SDK manager",
            verify_commands=["studio64.exe --help"],
            detect_binaries=["studio64", "studio.sh"],
            config_options={"sdk_auto_install": True, "emulator": True},
            winget_id="Google.AndroidStudio",
            brew_pkg="android-studio",
            brew_cask=True,
        ),
        _tool(
            key="mysql",
            name="MySQL",
            category="app",
            description="Relational database server",
            verify_commands=["mysql --version"],
            detect_binaries=["mysql"],
            config_options={"port": 3306, "root_auth_plugin": "caching_sha2_password"},
            winget_id="Oracle.MySQL",
            apt_pkg="mysql-server mysql-client",
            brew_pkg="mysql",
            recommended=True,
        ),
        _tool(
            key="postgresql",
            name="PostgreSQL",
            category="app",
            description="Advanced relational database",
            verify_commands=["psql --version"],
            detect_binaries=["psql"],
            config_options={"port": 5432, "extensions": ["uuid-ossp"]},
            winget_id="PostgreSQL.PostgreSQL.18",
            apt_pkg="postgresql postgresql-contrib",
            brew_pkg="postgresql",
            recommended=True,
        ),
        _tool(
            key="sqlite",
            name="SQLite",
            category="app",
            description="Embedded SQL database engine",
            verify_commands=["sqlite3 --version"],
            detect_binaries=["sqlite3"],
            config_options={"journal_mode": "wal"},
            apt_pkg="sqlite3",
            brew_pkg="sqlite",
        ),
        _tool(
            key="redis",
            name="Redis",
            category="app",
            description="In-memory data store and cache",
            verify_commands=["redis-server --version"],
            detect_binaries=["redis-server", "redis-cli"],
            config_options={"port": 6379, "append_only": True},
            winget_id="Memurai.MemuraiDeveloper",
            apt_pkg="redis-server",
            brew_pkg="redis",
        ),
        _tool(
            key="mongodb",
            name="MongoDB Community",
            category="app",
            description="Document database for modern application stacks",
            verify_commands=["mongod --version"],
            detect_binaries=["mongod", "mongosh"],
            config_options={"port": 27017, "service": True},
            winget_id="MongoDB.Server",
            brew_pkg="mongodb-community",
        ),
        # Game Development
        _tool(
            key="unity",
            name="Unity Hub",
            category="game",
            description="Unity game development platform",
            verify_commands=["unityhub --version"],
            detect_binaries=["unityhub"],
            config_options={"editor_versions": ["LTS"]},
            winget_id="Unity.UnityHub",
            brew_pkg="unity-hub",
            brew_cask=True,
            recommended=True,
        ),
        _tool(
            key="unreal",
            name="Unreal Engine",
            category="game",
            description="High-fidelity game engine",
            verify_commands=["UnrealEditor --version"],
            detect_binaries=["UnrealEditor"],
            config_options={"engine_branch": "stable"},
            winget_id="EpicGames.EpicGamesLauncher",
            brew_pkg="epic-games",
            brew_cask=True,
        ),
        _tool(
            key="cmake",
            name="CMake",
            category="game",
            description="Cross-platform build system",
            verify_commands=["cmake --version"],
            detect_binaries=["cmake"],
            config_options={"generator": "Ninja"},
            winget_id="Kitware.CMake",
            apt_pkg="cmake",
            brew_pkg="cmake",
            recommended=True,
        ),
        _tool(
            key="ninja",
            name="Ninja",
            category="game",
            description="High-speed build system",
            verify_commands=["ninja --version"],
            detect_binaries=["ninja"],
            config_options={"parallel_jobs": "auto"},
            winget_id="Ninja-build.Ninja",
            apt_pkg="ninja-build",
            brew_pkg="ninja",
        ),
        _tool(
            key="sdl2",
            name="SDL2",
            category="game",
            description="Cross-platform multimedia/game library",
            verify_commands=["sdl2-config --version"],
            detect_binaries=["sdl2-config"],
            config_options={"audio_backend": "default"},
            apt_pkg="libsdl2-dev",
            brew_pkg="sdl2",
        ),
        # AI / ML
        _tool(
            key="conda",
            name="Miniconda",
            category="ai_ml",
            description="Python environment and package manager",
            verify_commands=["conda --version"],
            detect_binaries=["conda"],
            config_options={"channels": ["conda-forge"], "auto_activate_base": False},
            winget_id="Anaconda.Miniconda3",
            brew_pkg="miniconda",
            brew_cask=True,
            recommended=True,
        ),
        _tool(
            key="jupyter",
            name="JupyterLab",
            category="ai_ml",
            description="Interactive notebook environment",
            verify_commands=["jupyter --version"],
            detect_binaries=["jupyter"],
            config_options={"default_kernel": "python3"},
            winget_id="ProjectJupyter.JupyterLab",
            apt_pkg="jupyter-core",
            brew_pkg="jupyterlab",
        ),
        _tool(
            key="pytorch",
            name="PyTorch",
            category="ai_ml",
            description="Deep learning framework",
            verify_commands=["python -c \"import torch; print(torch.__version__)\""],
            detect_binaries=["python"],
            config_options={"cuda": True},
            dependencies=["python"],
            detect_command=["-c", "import torch; print(torch.__version__)"],
        ),
        _tool(
            key="tensorflow",
            name="TensorFlow",
            category="ai_ml",
            description="Machine learning framework",
            verify_commands=["python -c \"import tensorflow as tf; print(tf.__version__)\""],
            detect_binaries=["python"],
            config_options={"gpu_support": True},
            dependencies=["python"],
            detect_command=["-c", "import tensorflow as tf; print(tf.__version__)"],
        ),
        _tool(
            key="cuda",
            name="NVIDIA CUDA Toolkit",
            category="ai_ml",
            description="GPU acceleration toolkit",
            verify_commands=["nvidia-smi"],
            detect_binaries=["nvidia-smi"],
            config_options={"cudnn": True},
            winget_id="Nvidia.CUDA",
        ),
        # Cybersecurity
        _tool(
            key="nmap",
            name="Nmap",
            category="cybersecurity",
            description="Network scanner and mapper",
            verify_commands=["nmap --version"],
            detect_binaries=["nmap"],
            config_options={"default_scan_profile": "safe"},
            winget_id="Insecure.Nmap",
            apt_pkg="nmap",
            brew_pkg="nmap",
            recommended=True,
        ),
        _tool(
            key="ollama",
            name="Ollama",
            category="ai_ml",
            description="Run and manage open-weight language models locally",
            verify_commands=["ollama --version"],
            detect_binaries=["ollama"],
            config_options={"host": "127.0.0.1:11434", "models": []},
            winget_id="Ollama.Ollama",
            brew_pkg="ollama",
            recommended=True,
        ),
        _tool(
            key="lmstudio",
            name="LM Studio",
            category="ai_ml",
            description="Desktop workspace for discovering and serving local AI models",
            verify_commands=["lms --version"],
            detect_binaries=["lms"],
            config_options={"local_server": True},
            winget_id="ElementLabs.LMStudio",
            brew_pkg="lm-studio",
            brew_cask=True,
        ),
        _tool(
            key="wireshark",
            name="Wireshark",
            category="cybersecurity",
            description="Packet analysis tool",
            verify_commands=["wireshark --version"],
            detect_binaries=["wireshark", "tshark"],
            config_options={"npcap": True},
            winget_id="WiresharkFoundation.Wireshark",
            apt_pkg="wireshark",
            brew_pkg="wireshark",
            brew_cask=True,
            recommended=True,
        ),
        _tool(
            key="sqlmap",
            name="sqlmap",
            category="cybersecurity",
            description="SQL injection testing tool",
            verify_commands=["sqlmap --version"],
            detect_binaries=["sqlmap"],
            config_options={"risk_level": 1},
            apt_pkg="sqlmap",
            brew_pkg="sqlmap",
        ),
        _tool(
            key="metasploit",
            name="Metasploit Framework",
            category="cybersecurity",
            description="Penetration testing framework",
            verify_commands=["msfconsole --version"],
            detect_binaries=["msfconsole"],
            config_options={"db_autoconnect": True},
            brew_pkg="metasploit",
        ),
        _tool(
            key="burpsuite",
            name="Burp Suite Community",
            category="cybersecurity",
            description="Web application security testing",
            verify_commands=["java -version"],
            detect_binaries=["burpsuite", "BurpSuiteCommunity"],
            config_options={"embedded_browser": True},
            winget_id="PortSwigger.BurpSuite.Community",
            brew_pkg="burp-suite",
            brew_cask=True,
            dependencies=["java"],
        ),
        # DevOps
        _tool(
            key="docker",
            name="Docker",
            category="devops",
            description="Container runtime and developer platform",
            verify_commands=["docker --version", "docker compose version"],
            detect_binaries=["docker"],
            config_options={"wsl_integration": True, "kubernetes": False, "resource_allocation": {"cpus": 2, "memory_gb": 4}},
            winget_id="Docker.DockerDesktop",
            apt_pkg="docker.io docker-compose",
            brew_pkg="docker",
            brew_cask=True,
            recommended=True,
        ),
        _tool(
            key="kubectl",
            name="kubectl",
            category="devops",
            description="Kubernetes CLI",
            verify_commands=["kubectl version --client"],
            detect_binaries=["kubectl"],
            config_options={"default_namespace": "default"},
            winget_id="Kubernetes.kubectl",
            brew_pkg="kubectl",
            recommended=True,
        ),
        _tool(
            key="helm",
            name="Helm",
            category="devops",
            description="Kubernetes package manager",
            verify_commands=["helm version"],
            detect_binaries=["helm"],
            config_options={"repo_sync_on_start": True},
            winget_id="Helm.Helm",
            brew_pkg="helm",
        ),
        _tool(
            key="terraform",
            name="Terraform",
            category="devops",
            description="Infrastructure as code",
            verify_commands=["terraform version"],
            detect_binaries=["terraform"],
            config_options={"provider_cache": True},
            winget_id="Hashicorp.Terraform",
            brew_pkg="terraform",
            recommended=True,
        ),
        _tool(
            key="ansible",
            name="Ansible",
            category="devops",
            description="Automation and configuration management",
            verify_commands=["ansible --version"],
            detect_binaries=["ansible"],
            config_options={"inventory_path": "./inventory"},
            apt_pkg="ansible",
            brew_pkg="ansible",
        ),
        _tool(
            key="vagrant",
            name="Vagrant",
            category="devops",
            description="Reproducible dev environments",
            verify_commands=["vagrant --version"],
            detect_binaries=["vagrant"],
            config_options={"provider": "virtualbox"},
            winget_id="Hashicorp.Vagrant",
            apt_pkg="vagrant",
            brew_pkg="vagrant",
        ),
        _tool(
            key="podman",
            name="Podman",
            category="devops",
            description="Daemonless container engine",
            verify_commands=["podman --version"],
            detect_binaries=["podman"],
            config_options={"machine_driver": "wsl"},
            winget_id="RedHat.Podman",
            apt_pkg="podman",
            brew_pkg="podman",
        ),
        _tool(
            key="k9s",
            name="K9s",
            category="devops",
            description="Terminal UI for Kubernetes",
            verify_commands=["k9s version"],
            detect_binaries=["k9s"],
            config_options={"read_only_mode": False},
            winget_id="Derailed.k9s",
            brew_pkg="k9s",
        ),
    ]


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, ToolDefinition] = {}
        for tool in _builtin_tools():
            self.register(tool)
        for tool in extended_tools():
            self.register(tool)

    def register(self, tool: ToolDefinition) -> None:
        if tool.key in self._tools:
            raise ValueError(f"A tool with key '{tool.key}' is already registered")
        if not tool.debug_tips:
            if tool.verify_commands:
                tool.debug_tips = [
                    "Restart the terminal after installation so PATH changes are visible.",
                    f"Run `{tool.verify_commands[0]}` to capture the first concrete failure.",
                    "Run a fresh DevSuite scan and inspect dependency, PATH, registry, and version results.",
                ]
            else:
                tool.debug_tips = [
                    "Restart the application or terminal after installation.",
                    "Run a fresh DevSuite scan and confirm the application appears in installed-program detection.",
                ]
        self._tools[tool.key] = tool

    def get(self, key: str) -> ToolDefinition | None:
        return self._tools.get(key)

    def all_tools(self) -> list[ToolDefinition]:
        return list(self._tools.values())

    def by_category(self) -> dict[str, list[ToolDefinition]]:
        grouped: dict[str, list[ToolDefinition]] = defaultdict(list)
        for tool in self._tools.values():
            grouped[tool.category].append(tool)
        return dict(grouped)

    def resolve_dependencies(self, tools: list[ToolDefinition]) -> list[ToolDefinition]:
        """Return dependencies before dependants, de-duplicated and cycle safe."""
        resolved: list[ToolDefinition] = []
        complete: set[str] = set()
        visiting: set[str] = set()

        def visit(tool: ToolDefinition) -> None:
            if tool.key in complete:
                return
            if tool.key in visiting:
                raise ValueError(f"Dependency cycle detected at '{tool.key}'")
            visiting.add(tool.key)
            for key in tool.dependencies:
                dependency = self.get(key)
                if dependency:
                    visit(dependency)
            visiting.remove(tool.key)
            complete.add(tool.key)
            resolved.append(tool)

        for tool in tools:
            visit(tool)
        return resolved

