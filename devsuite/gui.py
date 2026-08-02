from __future__ import annotations

import asyncio
import json
import platform
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

import psutil
from PyQt6.QtCore import QObject, QRunnable, Qt, QThreadPool, QTimer, pyqtSignal
from PyQt6.QtGui import QColor, QFontDatabase, QIcon, QPainter, QPixmap
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSlider,
    QSplitter,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from devsuite.advisor import EnvironmentAdvisor
from devsuite.config import ConfigManager
from devsuite.conflicts import ConflictResolver
from devsuite.environment import EnvironmentBuilder
from devsuite.models import ToolDefinition, ToolState, ToolStatus
from devsuite.modes import filter_tools_by_mode
from devsuite.orchestrator import InstallationOrchestrator
from devsuite.plugins import load_plugins
from devsuite.recommendations import RecommendationEngine
from devsuite.registry import ToolRegistry
from devsuite.scanner import ScanOptions, SystemScanner
from devsuite.stacks import STACKS, StackPreset
from devsuite.testing_engine import TestingEngine
from devsuite.theme import PALETTES, stylesheet
from devsuite.widgets import HealthBar, MetricCard, PageHeader, Panel


CATEGORY_LABELS = {
    "web": "Web development",
    "app": "Apps & data",
    "game": "Game development",
    "ai_ml": "AI & machine learning",
    "cybersecurity": "Security",
    "devops": "Cloud & DevOps",
    "ai_agents": "AI assistants & agents",
    "developer_tools": "Developer tools",
    "cloud": "Cloud platforms",
    "office": "Office & documents",
    "productivity": "Productivity",
    "communication": "Communication",
    "browsers": "Web browsers",
    "debugging": "Debugging & inspection",
}


class WorkerSignals(QObject):
    result = pyqtSignal(object)
    error = pyqtSignal(str)
    log = pyqtSignal(str)
    progress = pyqtSignal(int, str)
    finished = pyqtSignal()


class FunctionWorker(QRunnable):
    def __init__(self, function: Callable[..., Any], *args: Any, **kwargs: Any) -> None:
        super().__init__()
        self.function = function
        self.args = args
        self.kwargs = kwargs
        self.signals = WorkerSignals()

    def run(self) -> None:
        try:
            self.signals.result.emit(self.function(*self.args, **self.kwargs))
        except Exception as exc:  # noqa: BLE001 - surface worker failures in the UI
            self.signals.error.emit(f"{type(exc).__name__}: {exc}")
        finally:
            self.signals.finished.emit()


class LifecycleWorker(QRunnable):
    def __init__(self, orchestrator: InstallationOrchestrator, tools: list[ToolDefinition], action: str) -> None:
        super().__init__()
        self.orchestrator = orchestrator
        self.tools = tools
        self.action = action
        self.signals = WorkerSignals()

    def run(self) -> None:
        results = []

        async def execute() -> None:
            total = max(1, len(self.tools))
            for index, tool in enumerate(self.tools, start=1):
                self.signals.log.emit(f"[{self.action.upper()}] {tool.name}")
                if self.action == "install":
                    result = await self.orchestrator.install_tool(tool, approved=True, log=self.signals.log.emit)
                elif self.action == "update":
                    result = await self.orchestrator.update_tool(tool, approved=True, log=self.signals.log.emit)
                else:
                    result = await self.orchestrator.uninstall_tool(tool, approved=True, log=self.signals.log.emit)
                results.append(result)
                self.signals.progress.emit(int(index / total * 100), f"{index} of {total}: {tool.name}")

        try:
            asyncio.run(execute())
            self.signals.result.emit(results)
        except Exception as exc:  # noqa: BLE001
            self.signals.error.emit(f"{type(exc).__name__}: {exc}")
        finally:
            self.signals.finished.emit()


def _button(text: str, kind: str = "") -> QPushButton:
    button = QPushButton(text)
    if kind:
        button.setProperty("kind", kind)
    button.setCursor(Qt.CursorShape.PointingHandCursor)
    return button


def _missing_state(tool: ToolDefinition) -> ToolState:
    return ToolState(tool.key, False, status=ToolStatus.MISSING)


class DevSuiteMainWindow(QMainWindow):
    def __init__(self, config_path: Path | None = None, auto_scan: bool = True) -> None:
        super().__init__()
        _load_application_fonts()
        self.setWindowTitle("DevSuite — Developer Environment Workbench")
        self.setMinimumSize(1080, 700)
        self.resize(1500, 920)

        self.registry = ToolRegistry()
        self.loaded_plugins = load_plugins(self.registry)
        self.config_manager = ConfigManager(config_path)
        self.config = self.config_manager.load()
        self.scanner = SystemScanner(self.registry)
        self.orchestrator = InstallationOrchestrator()
        self.orchestrator.validator.approval_per_tool = bool(self.config.get("approval_per_tool", True))
        self.orchestrator.validator.sandbox_risky = bool(self.config.get("sandbox_risky", True))
        self.testing_engine = TestingEngine()
        self.recommendations = RecommendationEngine()
        self.conflicts = ConflictResolver()
        self.environment = EnvironmentBuilder()
        self.advisor = EnvironmentAdvisor(self.registry)
        self.thread_pool = QThreadPool.globalInstance()
        self.state = {tool.key: _missing_state(tool) for tool in self.registry.all_tools()}
        self._busy_count = 0
        self._last_scan: datetime | None = None

        self._build_shell()
        self._apply_theme()
        self._populate_static_data()
        self._refresh_views()
        self._start_resource_timer()
        if auto_scan:
            QTimer.singleShot(250, self.run_scan)

    # Application shell -------------------------------------------------
    def _build_shell(self) -> None:
        root = QWidget()
        root.setObjectName("appRoot")
        shell = QHBoxLayout(root)
        shell.setContentsMargins(0, 0, 0, 0)
        shell.setSpacing(0)
        shell.addWidget(self._build_sidebar())

        body = QWidget()
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(0)
        body_layout.addWidget(self._build_topbar())
        self.pages = QStackedWidget()
        self.page_names: list[str] = []
        self._add_page("Overview", self._build_overview_page())
        self._add_page("Catalog", self._build_catalog_page())
        self._add_page("Stacks", self._build_stacks_page())
        self._add_page("Diagnostics", self._build_diagnostics_page())
        self._add_page("Assistant", self._build_assistant_page())
        self._add_page("Activity", self._build_activity_page())
        self._add_page("Settings", self._build_settings_page())
        body_layout.addWidget(self.pages, 1)
        body_layout.addWidget(self._build_status_strip())
        shell.addWidget(body, 1)
        self.setCentralWidget(root)

    def _build_sidebar(self) -> QWidget:
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(228)
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(15, 18, 15, 15)
        layout.setSpacing(5)

        brand = QHBoxLayout()
        mark = QLabel("D")
        mark.setObjectName("brandMark")
        mark.setFixedSize(42, 42)
        mark.setAlignment(Qt.AlignmentFlag.AlignCenter)
        brand_text = QVBoxLayout()
        brand_text.setSpacing(0)
        name = QLabel("DevSuite")
        name.setObjectName("brandName")
        meta = QLabel("environment workbench")
        meta.setObjectName("brandMeta")
        brand_text.addWidget(name)
        brand_text.addWidget(meta)
        brand.addWidget(mark)
        brand.addLayout(brand_text, 1)
        layout.addLayout(brand)
        layout.addSpacing(24)

        self.nav_buttons: list[QPushButton] = []
        for index, label in enumerate(("Overview", "Catalog", "Stacks", "Diagnostics", "Assistant", "Activity")):
            button = _button(label)
            button.setProperty("nav", True)
            button.setCheckable(True)
            button.clicked.connect(lambda checked=False, i=index: self.navigate(i))
            layout.addWidget(button)
            self.nav_buttons.append(button)
        self.nav_buttons[0].setChecked(True)
        layout.addStretch()

        self.machine_summary = QLabel(f"{platform.system()} · {platform.machine() or 'system'}")
        self.machine_summary.setObjectName("muted")
        self.machine_summary.setWordWrap(True)
        layout.addWidget(self.machine_summary)
        settings = _button("Settings")
        settings.setProperty("nav", True)
        settings.setCheckable(True)
        settings.clicked.connect(lambda checked=False: self.navigate(6))
        layout.addWidget(settings)
        self.nav_buttons.append(settings)
        return sidebar

    def _build_topbar(self) -> QWidget:
        bar = QFrame()
        bar.setObjectName("topbar")
        row = QHBoxLayout(bar)
        row.setContentsMargins(26, 14, 26, 14)
        row.setSpacing(10)
        self.breadcrumb = QLabel("Overview")
        self.breadcrumb.setObjectName("metricLabel")
        row.addWidget(self.breadcrumb)
        row.addStretch()
        self.quick_theme_combo = QComboBox()
        self.quick_theme_combo.setObjectName("themeSwitcher")
        self.quick_theme_combo.addItem("Dark", "obsidian")
        self.quick_theme_combo.addItem("Graphite", "graphite")
        self.quick_theme_combo.addItem("Light", "light")
        active_theme = str(self.config.get("ui", {}).get("theme", "obsidian"))
        self.quick_theme_combo.setCurrentIndex(max(0, self.quick_theme_combo.findData(active_theme)))
        self.quick_theme_combo.setToolTip("Switch appearance")
        self.quick_theme_combo.currentIndexChanged.connect(self.switch_theme)
        row.addWidget(self.quick_theme_combo)
        self.global_search = QLineEdit()
        self.global_search.setPlaceholderText("Search the catalog…")
        self.global_search.setClearButtonEnabled(True)
        self.global_search.setMaximumWidth(330)
        self.global_search.returnPressed.connect(self._global_search)
        row.addWidget(self.global_search)
        self.scan_now_button = _button("Scan machine", "primary")
        self.scan_now_button.clicked.connect(self.run_scan)
        row.addWidget(self.scan_now_button)
        return bar

    def _build_status_strip(self) -> QWidget:
        strip = QFrame()
        strip.setObjectName("topbar")
        row = QHBoxLayout(strip)
        row.setContentsMargins(26, 8, 26, 8)
        self.activity_dot = QLabel("●")
        self.activity_dot.setStyleSheet("color: #62D6A5;")
        self.activity_status = QLabel("Ready")
        self.activity_status.setObjectName("muted")
        self.activity_progress = QProgressBar()
        self.activity_progress.setFixedWidth(180)
        self.activity_progress.hide()
        self.resource_status = QLabel("CPU —  ·  RAM —")
        self.resource_status.setObjectName("muted")
        row.addWidget(self.activity_dot)
        row.addWidget(self.activity_status)
        row.addWidget(self.activity_progress)
        row.addStretch()
        row.addWidget(self.resource_status)
        return strip

    def _add_page(self, name: str, page: QWidget) -> None:
        self.page_names.append(name)
        self.pages.addWidget(page)

    def _page_canvas(self) -> tuple[QWidget, QVBoxLayout]:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(26, 24, 26, 26)
        layout.setSpacing(18)
        scroll.setWidget(content)
        return scroll, layout

    # Overview ----------------------------------------------------------
    def _build_overview_page(self) -> QWidget:
        page, layout = self._page_canvas()
        header = PageHeader("Your machine, at a glance", "A live picture of toolchain health, readiness, and the best next action.")
        open_catalog = _button("Open catalog")
        open_catalog.clicked.connect(lambda: self.navigate(1))
        header.add_action(open_catalog)
        layout.addWidget(header)

        metrics = QGridLayout()
        metrics.setSpacing(12)
        self.metric_installed = MetricCard("Installed", "0", "tools detected")
        self.metric_missing = MetricCard("Missing", "0", "from the catalog")
        self.metric_attention = MetricCard("Needs attention", "0", "outdated or broken")
        self.metric_catalog = MetricCard("Catalog", "0", "curated tools")
        for column, card in enumerate((self.metric_installed, self.metric_missing, self.metric_attention, self.metric_catalog)):
            metrics.addWidget(card, 0, column)
        layout.addLayout(metrics)

        split = QSplitter(Qt.Orientation.Horizontal)
        health_panel = Panel("Environment health", "Readiness is based on detected, current, and correctly configured tools.")
        self.health_bar = HealthBar()
        health_panel.add(self.health_bar)
        self.health_summary = QLabel()
        self.health_summary.setWordWrap(True)
        health_panel.add(self.health_summary)
        self.health_action = _button("Review diagnostics", "primary")
        self.health_action.clicked.connect(lambda: self.navigate(3))
        health_panel.add(self.health_action)
        split.addWidget(health_panel)

        next_panel = Panel("Next best actions", "Prioritized from the current scan and selected workflow.")
        self.next_actions = QListWidget()
        self.next_actions.setMinimumHeight(190)
        self.next_actions.setWordWrap(True)
        self.next_actions.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        next_panel.add(self.next_actions, 1)
        split.addWidget(next_panel)
        split.setSizes([560, 760])
        layout.addWidget(split)

        coverage = Panel("Catalog coverage", "Installed tools by development area.")
        self.coverage_table = QTableWidget(0, 4)
        self.coverage_table.setHorizontalHeaderLabels(["Area", "Installed", "Available", "Coverage"])
        self.coverage_table.verticalHeader().hide()
        self.coverage_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.coverage_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.coverage_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.coverage_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.coverage_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        coverage.add(self.coverage_table)
        layout.addWidget(coverage)
        layout.addStretch()
        return page

    # Catalog -----------------------------------------------------------
    def _build_catalog_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(26, 24, 26, 26)
        layout.setSpacing(16)
        header = PageHeader("Tool catalog", "Search, inspect, preview, and manage one tool or a carefully selected batch.")
        self.preview_button = _button("Preview")
        self.preview_button.clicked.connect(self.preview_selected)
        self.install_button = _button("Install selected", "primary")
        self.install_button.clicked.connect(lambda: self.start_lifecycle("install"))
        header.add_action(self.preview_button)
        header.add_action(self.install_button)
        layout.addWidget(header)

        filters = QHBoxLayout()
        self.catalog_search = QLineEdit()
        self.catalog_search.setPlaceholderText("Search tools, descriptions, or categories")
        self.catalog_search.setClearButtonEnabled(True)
        self.catalog_search.textChanged.connect(self.refresh_catalog)
        self.category_filter = QComboBox()
        self.category_filter.addItem("All areas", "")
        for key, label in CATEGORY_LABELS.items():
            self.category_filter.addItem(label, key)
        self.category_filter.currentIndexChanged.connect(self.refresh_catalog)
        self.status_filter = QComboBox()
        self.status_filter.addItems(["All states", "Installed", "Missing", "Needs attention"])
        self.status_filter.currentIndexChanged.connect(self.refresh_catalog)
        self.mode_filter = QComboBox()
        self.mode_filter.addItems(["pro", "beginner", "minimal", "enterprise"])
        self.mode_filter.setCurrentText(str(self.config.get("mode", "pro")))
        self.mode_filter.currentTextChanged.connect(self.refresh_catalog)
        filters.addWidget(self.catalog_search, 1)
        filters.addWidget(self.category_filter)
        filters.addWidget(self.status_filter)
        filters.addWidget(QLabel("Mode"))
        filters.addWidget(self.mode_filter)
        layout.addLayout(filters)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        table_panel = Panel()
        self.catalog_table = QTableWidget(0, 7)
        self.catalog_table.setHorizontalHeaderLabels(["", "Tool", "Area", "State", "Version", "Recommended", "Key"])
        self.catalog_table.verticalHeader().hide()
        self.catalog_table.setAlternatingRowColors(True)
        self.catalog_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.catalog_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.catalog_table.itemSelectionChanged.connect(self._show_catalog_detail)
        self.catalog_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.catalog_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        for column in range(2, 7):
            self.catalog_table.horizontalHeader().setSectionResizeMode(column, QHeaderView.ResizeMode.ResizeToContents)
        table_panel.add(self.catalog_table, 1)
        splitter.addWidget(table_panel)

        detail = Panel()
        detail.setMinimumWidth(330)
        self.detail_name = QLabel("Select a tool")
        self.detail_name.setObjectName("pageTitle")
        self.detail_description = QLabel("Choose a catalog row to inspect its lifecycle plan.")
        self.detail_description.setObjectName("muted")
        self.detail_description.setWordWrap(True)
        self.detail_meta = QLabel()
        self.detail_meta.setWordWrap(True)
        self.detail_commands = QPlainTextEdit()
        self.detail_commands.setReadOnly(True)
        self.detail_commands.setPlaceholderText("No lifecycle command available for this platform.")
        self.detail_guidance = QPlainTextEdit()
        self.detail_guidance.setReadOnly(True)
        self.detail_guidance.setMaximumHeight(180)
        self.detail_guidance.setPlaceholderText("No additional setup is required.")
        detail.add(self.detail_name)
        detail.add(self.detail_description)
        detail.add(self.detail_meta)
        detail.add(QLabel("Install plan"))
        detail.add(self.detail_commands, 1)
        detail.add(QLabel("Setup & recovery"))
        detail.add(self.detail_guidance)
        detail_actions = QHBoxLayout()
        self.update_button = _button("Update")
        self.update_button.clicked.connect(lambda: self.start_lifecycle("update", self._detail_tools()))
        self.uninstall_button = _button("Uninstall", "danger")
        self.uninstall_button.clicked.connect(lambda: self.start_lifecycle("uninstall", self._detail_tools()))
        detail_actions.addWidget(self.update_button)
        detail_actions.addWidget(self.uninstall_button)
        detail.layout_box.addLayout(detail_actions)
        splitter.addWidget(detail)
        splitter.setSizes([980, 380])
        layout.addWidget(splitter, 1)
        return page

    # Stack library -----------------------------------------------------
    def _build_stacks_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(26, 24, 26, 26)
        layout.setSpacing(16)
        layout.addWidget(PageHeader("Stack library", "Opinionated, transparent presets for real development workflows."))
        splitter = QSplitter(Qt.Orientation.Horizontal)
        list_panel = Panel("Presets", "Select a stack to inspect every included tool.")
        self.stack_list = QListWidget()
        self.stack_list.currentRowChanged.connect(self._show_stack)
        list_panel.add(self.stack_list, 1)
        splitter.addWidget(list_panel)
        detail = Panel()
        self.stack_name = QLabel()
        self.stack_name.setObjectName("pageTitle")
        self.stack_summary = QLabel()
        self.stack_summary.setObjectName("muted")
        self.stack_summary.setWordWrap(True)
        self.stack_audience = QLabel()
        self.stack_tools = QListWidget()
        self.stack_install = _button("Preview & install stack", "primary")
        self.stack_install.clicked.connect(self.install_current_stack)
        detail.add(self.stack_name)
        detail.add(self.stack_summary)
        detail.add(self.stack_audience)
        detail.add(self.stack_tools, 1)
        detail.add(self.stack_install)
        splitter.addWidget(detail)
        splitter.setSizes([420, 900])
        layout.addWidget(splitter, 1)
        return page

    # Diagnostics -------------------------------------------------------
    def _build_diagnostics_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(26, 24, 26, 26)
        layout.setSpacing(16)
        header = PageHeader("Diagnostics", "Scan detection sources and verify actual commands without blocking the interface.")
        self.export_button = _button("Export report")
        self.export_button.clicked.connect(self.export_report)
        run = _button("Run scan", "primary")
        run.clicked.connect(self.run_scan)
        header.add_action(self.export_button)
        header.add_action(run)
        layout.addWidget(header)

        options = QHBoxLayout()
        self.scan_path = QCheckBox("PATH detection")
        self.scan_path.setChecked(True)
        self.scan_registry = QCheckBox("Windows registry")
        self.scan_registry.setChecked(True)
        self.scan_versions = QCheckBox("Version probes")
        self.scan_versions.setChecked(True)
        self.package_managers = QLabel("Package managers: not scanned")
        self.package_managers.setObjectName("muted")
        options.addWidget(self.scan_path)
        options.addWidget(self.scan_registry)
        options.addWidget(self.scan_versions)
        options.addStretch()
        options.addWidget(self.package_managers)
        layout.addLayout(options)

        splitter = QSplitter(Qt.Orientation.Vertical)
        scan_panel = Panel()
        self.diagnostic_table = QTableWidget(0, 6)
        self.diagnostic_table.setHorizontalHeaderLabels(["Tool", "Area", "State", "Version", "Source", "Notes"])
        self.diagnostic_table.verticalHeader().hide()
        self.diagnostic_table.setAlternatingRowColors(True)
        self.diagnostic_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.diagnostic_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.diagnostic_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.diagnostic_table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeMode.Stretch)
        for column in (1, 2, 3, 4):
            self.diagnostic_table.horizontalHeader().setSectionResizeMode(column, QHeaderView.ResizeMode.ResizeToContents)
        scan_panel.add(self.diagnostic_table, 1)
        splitter.addWidget(scan_panel)

        verify_panel = Panel("Verification", "Run command, dependency, PATH, and sample checks for one tool.")
        verify_controls = QHBoxLayout()
        self.verify_tool = QComboBox()
        self.verify_run = _button("Verify tool", "primary")
        self.verify_run.clicked.connect(self.run_verification)
        verify_controls.addWidget(self.verify_tool, 1)
        verify_controls.addWidget(self.verify_run)
        self.verify_output = QPlainTextEdit()
        self.verify_output.setReadOnly(True)
        self.verify_output.setPlaceholderText("Verification output will appear here.")
        verify_panel.layout_box.addLayout(verify_controls)
        verify_panel.add(self.verify_output, 1)
        splitter.addWidget(verify_panel)
        splitter.setSizes([540, 250])
        layout.addWidget(splitter, 1)
        return page

    # Assistant ---------------------------------------------------------
    def _build_assistant_page(self) -> QWidget:
        page, layout = self._page_canvas()
        layout.addWidget(PageHeader("Environment assistant", "Private setup guidance powered by the current local scan. No machine data leaves DevSuite."))
        assistant = Panel()
        self.assistant_output = QLabel("Run a scan, then ask what to install, repair, or optimize.")
        self.assistant_output.setWordWrap(True)
        self.assistant_output.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.assistant_output.setMinimumHeight(180)
        assistant.add(self.assistant_output)
        prompt_row = QHBoxLayout()
        self.assistant_input = QLineEdit()
        self.assistant_input.setPlaceholderText("Ask about local AI, web, DevOps, security, or machine health…")
        self.assistant_input.returnPressed.connect(self.ask_assistant)
        ask = _button("Ask", "primary")
        ask.clicked.connect(self.ask_assistant)
        prompt_row.addWidget(self.assistant_input, 1)
        prompt_row.addWidget(ask)
        assistant.layout_box.addLayout(prompt_row)
        layout.addWidget(assistant)

        quick = Panel("Quick analyses")
        quick_row = QHBoxLayout()
        for text, query in (
            ("Analyze my setup", "analyze my setup"),
            ("Prepare local AI", "prepare me for local AI"),
            ("Build a web stack", "build a modern web stack"),
            ("What is missing?", "what recommended tools are missing"),
        ):
            button = _button(text)
            button.clicked.connect(lambda checked=False, q=query: self.ask_assistant(q))
            quick_row.addWidget(button)
        quick.layout_box.addLayout(quick_row)
        layout.addWidget(quick)
        layout.addStretch()
        return page

    # Activity ----------------------------------------------------------
    def _build_activity_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(26, 24, 26, 26)
        layout.setSpacing(16)
        header = PageHeader("Activity", "A local, copyable record of scans, verifications, and lifecycle commands.")
        clear = _button("Clear view")
        clear.clicked.connect(lambda: self.activity_log.clear())
        header.add_action(clear)
        layout.addWidget(header)
        panel = Panel()
        self.activity_log = QPlainTextEdit()
        self.activity_log.setReadOnly(True)
        self.activity_log.setPlaceholderText("Activity will appear here.")
        panel.add(self.activity_log, 1)
        layout.addWidget(panel, 1)
        return page

    # Settings ----------------------------------------------------------
    def _build_settings_page(self) -> QWidget:
        page, layout = self._page_canvas()
        header = PageHeader("Settings", "Appearance, safety controls, plugins, and configuration storage.")
        save = _button("Save changes", "primary")
        save.clicked.connect(self.save_settings)
        header.add_action(save)
        layout.addWidget(header)

        appearance = Panel("Appearance")
        appearance_row = QHBoxLayout()
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(PALETTES.keys())
        self.theme_combo.setCurrentText(str(self.config.get("ui", {}).get("theme", "obsidian")))
        self.accent_combo = QComboBox()
        self.accent_combo.addItem("Violet", "#7C5CFF")
        self.accent_combo.addItem("Cyan", "#36BFFA")
        self.accent_combo.addItem("Mint", "#31C48D")
        self.accent_combo.addItem("Amber", "#E9A23B")
        current_accent = str(self.config.get("ui", {}).get("accent", "#7C5CFF")).upper()
        match = self.accent_combo.findData(current_accent)
        if match >= 0:
            self.accent_combo.setCurrentIndex(match)
        self.compact_toggle = QCheckBox("Compact density")
        self.compact_toggle.setChecked(bool(self.config.get("ui", {}).get("compact_mode", False)))
        appearance_row.addWidget(QLabel("Theme"))
        appearance_row.addWidget(self.theme_combo)
        appearance_row.addWidget(QLabel("Accent"))
        appearance_row.addWidget(self.accent_combo)
        appearance_row.addWidget(self.compact_toggle)
        appearance_row.addStretch()
        appearance.layout_box.addLayout(appearance_row)
        font_row = QHBoxLayout()
        self.font_slider = QSlider(Qt.Orientation.Horizontal)
        self.font_slider.setRange(90, 125)
        self.font_slider.setValue(round(float(self.config.get("ui", {}).get("font_scale", 1.0)) * 100))
        self.font_value = QLabel(f"{self.font_slider.value()}%")
        self.font_slider.valueChanged.connect(lambda value: self.font_value.setText(f"{value}%"))
        font_row.addWidget(QLabel("Interface scale"))
        font_row.addWidget(self.font_slider, 1)
        font_row.addWidget(self.font_value)
        appearance.layout_box.addLayout(font_row)
        layout.addWidget(appearance)

        safety = Panel("Safety", "Lifecycle actions always show a plan and require explicit approval.")
        self.approval_toggle = QCheckBox("Require approval for lifecycle actions")
        self.approval_toggle.setChecked(bool(self.config.get("approval_per_tool", True)))
        self.sandbox_toggle = QCheckBox("Block download-and-execute command patterns")
        self.sandbox_toggle.setChecked(bool(self.config.get("sandbox_risky", True)))
        safety.add(self.approval_toggle)
        safety.add(self.sandbox_toggle)
        layout.addWidget(safety)

        storage = Panel("Configuration & plugins")
        self.config_location = QLabel(str(self.config_manager.config_path))
        self.config_location.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.config_location.setWordWrap(True)
        storage.add(QLabel("Configuration file"))
        storage.add(self.config_location)
        plugin_text = ", ".join(self.loaded_plugins) if self.loaded_plugins else "No third-party plugins loaded"
        self.plugin_status = QLabel(plugin_text)
        self.plugin_status.setObjectName("muted")
        storage.add(QLabel("Plugins"))
        storage.add(self.plugin_status)
        if self.config_manager.last_error:
            warning = QLabel(f"Portable mode: settings are in memory because the config could not be written. {self.config_manager.last_error}")
            warning.setWordWrap(True)
            warning.setStyleSheet("color: #F4BE5B;")
            storage.add(warning)
        layout.addWidget(storage)
        layout.addStretch()
        return page

    # View population ---------------------------------------------------
    def _populate_static_data(self) -> None:
        self.stack_list.clear()
        for stack in STACKS:
            item = QListWidgetItem(stack.name)
            item.setData(Qt.ItemDataRole.UserRole, stack.key)
            self.stack_list.addItem(item)
        if STACKS:
            self.stack_list.setCurrentRow(0)
        self.verify_tool.clear()
        for tool in sorted(self.registry.all_tools(), key=lambda item: item.name.lower()):
            self.verify_tool.addItem(tool.name, tool.key)

    def _refresh_views(self) -> None:
        self.refresh_overview()
        self.refresh_catalog()
        self.refresh_diagnostics()

    def refresh_overview(self) -> None:
        installed = sum(item.installed for item in self.state.values())
        missing = len(self.state) - installed
        attention = sum(item.status in {ToolStatus.OUTDATED, ToolStatus.BROKEN, ToolStatus.CONFLICT} for item in self.state.values())
        total = max(1, len(self.state))
        readiness = round((installed - attention) / total * 100)
        self.metric_installed.set_value(str(installed), "tools detected")
        self.metric_missing.set_value(str(missing), "available to add")
        self.metric_attention.set_value(str(attention), "outdated or broken")
        self.metric_catalog.set_value(str(len(self.registry.all_tools())), f"across {len(CATEGORY_LABELS)} areas")
        self.health_bar.set_value(readiness)
        last_scan = self._last_scan.strftime("%H:%M") if self._last_scan else "not scanned yet"
        self.health_summary.setText(f"{installed} tools are available on this machine. Last scan: {last_scan}.")

        self.next_actions.clear()
        issues = self.conflicts.detect_conflicts(self.state)
        if issues:
            for issue in issues[:3]:
                self.next_actions.addItem(f"Repair · {issue}")
        recommended = [tool for tool in self.registry.all_tools() if tool.recommended and not self.state[tool.key].installed]
        for tool in recommended[:4]:
            self.next_actions.addItem(f"Add · {tool.name} — {tool.description}")
        if self.next_actions.count() == 0:
            self.next_actions.addItem("Your recommended baseline is healthy. Verify a stack before starting a new project.")

        grouped = self.registry.by_category()
        self.coverage_table.setRowCount(len(grouped))
        for row, (category, tools) in enumerate(grouped.items()):
            count = sum(self.state[tool.key].installed for tool in tools)
            values = (CATEGORY_LABELS.get(category, category), str(count), str(len(tools)), f"{round(count / max(1, len(tools)) * 100)}%")
            for column, value in enumerate(values):
                self.coverage_table.setItem(row, column, QTableWidgetItem(value))

    def _filtered_tools(self) -> list[ToolDefinition]:
        tools = self.registry.all_tools()
        category = self.category_filter.currentData()
        if category:
            tools = [tool for tool in tools if tool.category == category]
        tools = filter_tools_by_mode(tools, self.mode_filter.currentText())
        query = self.catalog_search.text().strip().lower()
        if query:
            tools = [tool for tool in tools if query in f"{tool.key} {tool.name} {tool.description} {tool.category}".lower()]
        state_filter = self.status_filter.currentText()
        if state_filter == "Installed":
            tools = [tool for tool in tools if self.state[tool.key].installed]
        elif state_filter == "Missing":
            tools = [tool for tool in tools if not self.state[tool.key].installed]
        elif state_filter == "Needs attention":
            tools = [tool for tool in tools if self.state[tool.key].status in {ToolStatus.OUTDATED, ToolStatus.BROKEN, ToolStatus.CONFLICT}]
        return sorted(tools, key=lambda item: (item.category, item.name.lower()))

    def refresh_catalog(self) -> None:
        if not hasattr(self, "catalog_table"):
            return
        tools = self._filtered_tools()
        self.catalog_table.blockSignals(True)
        self.catalog_table.setRowCount(len(tools))
        for row, tool in enumerate(tools):
            state = self.state[tool.key]
            check = QTableWidgetItem()
            check.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsUserCheckable)
            check.setCheckState(Qt.CheckState.Unchecked)
            self.catalog_table.setItem(row, 0, check)
            values = (
                tool.name,
                CATEGORY_LABELS.get(tool.category, tool.category),
                state.status.value.replace("_", " ").title(),
                state.version or "—",
                "Yes" if tool.recommended else "",
                tool.key,
            )
            for column, value in enumerate(values, start=1):
                item = QTableWidgetItem(value)
                item.setData(Qt.ItemDataRole.UserRole, tool.key)
                if column == 3:
                    item.setForeground(self._status_color(state.status))
                self.catalog_table.setItem(row, column, item)
        self.catalog_table.blockSignals(False)
        if tools:
            self.catalog_table.selectRow(0)
            self._show_catalog_detail()
        else:
            self.detail_name.setText("No matching tools")
            self.detail_description.setText("Adjust the filters or search phrase.")
            self.detail_commands.clear()
            self.detail_guidance.clear()

    def refresh_diagnostics(self) -> None:
        if not hasattr(self, "diagnostic_table"):
            return
        tools = sorted(self.registry.all_tools(), key=lambda item: (item.category, item.name.lower()))
        self.diagnostic_table.setRowCount(len(tools))
        for row, tool in enumerate(tools):
            state = self.state[tool.key]
            values = (
                tool.name,
                CATEGORY_LABELS.get(tool.category, tool.category),
                state.status.value.title(),
                state.version or "—",
                state.source or "—",
                "; ".join(state.notes) or "—",
            )
            for column, value in enumerate(values):
                item = QTableWidgetItem(value)
                item.setData(Qt.ItemDataRole.UserRole, tool.key)
                if column == 2:
                    item.setForeground(self._status_color(state.status))
                self.diagnostic_table.setItem(row, column, item)

    def _show_catalog_detail(self) -> None:
        row = self.catalog_table.currentRow()
        item = self.catalog_table.item(row, 1) if row >= 0 else None
        key = item.data(Qt.ItemDataRole.UserRole) if item else None
        tool = self.registry.get(key) if key else None
        if not tool:
            return
        state = self.state[tool.key]
        self.detail_name.setText(tool.name)
        self.detail_description.setText(tool.description)
        dependencies = ", ".join(tool.dependencies) if tool.dependencies else "none"
        auth = "  ·  Sign-in required" if tool.requires_auth else ""
        homepage = f"\nWebsite: {tool.homepage}" if tool.homepage else ""
        self.detail_meta.setText(
            f"{CATEGORY_LABELS.get(tool.category, tool.category)}  ·  {state.status.value.title()}{auth}"
            f"\nDependencies: {dependencies}{homepage}"
        )
        commands = self.orchestrator.preview(tool)
        self.detail_commands.setPlainText("\n".join(f"$ {command}" for command in commands))
        guidance: list[str] = []
        if tool.setup_notes:
            guidance.append("SETUP\n" + "\n".join(f"• {note}" for note in tool.setup_notes))
        if tool.debug_tips:
            guidance.append("RECOVERY\n" + "\n".join(f"• {tip}" for tip in tool.debug_tips))
        self.detail_guidance.setPlainText("\n\n".join(guidance))
        self.update_button.setEnabled(state.installed and bool(self.orchestrator.preview(tool, "update")))
        self.uninstall_button.setEnabled(state.installed and bool(self.orchestrator.preview(tool, "uninstall")))

    def _show_stack(self, row: int) -> None:
        if row < 0 or row >= len(STACKS):
            return
        stack = STACKS[row]
        self.stack_name.setText(stack.name)
        self.stack_summary.setText(stack.summary)
        self.stack_audience.setText(f"Designed for {stack.audience}")
        self.stack_tools.clear()
        for key in stack.tool_keys:
            tool = self.registry.get(key)
            if not tool:
                continue
            state = self.state[tool.key]
            marker = "Installed" if state.installed else "Missing"
            self.stack_tools.addItem(f"{tool.name}   ·   {marker}")

    # Actions -----------------------------------------------------------
    def navigate(self, index: int) -> None:
        self.pages.setCurrentIndex(index)
        self.breadcrumb.setText(self.page_names[index])
        for position, button in enumerate(self.nav_buttons):
            button.setChecked(position == index)
        if index == 4:
            self.ask_assistant("analyze my setup")

    def _global_search(self) -> None:
        query = self.global_search.text().strip()
        self.catalog_search.setText(query)
        self.navigate(1)

    def run_scan(self) -> None:
        if self._busy_count:
            return
        options = ScanOptions(path=self.scan_path.isChecked(), registry=self.scan_registry.isChecked(), versions=self.scan_versions.isChecked())
        worker = FunctionWorker(self.scanner.scan, options)
        worker.signals.result.connect(self._scan_completed)
        worker.signals.error.connect(self._task_error)
        worker.signals.finished.connect(lambda: self._end_task("Scan complete"))
        self._begin_task("Scanning machine", indeterminate=True)
        self._log("Scan started")
        self.thread_pool.start(worker)

    def _scan_completed(self, result: object) -> None:
        if not isinstance(result, dict):
            return
        self.state = result
        self._last_scan = datetime.now()
        managers = self.scanner.package_manager_presence()
        active = [name for name, present in managers.items() if present]
        self.package_managers.setText("Package managers: " + (", ".join(active) if active else "none detected"))
        self._refresh_views()
        self._show_stack(self.stack_list.currentRow())
        self._log(f"Scan completed · {sum(item.installed for item in self.state.values())} installed")

    def _selected_catalog_tools(self) -> list[ToolDefinition]:
        selected: list[ToolDefinition] = []
        for row in range(self.catalog_table.rowCount()):
            check = self.catalog_table.item(row, 0)
            key_item = self.catalog_table.item(row, 1)
            if check and key_item and check.checkState() == Qt.CheckState.Checked:
                tool = self.registry.get(str(key_item.data(Qt.ItemDataRole.UserRole)))
                if tool:
                    selected.append(tool)
        return selected

    def _detail_tools(self) -> list[ToolDefinition]:
        row = self.catalog_table.currentRow()
        item = self.catalog_table.item(row, 1) if row >= 0 else None
        tool = self.registry.get(str(item.data(Qt.ItemDataRole.UserRole))) if item else None
        return [tool] if tool else []

    def _preview_text(self, tools: list[ToolDefinition], action: str = "install") -> str:
        lines = [f"{action.title()} plan · {len(tools)} tool{'s' if len(tools) != 1 else ''}"]
        for tool in tools:
            lines.append(f"\n{tool.name}")
            commands = self.orchestrator.preview(tool, action)
            lines.extend(f"  $ {command}" for command in commands)
            if not commands:
                lines.append("  No command is available for this platform")
        return "\n".join(lines)

    def preview_selected(self) -> None:
        tools = self._selected_catalog_tools() or self._detail_tools()
        if not tools:
            QMessageBox.information(self, "Nothing selected", "Select at least one catalog tool.")
            return
        tools = self.registry.resolve_dependencies(tools)
        QMessageBox.information(self, "Lifecycle preview", self._preview_text(tools))

    def start_lifecycle(self, action: str, tools: list[ToolDefinition] | None = None) -> None:
        selected = tools or self._selected_catalog_tools() or self._detail_tools()
        if not selected:
            QMessageBox.information(self, "Nothing selected", "Select at least one catalog tool.")
            return
        if action == "install":
            selected = self.registry.resolve_dependencies(selected)
            selected = [tool for tool in selected if not self.state.get(tool.key, _missing_state(tool)).installed]
        executable = [tool for tool in selected if self.orchestrator.preview(tool, action)]
        if not executable:
            QMessageBox.warning(self, "Unavailable", f"No {action} command is available for the selected tools on this platform.")
            return
        plan = self._preview_text(executable, action)
        title = f"Approve {action}"
        message = plan + "\n\nThis may change system-wide software. Continue?"
        answer = QMessageBox.question(self, title, message, QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel)
        if answer != QMessageBox.StandardButton.Yes:
            return
        worker = LifecycleWorker(self.orchestrator, executable, action)
        worker.signals.log.connect(self._log)
        worker.signals.progress.connect(self._lifecycle_progress)
        worker.signals.result.connect(lambda results: self._lifecycle_completed(action, results))
        worker.signals.error.connect(self._task_error)
        worker.signals.finished.connect(lambda: self._end_task(f"{action.title()} finished"))
        self._begin_task(f"{action.title()} in progress", indeterminate=False)
        self.navigate(5)
        self.thread_pool.start(worker)

    def _lifecycle_progress(self, value: int, label: str) -> None:
        self.activity_progress.setValue(value)
        self.activity_status.setText(label)

    def _lifecycle_completed(self, action: str, result: object) -> None:
        results = result if isinstance(result, list) else []
        succeeded = sum(item.success for item in results)
        self._log(f"{action.title()} completed · {succeeded}/{len(results)} succeeded")
        QTimer.singleShot(100, self.run_scan)

    def install_current_stack(self) -> None:
        row = self.stack_list.currentRow()
        if row < 0:
            return
        stack = STACKS[row]
        tools = [tool for key in stack.tool_keys if (tool := self.registry.get(key)) and not self.state[key].installed]
        if not tools:
            QMessageBox.information(self, "Stack ready", "Every tool in this stack is already detected.")
            return
        self.start_lifecycle("install", tools)

    def run_verification(self) -> None:
        key = self.verify_tool.currentData()
        tool = self.registry.get(str(key))
        if not tool or self._busy_count:
            return
        worker = FunctionWorker(self.testing_engine.run_for_tool, tool)
        worker.signals.result.connect(self._verification_completed)
        worker.signals.error.connect(self._task_error)
        worker.signals.finished.connect(lambda: self._end_task("Verification complete"))
        self._begin_task(f"Verifying {tool.name}", indeterminate=True)
        self.thread_pool.start(worker)

    def _verification_completed(self, result: object) -> None:
        if result is None:
            return
        lines = [f"{result.tool} · {'PASSED' if result.passed else 'NEEDS ATTENTION'}"]
        for command, ok, output in result.command_results:
            lines.append(f"\n{'PASS' if ok else 'FAIL'}  {command}")
            if output:
                lines.append(output[-1200:])
        lines.append(f"\nPATH: {'pass' if result.path_ok else 'fail'}")
        lines.append(f"Dependencies: {'pass' if result.dependency_ok else 'fail'}")
        lines.append(f"Sample: {'pass' if result.sample_ok else 'fail'}")
        tool = self.registry.get(result.tool)
        if not result.passed and tool and tool.debug_tips:
            lines.append("\nRECOVERY GUIDE")
            lines.extend(f"- {tip}" for tip in tool.debug_tips)
        text = "\n".join(lines)
        self.verify_output.setPlainText(text)
        self._log(f"Verification {result.tool} · {'passed' if result.passed else 'failed'}")

    def ask_assistant(self, query: str | None = None) -> None:
        question = query or self.assistant_input.text()
        self.assistant_output.setText(self.advisor.answer(question, self.state))
        if query is None:
            self.assistant_input.clear()

    def export_report(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, "Export diagnostic report", "devsuite-report.json", "JSON report (*.json)")
        if not path:
            return
        data = {
            "generated_at": datetime.now().astimezone().isoformat(),
            "platform": {"system": platform.system(), "release": platform.release(), "machine": platform.machine()},
            "tools": {
                key: {
                    "installed": item.installed,
                    "version": item.version,
                    "status": item.status.value,
                    "source": item.source,
                    "notes": item.notes,
                }
                for key, item in self.state.items()
            },
        }
        Path(path).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        self._log(f"Report exported · {path}")

    def save_settings(self) -> None:
        ui = self.config.setdefault("ui", {})
        ui["theme"] = self.theme_combo.currentText()
        ui["accent"] = self.accent_combo.currentData()
        ui["font_scale"] = round(self.font_slider.value() / 100, 2)
        ui["compact_mode"] = self.compact_toggle.isChecked()
        self.config["mode"] = self.mode_filter.currentText()
        self.config["approval_per_tool"] = self.approval_toggle.isChecked()
        self.config["sandbox_risky"] = self.sandbox_toggle.isChecked()
        try:
            self.config_manager.save(self.config)
        except OSError as exc:
            QMessageBox.warning(self, "Could not save settings", str(exc))
            return
        self.orchestrator.validator.approval_per_tool = self.approval_toggle.isChecked()
        self.orchestrator.validator.sandbox_risky = self.sandbox_toggle.isChecked()
        self._apply_theme()
        self._log("Settings saved")
        QMessageBox.information(self, "Settings saved", "Your DevSuite preferences were applied.")

    def switch_theme(self, *_: object) -> None:
        theme = str(self.quick_theme_combo.currentData() or "obsidian")
        ui = self.config.setdefault("ui", {})
        if ui.get("theme") == theme:
            return
        ui["theme"] = theme
        if hasattr(self, "theme_combo"):
            self.theme_combo.blockSignals(True)
            self.theme_combo.setCurrentText(theme)
            self.theme_combo.blockSignals(False)
        try:
            self.config_manager.save(self.config)
        except OSError as exc:
            self._log(f"Theme preference could not be saved · {exc}")
        self._apply_theme()
        self._log(f"Theme changed · {theme}")

    # Helpers -----------------------------------------------------------
    def _apply_theme(self) -> None:
        ui = self.config.get("ui", {})
        if hasattr(self, "quick_theme_combo"):
            theme_index = self.quick_theme_combo.findData(str(ui.get("theme", "obsidian")))
            if theme_index >= 0 and theme_index != self.quick_theme_combo.currentIndex():
                self.quick_theme_combo.blockSignals(True)
                self.quick_theme_combo.setCurrentIndex(theme_index)
                self.quick_theme_combo.blockSignals(False)
        self.setStyleSheet(
            stylesheet(
                str(ui.get("theme", "obsidian")),
                str(ui.get("accent", "#7C5CFF")),
                float(ui.get("font_scale", 1.0)),
                bool(ui.get("compact_mode", False)),
            )
        )

    def _begin_task(self, message: str, indeterminate: bool) -> None:
        self._busy_count += 1
        self.activity_status.setText(message)
        self.activity_progress.setRange(0, 0 if indeterminate else 100)
        self.activity_progress.setValue(0)
        self.activity_progress.show()
        self.scan_now_button.setEnabled(False)
        self.activity_dot.setStyleSheet("color: #F4BE5B;")

    def _end_task(self, message: str) -> None:
        self._busy_count = max(0, self._busy_count - 1)
        if self._busy_count == 0:
            self.activity_status.setText(message)
            self.activity_progress.hide()
            self.scan_now_button.setEnabled(True)
            self.activity_dot.setStyleSheet("color: #62D6A5;")

    def _task_error(self, message: str) -> None:
        self._log(f"ERROR · {message}")
        QMessageBox.warning(self, "Task failed", message)

    def _log(self, line: str) -> None:
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.activity_log.appendPlainText(f"{timestamp}  {line}")

    def _start_resource_timer(self) -> None:
        self.resource_timer = QTimer(self)
        self.resource_timer.timeout.connect(self._update_resources)
        self.resource_timer.start(1500)

    def _update_resources(self) -> None:
        cpu = psutil.cpu_percent(interval=None)
        ram = psutil.virtual_memory().percent
        self.resource_status.setText(f"CPU {cpu:.0f}%  ·  RAM {ram:.0f}%")

    @staticmethod
    def _status_color(status: ToolStatus) -> QColor:
        if status == ToolStatus.OK:
            return QColor("#62D6A5")
        if status in {ToolStatus.OUTDATED, ToolStatus.BROKEN, ToolStatus.CONFLICT}:
            return QColor("#F4BE5B")
        return QColor("#8F9AAD")


def _app_icon() -> QIcon:
    pixmap = QPixmap(64, 64)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setBrush(QColor("#7C5CFF"))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawRoundedRect(4, 4, 56, 56, 15, 15)
    painter.setPen(QColor("white"))
    font = painter.font()
    font.setPixelSize(32)
    font.setBold(True)
    painter.setFont(font)
    painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, "D")
    painter.end()
    return QIcon(pixmap)


def _load_application_fonts() -> None:
    candidates = (
        Path("C:/Windows/Fonts/segoeui.ttf"),
        Path("C:/Windows/Fonts/seguisb.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        Path("/System/Library/Fonts/SFNS.ttf"),
    )
    for candidate in candidates:
        if candidate.exists():
            QFontDatabase.addApplicationFont(str(candidate))


def run_gui() -> int:
    app = QApplication.instance() or QApplication(sys.argv[:1])
    app.setStyle("Fusion")
    app.setApplicationName("DevSuite")
    app.setOrganizationName("DevSuite")
    app.setWindowIcon(_app_icon())
    window = DevSuiteMainWindow()
    window.show()
    return app.exec()
