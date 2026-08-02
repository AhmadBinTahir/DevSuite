from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class StackPreset:
    key: str
    name: str
    summary: str
    audience: str
    tool_keys: tuple[str, ...]


STACKS: tuple[StackPreset, ...] = (
    StackPreset("modern-web", "Modern Web", "TypeScript-first web development with fast package tooling and containers.", "Full-stack web teams", ("nodejs", "pnpm", "git", "githubcli", "vscode", "docker", "postman")),
    StackPreset("mern", "MERN", "MongoDB, Node.js, container tooling, Git, and a focused editor setup.", "JavaScript product teams", ("nodejs", "pnpm", "mongodb", "git", "docker", "vscode")),
    StackPreset("django-react", "Django + React", "Python backend and modern frontend development with PostgreSQL.", "SaaS and internal tools", ("python", "uv", "nodejs", "pnpm", "git", "vscode", "postgresql")),
    StackPreset("ai-local", "Local AI Studio", "Local model serving, notebooks, Python tooling, and optional GPU acceleration.", "Applied AI builders", ("python", "uv", "conda", "jupyter", "ollama", "lmstudio", "pytorch", "cuda")),
    StackPreset("ai-research", "AI Research", "A reproducible Python and notebook environment for model experimentation.", "Researchers and ML engineers", ("python", "uv", "conda", "jupyter", "pytorch", "tensorflow", "cuda", "git")),
    StackPreset("game-native", "Game & Native", "Game engine and native compilation tools for high-performance projects.", "Game and engine developers", ("unity", "cmake", "ninja", "git", "sdl2")),
    StackPreset("devops", "Cloud & DevOps", "Containers, Kubernetes, infrastructure as code, and cluster operations.", "Platform engineers", ("docker", "kubectl", "helm", "terraform", "ansible", "vagrant", "k9s", "githubcli")),
    StackPreset("php-enterprise", "PHP Enterprise", "PHP frameworks, reverse proxy, SQL, caching, and source control.", "PHP application teams", ("php", "composer", "laravel", "symfony", "nginx", "mysql", "redis", "git")),
    StackPreset("data-sql", "Data & SQL", "Relational databases, caching, Python analysis, and editor tooling.", "Data developers", ("postgresql", "mysql", "sqlite", "redis", "python", "uv", "vscode")),
    StackPreset("security", "Security Lab", "Defensive and authorized testing tools in an isolated container-ready setup.", "Security practitioners", ("nmap", "wireshark", "burpsuite", "sqlmap", "python", "docker", "git")),
    StackPreset("ai-coding", "AI Coding Studio", "Major terminal coding agents plus AI-first editors and a dependable source-control baseline.", "Developers using hosted AI assistants", ("nodejs", "git", "githubcli", "vscode", "cursor", "codex", "claudecode", "geminicli", "copilotcli", "opencode", "qwencode")),
    StackPreset("ai-desktop", "AI Desktop Lab", "A broad local and multi-provider AI desktop workspace with local model runtimes.", "AI enthusiasts and private local workflows", ("ollama", "lmstudio", "jan", "gpt4all", "msty", "cherrystudio", "chatbox")),
    StackPreset("office-microsoft", "Microsoft Office Setup", "Office applications, PDF reading, meetings, browser, archive tools, and Windows productivity utilities.", "Business and professional workstations", ("microsoft365", "acrobatreader", "teams", "zoom", "chrome", "sevenzip", "powertoys", "bitwarden")),
    StackPreset("office-open", "Open Office Setup", "Open-source documents, mail, PDF, notes, browser, archives, and media essentials.", "Personal and license-free office work", ("libreoffice", "thunderbird", "sumatrapdf", "obsidian", "firefox", "sevenzip", "vlc", "bitwarden")),
    StackPreset("everyday", "Everyday Workstation", "A balanced new-machine baseline for browsing, documents, notes, meetings, media, archives, and safety.", "Most personal and professional machines", ("chrome", "libreoffice", "acrobatreader", "obsidian", "zoom", "sevenzip", "powertoys", "sharex", "vlc", "bitwarden")),
    StackPreset("communication", "Communication Hub", "Email, team chat, video meetings, and community communication clients.", "Remote and hybrid teams", ("thunderbird", "slack", "teams", "zoom", "discord")),
    StackPreset("terminal-power", "Terminal Power Tools", "Fast search, navigation, JSON, HTTP, task running, source control, and a terminal editor.", "CLI-focused developers", ("git", "githubcli", "neovim", "ripgrep", "fd", "fzf", "jq", "httpie", "just")),
    StackPreset("cloud-platform", "Multi-Cloud Platform", "Major cloud CLIs, infrastructure as code, containers, and local Kubernetes.", "Cloud and platform engineers", ("awscli", "azurecli", "gcloud", "doctl", "pulumi", "opentofu", "docker", "kubectl", "helm", "minikube", "kind")),
    StackPreset("debug-workstation", "Debug Workstation", "System, .NET, network, API, and HTTP inspection tools for authorized troubleshooting.", "Developers and support engineers", ("windbg", "sysinternals", "ilspy", "mitmproxy", "fiddler", "wireshark", "postman", "insomnia")),
    StackPreset("data-professional", "Data Professional", "Databases, a universal database client, Python, notebooks, and fast environment management.", "Data engineers and analysts", ("postgresql", "mysql", "sqlite", "mongodb", "redis", "dbeaver", "python", "uv", "jupyter")),
    StackPreset("creator", "Creator Utilities", "Capture, media, notes, collaboration, browser, and document tools for a practical creator desktop.", "Technical creators and educators", ("sharex", "vlc", "obsidian", "notion", "discord", "chrome", "onlyoffice")),
)


def stack_by_key(key: str) -> StackPreset | None:
    return next((stack for stack in STACKS if stack.key == key), None)
