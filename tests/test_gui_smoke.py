from __future__ import annotations

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtWidgets import QApplication  # noqa: E402

from devsuite.gui import DevSuiteMainWindow  # noqa: E402


def test_main_window_builds_all_primary_surfaces(tmp_path):
    app = QApplication.instance() or QApplication([])
    window = DevSuiteMainWindow(tmp_path / "config.json", auto_scan=False)
    assert window.pages.count() == 7
    assert window.catalog_table.rowCount() >= 120
    assert window.stack_list.count() >= 20
    window.catalog_search.setText("ollama")
    app.processEvents()
    assert window.catalog_table.rowCount() == 1
    assert window.catalog_table.item(0, 1).text() == "Ollama"
    assert window.detail_name.text() == "Ollama"
    window.navigate(4)
    assert "machine" in window.assistant_output.text().lower() or "tools" in window.assistant_output.text().lower()
    window.ask_assistant("prepare me for local ai")
    assert "ai" in window.assistant_output.text().lower()
    window.quick_theme_combo.setCurrentIndex(window.quick_theme_combo.findData("light"))
    app.processEvents()
    assert window.config["ui"]["theme"] == "light"
    window.close()
    app.processEvents()
