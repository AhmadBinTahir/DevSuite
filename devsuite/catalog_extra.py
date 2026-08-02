from __future__ import annotations

from devsuite.models import ToolDefinition


def _platform_commands(
    *,
    winget: str | None = None,
    apt: str | None = None,
    brew: str | None = None,
    brew_cask: bool = False,
    windows_install: list[str] | None = None,
) -> tuple[dict[str, list[str]], dict[str, list[str]], dict[str, list[str]], dict[str, list[str]]]:
    install = {"windows": [], "linux": [], "darwin": []}
    update = {"windows": [], "linux": [], "darwin": []}
    uninstall = {"windows": [], "linux": [], "darwin": []}
    if winget:
        install["windows"] = [f"winget install {winget}"]
        update["windows"] = [f"winget upgrade {winget}"]
        uninstall["windows"] = [f"winget uninstall {winget}"]
    elif windows_install:
        install["windows"] = list(windows_install)
    if apt:
        install["linux"] = ["sudo apt-get update", f"sudo apt-get install -y {apt}"]
        update["linux"] = ["sudo apt-get update", f"sudo apt-get install -y --only-upgrade {apt}"]
        uninstall["linux"] = [f"sudo apt-get remove -y {apt}"]
    if brew:
        command = "brew install --cask" if brew_cask else "brew install"
        upgrade = "brew upgrade --cask" if brew_cask else "brew upgrade"
        remove = "brew uninstall --cask" if brew_cask else "brew uninstall"
        install["darwin"] = [f"{command} {brew}"]
        update["darwin"] = [f"{upgrade} {brew}"]
        uninstall["darwin"] = [f"{remove} {brew}"]
    return install, update, uninstall, {key: list(value) for key, value in uninstall.items()}


def _tool(
    key: str,
    name: str,
    category: str,
    description: str,
    *,
    binaries: tuple[str, ...],
    verify: tuple[str, ...],
    winget: str | None = None,
    apt: str | None = None,
    brew: str | None = None,
    brew_cask: bool = False,
    dependencies: tuple[str, ...] = (),
    recommended: bool = False,
    homepage: str | None = None,
    setup: tuple[str, ...] = (),
    debug: tuple[str, ...] = (),
    requires_auth: bool = False,
    windows_install: list[str] | None = None,
) -> ToolDefinition:
    install, update, uninstall, rollback = _platform_commands(
        winget=winget, apt=apt, brew=brew, brew_cask=brew_cask, windows_install=windows_install
    )
    standard_debug = (
        f"Restart the terminal after installation, then run: {verify[0]}",
        "Run a fresh DevSuite scan and inspect PATH or registry detection if the tool remains missing.",
    ) if verify else ("Run a fresh DevSuite scan after installation.",)
    return ToolDefinition(
        key=key,
        name=name,
        category=category,
        description=description,
        install_commands=install,
        update_commands=update,
        uninstall_commands=uninstall,
        rollback_commands=rollback,
        verify_commands=list(verify),
        config_options={},
        dependencies=list(dependencies),
        detect_binaries=list(binaries),
        recommended=recommended,
        homepage=homepage,
        setup_notes=list(setup),
        debug_tips=list(debug or standard_debug),
        requires_auth=requires_auth,
    )


def _npm_agent(
    key: str,
    name: str,
    package: str,
    binary: str,
    description: str,
    homepage: str,
    setup: str,
) -> ToolDefinition:
    commands = [f"npm install --global {package}"]
    return ToolDefinition(
        key=key,
        name=name,
        category="ai_agents",
        description=description,
        install_commands={system: list(commands) for system in ("windows", "linux", "darwin")},
        update_commands={system: list(commands) for system in ("windows", "linux", "darwin")},
        uninstall_commands={system: [f"npm uninstall --global {package}"] for system in ("windows", "linux", "darwin")},
        rollback_commands={system: [f"npm uninstall --global {package}"] for system in ("windows", "linux", "darwin")},
        verify_commands=[f"{binary} --version"],
        dependencies=["nodejs"],
        detect_binaries=[binary],
        homepage=homepage,
        setup_notes=[setup, "Authentication is completed with the provider after installation; DevSuite never stores provider credentials."],
        debug_tips=[
            "Verify Node.js and npm are available, then restart the terminal.",
            f"Run `npm list --global {package}` and `{binary} --version` to isolate package or PATH problems.",
            "Re-run the provider's sign-in command if requests fail after the CLI launches successfully.",
        ],
        requires_auth=True,
    )


def extended_tools() -> list[ToolDefinition]:
    return [
        # Terminal AI agents — package names verified against npm.
        _npm_agent("codex", "OpenAI Codex CLI", "@openai/codex", "codex", "OpenAI coding agent for terminal-based software work.", "https://developers.openai.com/codex/", "Run `codex` and follow the OpenAI sign-in flow."),
        _npm_agent("claudecode", "Claude Code", "@anthropic-ai/claude-code", "claude", "Anthropic's agentic coding assistant for terminal workflows.", "https://docs.anthropic.com/en/docs/claude-code", "Run `claude` and complete Anthropic authentication."),
        _npm_agent("geminicli", "Gemini CLI", "@google/gemini-cli", "gemini", "Google Gemini coding and automation assistant for the terminal.", "https://github.com/google-gemini/gemini-cli", "Run `gemini` and choose an available Google authentication method."),
        _npm_agent("copilotcli", "GitHub Copilot CLI", "@github/copilot", "copilot", "GitHub Copilot coding agent in the terminal.", "https://github.com/github/copilot-cli", "Run `copilot` and authenticate with GitHub."),
        _npm_agent("opencode", "OpenCode", "opencode-ai", "opencode", "Open-source terminal coding agent with multiple provider options.", "https://opencode.ai/", "Run `opencode` and configure the provider you intend to use."),
        _npm_agent("qwencode", "Qwen Code", "@qwen-code/qwen-code", "qwen", "Open-source terminal coding agent built around Qwen models.", "https://github.com/QwenLM/qwen-code", "Run `qwen` and configure a supported model provider."),

        # AI desktop clients and editors.
        _tool("claude", "Claude Desktop", "ai_agents", "Anthropic's desktop assistant.", binaries=("Claude",), verify=(), winget="Anthropic.Claude", brew="claude", brew_cask=True, homepage="https://claude.ai/download", setup=("Launch Claude and sign in with an Anthropic account.",), requires_auth=True),
        _tool("chatgpt", "ChatGPT", "ai_agents", "Official ChatGPT desktop application from the Microsoft Store.", binaries=("ChatGPT",), verify=(), windows_install=["winget install 9PLM9XGG6VKS --source msstore"], homepage="https://openai.com/chatgpt/desktop/", setup=("Launch ChatGPT and sign in with an OpenAI account.",), requires_auth=True),
        _tool("cursor", "Cursor", "ai_agents", "AI-first code editor with agentic development workflows.", binaries=("cursor",), verify=("cursor --version",), winget="Anysphere.Cursor", brew="cursor", brew_cask=True, homepage="https://cursor.com/", setup=("Launch Cursor, select a sign-in method, and import editor settings if desired.",), requires_auth=True),
        _tool("windsurf", "Windsurf", "ai_agents", "Agentic IDE from the Windsurf team.", binaries=("windsurf",), verify=("windsurf --version",), winget="Codeium.Windsurf", brew="windsurf", brew_cask=True, homepage="https://windsurf.com/", setup=("Launch Windsurf and complete provider sign-in.",), requires_auth=True),
        _tool("zed", "Zed", "ai_agents", "High-performance collaborative editor with AI features.", binaries=("zed",), verify=("zed --version",), winget="ZedIndustries.Zed", brew="zed", brew_cask=True, homepage="https://zed.dev/"),
        _tool("jan", "Jan", "ai_agents", "Open-source desktop client for running and chatting with local models.", binaries=("jan",), verify=(), winget="Jan.Jan", brew="jan", brew_cask=True, homepage="https://jan.ai/", setup=("Download a model inside Jan after installation; model files can require significant disk space.",)),
        _tool("gpt4all", "GPT4All", "ai_agents", "Privacy-focused desktop application for local language models.", binaries=("GPT4All",), verify=(), winget="nomic.gpt4all", brew="gpt4all", brew_cask=True, homepage="https://www.nomic.ai/gpt4all", setup=("Choose and download a model compatible with the machine's available RAM.",)),
        _tool("msty", "Msty", "ai_agents", "Desktop workspace for local and online AI models.", binaries=("Msty",), verify=(), winget="CloudStack.Msty", homepage="https://msty.app/", setup=("Configure only the model providers you intend to use; API keys remain provider-specific.",), requires_auth=True),
        _tool("poe", "Poe", "ai_agents", "Multi-model AI desktop client by Quora.", binaries=("Poe",), verify=(), winget="Quora.Poe", brew="poe", brew_cask=True, homepage="https://poe.com/", requires_auth=True),
        _tool("cherrystudio", "Cherry Studio", "ai_agents", "Open-source multi-provider AI desktop client.", binaries=("CherryStudio",), verify=(), winget="kangfenmao.CherryStudio", brew="cherry-studio", brew_cask=True, homepage="https://www.cherry-ai.com/", setup=("Add local endpoints or provider credentials after launch.",), requires_auth=True),
        _tool("chatbox", "Chatbox", "ai_agents", "Desktop client for multiple hosted and local model providers.", binaries=("Chatbox",), verify=(), winget="Bin-Huang.Chatbox", brew="chatbox", brew_cask=True, homepage="https://chatboxai.app/", requires_auth=True),
        _tool("aishell", "AI Shell", "ai_agents", "Microsoft's command-line shell for AI-assisted workflows.", binaries=("aish",), verify=("aish --version",), winget="Microsoft.AIShell", homepage="https://github.com/PowerShell/AIShell", setup=("Configure an agent and its provider after installation.",), requires_auth=True),

        # Editors, API clients and command-line productivity.
        _tool("jetbrainstoolbox", "JetBrains Toolbox", "developer_tools", "Install and manage JetBrains IDEs from one application.", binaries=("jetbrains-toolbox",), verify=(), winget="JetBrains.Toolbox", brew="jetbrains-toolbox", brew_cask=True, homepage="https://www.jetbrains.com/toolbox-app/"),
        _tool("visualstudio", "Visual Studio Community", "developer_tools", "Full Windows IDE for .NET, C++, desktop, cloud, and game development.", binaries=("devenv",), verify=(), winget="Microsoft.VisualStudio.2022.Community", homepage="https://visualstudio.microsoft.com/", setup=("Use Visual Studio Installer to select only the workloads needed for your projects.",)),
        _tool("sublimetext", "Sublime Text", "developer_tools", "Fast cross-platform text and code editor.", binaries=("subl",), verify=("subl --version",), winget="SublimeHQ.SublimeText.4", apt="sublime-text", brew="sublime-text", brew_cask=True, homepage="https://www.sublimetext.com/"),
        _tool("neovim", "Neovim", "developer_tools", "Extensible terminal editor and development platform.", binaries=("nvim",), verify=("nvim --version",), winget="Neovim.Neovim", apt="neovim", brew="neovim", homepage="https://neovim.io/"),
        _tool("notepadpp", "Notepad++", "developer_tools", "Lightweight Windows source and text editor.", binaries=("notepad++",), verify=(), winget="Notepad++.Notepad++", homepage="https://notepad-plus-plus.org/"),
        _tool("dbeaver", "DBeaver Community", "developer_tools", "Universal open-source database client.", binaries=("dbeaver",), verify=(), winget="DBeaver.DBeaver.Community", brew="dbeaver-community", brew_cask=True, homepage="https://dbeaver.io/"),
        _tool("insomnia", "Insomnia", "developer_tools", "API design, debugging, and testing client.", binaries=("insomnia",), verify=(), winget="Insomnia.Insomnia", brew="insomnia", brew_cask=True, homepage="https://insomnia.rest/"),
        _tool("httpie", "HTTPie", "developer_tools", "Human-friendly command-line HTTP client.", binaries=("http",), verify=("http --version",), winget="HTTPie.HTTPie", apt="httpie", brew="httpie", homepage="https://httpie.io/cli"),
        _tool("jq", "jq", "developer_tools", "Command-line JSON processor.", binaries=("jq",), verify=("jq --version",), winget="jqlang.jq", apt="jq", brew="jq", homepage="https://jqlang.org/"),
        _tool("ripgrep", "ripgrep", "developer_tools", "Fast recursive text search for source trees.", binaries=("rg",), verify=("rg --version",), winget="BurntSushi.ripgrep.MSVC", apt="ripgrep", brew="ripgrep", homepage="https://github.com/BurntSushi/ripgrep", recommended=True),
        _tool("fd", "fd", "developer_tools", "Fast, friendly alternative to the find command.", binaries=("fd",), verify=("fd --version",), winget="sharkdp.fd", apt="fd-find", brew="fd", homepage="https://github.com/sharkdp/fd"),
        _tool("fzf", "fzf", "developer_tools", "General-purpose command-line fuzzy finder.", binaries=("fzf",), verify=("fzf --version",), winget="junegunn.fzf", apt="fzf", brew="fzf", homepage="https://junegunn.github.io/fzf/"),
        _tool("just", "just", "developer_tools", "Project command runner using readable justfiles.", binaries=("just",), verify=("just --version",), winget="Casey.Just", brew="just", homepage="https://just.systems/"),

        # Cloud and platform tooling.
        _tool("awscli", "AWS CLI", "cloud", "Command-line interface for Amazon Web Services.", binaries=("aws",), verify=("aws --version",), winget="Amazon.AWSCLI", brew="awscli", homepage="https://aws.amazon.com/cli/", setup=("Run `aws configure` or use your organization's identity flow; do not paste secrets into DevSuite.",), requires_auth=True),
        _tool("azurecli", "Azure CLI", "cloud", "Command-line interface for Microsoft Azure.", binaries=("az",), verify=("az version",), winget="Microsoft.AzureCLI", brew="azure-cli", homepage="https://learn.microsoft.com/cli/azure/", setup=("Run `az login` after installation.",), requires_auth=True),
        _tool("gcloud", "Google Cloud CLI", "cloud", "Command-line tools for Google Cloud.", binaries=("gcloud",), verify=("gcloud version",), winget="Google.CloudSDK", brew="google-cloud-sdk", brew_cask=True, homepage="https://cloud.google.com/sdk/docs/install", setup=("Run `gcloud init` after installation.",), requires_auth=True),
        _tool("doctl", "DigitalOcean CLI", "cloud", "Official command-line client for DigitalOcean.", binaries=("doctl",), verify=("doctl version",), winget="DigitalOcean.Doctl", brew="doctl", homepage="https://docs.digitalocean.com/reference/doctl/", requires_auth=True),
        _tool("pulumi", "Pulumi", "cloud", "Infrastructure as code with general-purpose programming languages.", binaries=("pulumi",), verify=("pulumi version",), winget="Pulumi.Pulumi", brew="pulumi", homepage="https://www.pulumi.com/", requires_auth=True),
        _tool("opentofu", "OpenTofu", "cloud", "Open-source infrastructure-as-code tool compatible with Terraform workflows.", binaries=("tofu",), verify=("tofu version",), winget="OpenTofu.Tofu", brew="opentofu", homepage="https://opentofu.org/"),
        _tool("glab", "GitLab CLI", "cloud", "Command-line client for GitLab projects and CI workflows.", binaries=("glab",), verify=("glab --version",), winget="GLab.GLab", brew="glab", homepage="https://gitlab.com/gitlab-org/cli", requires_auth=True),
        _tool("minikube", "Minikube", "cloud", "Run a local single-node Kubernetes cluster.", binaries=("minikube",), verify=("minikube version",), winget="Kubernetes.minikube", brew="minikube", dependencies=("kubectl",), homepage="https://minikube.sigs.k8s.io/"),
        _tool("kind", "kind", "cloud", "Kubernetes clusters using Docker containers as nodes.", binaries=("kind",), verify=("kind version",), winget="Kubernetes.kind", brew="kind", dependencies=("docker", "kubectl"), homepage="https://kind.sigs.k8s.io/"),

        # Office and documents.
        _tool("microsoft365", "Microsoft 365", "office", "Microsoft Office desktop applications for documents, sheets, presentations, and mail.", binaries=("WINWORD", "EXCEL", "POWERPNT"), verify=(), winget="Microsoft.Office", homepage="https://www.microsoft.com/microsoft-365", setup=("A valid Microsoft 365 license may be required after installation.",), requires_auth=True),
        _tool("libreoffice", "LibreOffice", "office", "Open-source office suite for documents, spreadsheets, and presentations.", binaries=("soffice",), verify=("soffice --version",), winget="TheDocumentFoundation.LibreOffice", apt="libreoffice", brew="libreoffice", brew_cask=True, homepage="https://www.libreoffice.org/", recommended=True),
        _tool("onlyoffice", "ONLYOFFICE Desktop Editors", "office", "Desktop editors for documents, spreadsheets, presentations, forms, and PDF files.", binaries=("DesktopEditors",), verify=(), winget="ONLYOFFICE.DesktopEditors", brew="onlyoffice", brew_cask=True, homepage="https://www.onlyoffice.com/desktop.aspx"),
        _tool("acrobatreader", "Adobe Acrobat Reader", "office", "PDF viewing, annotation, filling, and signing.", binaries=("AcroRd32",), verify=(), winget="Adobe.Acrobat.Reader.64-bit", brew="adobe-acrobat-reader", brew_cask=True, homepage="https://get.adobe.com/reader/"),
        _tool("thunderbird", "Thunderbird", "office", "Open-source email, calendar, and contacts client.", binaries=("thunderbird",), verify=("thunderbird --version",), winget="Mozilla.Thunderbird", apt="thunderbird", brew="thunderbird", brew_cask=True, homepage="https://www.thunderbird.net/"),

        # Personal productivity.
        _tool("notion", "Notion", "productivity", "Workspace for notes, documents, projects, and knowledge bases.", binaries=("Notion",), verify=(), winget="Notion.Notion", brew="notion", brew_cask=True, homepage="https://www.notion.so/desktop", requires_auth=True),
        _tool("obsidian", "Obsidian", "productivity", "Local-first Markdown notes and knowledge base.", binaries=("Obsidian",), verify=(), winget="Obsidian.Obsidian", brew="obsidian", brew_cask=True, homepage="https://obsidian.md/", recommended=True),
        _tool("joplin", "Joplin", "productivity", "Open-source notes and to-do application with optional synchronization.", binaries=("Joplin",), verify=(), winget="Joplin.Joplin", brew="joplin", brew_cask=True, homepage="https://joplinapp.org/"),
        _tool("sevenzip", "7-Zip", "productivity", "High-compression file archiver.", binaries=("7z",), verify=("7z",), winget="7zip.7zip", apt="p7zip-full", brew="sevenzip", homepage="https://www.7-zip.org/", recommended=True),
        _tool("everything", "Everything", "productivity", "Instant filename search for Windows.", binaries=("Everything",), verify=(), winget="voidtools.Everything", homepage="https://www.voidtools.com/"),
        _tool("powertoys", "Microsoft PowerToys", "productivity", "Windows utilities for launch, layout, remapping, extraction, and automation.", binaries=("PowerToys",), verify=(), winget="Microsoft.PowerToys", homepage="https://learn.microsoft.com/windows/powertoys/", recommended=True),
        _tool("sharex", "ShareX", "productivity", "Open-source screenshot, recording, and workflow utility.", binaries=("ShareX",), verify=(), winget="ShareX.ShareX", homepage="https://getsharex.com/"),
        _tool("vlc", "VLC media player", "productivity", "Open-source media player supporting a broad range of formats.", binaries=("vlc",), verify=("vlc --version",), winget="VideoLAN.VLC", apt="vlc", brew="vlc", brew_cask=True, homepage="https://www.videolan.org/vlc/"),
        _tool("sumatrapdf", "SumatraPDF", "productivity", "Fast, lightweight PDF and e-book reader for Windows.", binaries=("SumatraPDF",), verify=(), winget="SumatraPDF.SumatraPDF", homepage="https://www.sumatrapdfreader.org/"),
        _tool("bitwarden", "Bitwarden", "productivity", "Cross-platform password manager desktop client.", binaries=("Bitwarden",), verify=(), winget="Bitwarden.Bitwarden", brew="bitwarden", brew_cask=True, homepage="https://bitwarden.com/download/", setup=("Sign in or create a vault directly in Bitwarden; DevSuite never handles vault credentials.",), requires_auth=True),

        # Communication.
        _tool("slack", "Slack", "communication", "Team messaging and collaboration client.", binaries=("slack",), verify=(), winget="SlackTechnologies.Slack", brew="slack", brew_cask=True, homepage="https://slack.com/downloads/", requires_auth=True),
        _tool("teams", "Microsoft Teams", "communication", "Meetings, calls, chat, and collaboration.", binaries=("ms-teams",), verify=(), winget="Microsoft.Teams", brew="microsoft-teams", brew_cask=True, homepage="https://www.microsoft.com/microsoft-teams/download-app", requires_auth=True),
        _tool("zoom", "Zoom Workplace", "communication", "Video meetings, messaging, and collaboration.", binaries=("Zoom",), verify=(), winget="Zoom.Zoom", brew="zoom", brew_cask=True, homepage="https://zoom.us/download", requires_auth=True),
        _tool("discord", "Discord", "communication", "Voice, video, and community chat client.", binaries=("Discord",), verify=(), winget="Discord.Discord", brew="discord", brew_cask=True, homepage="https://discord.com/download", requires_auth=True),

        # Browsers.
        _tool("chrome", "Google Chrome", "browsers", "Widely supported Chromium web browser.", binaries=("chrome",), verify=(), winget="Google.Chrome", brew="google-chrome", brew_cask=True, homepage="https://www.google.com/chrome/", recommended=True),
        _tool("firefox", "Mozilla Firefox", "browsers", "Open-source web browser with strong privacy controls.", binaries=("firefox",), verify=("firefox --version",), winget="Mozilla.Firefox", apt="firefox", brew="firefox", brew_cask=True, homepage="https://www.mozilla.org/firefox/"),
        _tool("brave", "Brave", "browsers", "Privacy-focused Chromium browser with tracker blocking.", binaries=("brave",), verify=(), winget="Brave.Brave", brew="brave-browser", brew_cask=True, homepage="https://brave.com/"),
        _tool("vivaldi", "Vivaldi", "browsers", "Highly customizable Chromium web browser.", binaries=("vivaldi",), verify=(), winget="Vivaldi.Vivaldi", brew="vivaldi", brew_cask=True, homepage="https://vivaldi.com/"),

        # Debugging and system inspection.
        _tool("windbg", "WinDbg", "debugging", "Microsoft debugger for Windows applications, drivers, and crash dumps.", binaries=("WinDbgX",), verify=(), winget="Microsoft.WinDbg", homepage="https://learn.microsoft.com/windows-hardware/drivers/debugger/", debug=("Confirm the correct symbol path and architecture before debugging a dump.", "Use a non-production copy of sensitive crash dumps where possible.")),
        _tool("sysinternals", "Sysinternals Suite", "debugging", "Microsoft troubleshooting utilities including Process Explorer, Procmon, and Autoruns.", binaries=("procexp", "procmon"), verify=(), winget="Microsoft.Sysinternals.Suite", homepage="https://learn.microsoft.com/sysinternals/"),
        _tool("mitmproxy", "mitmproxy", "debugging", "Interactive HTTPS proxy for authorized traffic inspection and API debugging.", binaries=("mitmproxy",), verify=("mitmproxy --version",), winget="mitmproxy.mitmproxy", apt="mitmproxy", brew="mitmproxy", homepage="https://mitmproxy.org/", setup=("Use only on systems and traffic you are authorized to inspect. Certificate trust changes are not automated by DevSuite.",)),
        _tool("ilspy", "ILSpy", "debugging", "Open-source .NET assembly browser and decompiler.", binaries=("ILSpy",), verify=(), winget="icsharpcode.ILSpy", brew="ilspy", brew_cask=True, homepage="https://github.com/icsharpcode/ILSpy"),
        _tool("fiddler", "Fiddler Classic", "debugging", "Windows web debugging proxy for HTTP and HTTPS traffic.", binaries=("Fiddler",), verify=(), winget="Telerik.Fiddler.Classic", homepage="https://www.telerik.com/fiddler/fiddler-classic", setup=("Use only for authorized traffic inspection; HTTPS certificate setup remains an explicit user action.",)),
    ]
