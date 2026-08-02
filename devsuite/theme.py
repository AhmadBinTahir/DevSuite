from __future__ import annotations


PALETTES = {
    "obsidian": {
        "canvas": "#090B0F",
        "sidebar": "#0D1016",
        "surface": "#11151D",
        "surface_2": "#171C26",
        "hover": "#1D2330",
        "border": "#252C39",
        "text": "#F4F7FB",
        "muted": "#8F9AAD",
        "subtle": "#5E697B",
        "positive": "#62D6A5",
        "warning": "#F4BE5B",
        "danger": "#FF6B7A",
    },
    "graphite": {
        "canvas": "#121316",
        "sidebar": "#17181C",
        "surface": "#1D1F24",
        "surface_2": "#24272E",
        "hover": "#2A2E36",
        "border": "#343944",
        "text": "#F7F7F8",
        "muted": "#A0A5AF",
        "subtle": "#6E747F",
        "positive": "#6ED7A9",
        "warning": "#F3BD64",
        "danger": "#FF7584",
    },
    "light": {
        "canvas": "#F6F7FA",
        "sidebar": "#FFFFFF",
        "surface": "#FFFFFF",
        "surface_2": "#F0F2F7",
        "hover": "#E8EBF2",
        "border": "#D8DDE7",
        "text": "#171A22",
        "muted": "#626C7F",
        "subtle": "#8D97A8",
        "positive": "#11845B",
        "warning": "#A96900",
        "danger": "#D6364C",
    },
}


def stylesheet(theme: str, accent: str, font_scale: float = 1.0, compact: bool = False) -> str:
    p = PALETTES.get(theme, PALETTES["obsidian"])
    font = max(11, round(13 * font_scale))
    pad = 7 if compact else 10
    row = 32 if compact else 38
    return f"""
    * {{ outline: none; }}
    QMainWindow, QWidget#appRoot {{ background: {p['canvas']}; color: {p['text']}; }}
    QScrollArea, QScrollArea > QWidget > QWidget, QStackedWidget {{ background: {p['canvas']}; border: 0; }}
    QWidget {{ color: {p['text']}; font-family: "Segoe UI", "Inter", sans-serif; font-size: {font}px; }}
    QFrame#sidebar {{ background: {p['sidebar']}; border-right: 1px solid {p['border']}; }}
    QFrame#topbar {{ background: {p['canvas']}; border-bottom: 1px solid {p['border']}; }}
    QLabel#brandMark {{ background: {accent}; color: white; border-radius: 10px; font-size: 18px; font-weight: 800; }}
    QLabel#brandName {{ font-size: 17px; font-weight: 750; }}
    QLabel#brandMeta, QLabel#caption, QLabel#muted {{ color: {p['muted']}; }}
    QLabel#pageTitle {{ font-size: {round(26 * font_scale)}px; font-weight: 750; }}
    QLabel#sectionTitle {{ font-size: {round(17 * font_scale)}px; font-weight: 700; }}
    QLabel#metricValue {{ font-size: {round(28 * font_scale)}px; font-weight: 760; }}
    QLabel#metricLabel {{ color: {p['muted']}; font-weight: 600; }}
    QFrame#panel, QFrame#metricCard {{ background: {p['surface']}; border: 1px solid {p['border']}; border-radius: 11px; }}
    QFrame#metricCard:hover {{ border-color: {accent}; }}
    QPushButton {{ background: {p['surface_2']}; color: {p['text']}; border: 1px solid {p['border']}; border-radius: 8px; padding: {pad}px {pad + 5}px; font-weight: 600; }}
    QPushButton:hover {{ background: {p['hover']}; border-color: {p['subtle']}; }}
    QPushButton:pressed {{ background: {p['surface']}; }}
    QPushButton:disabled {{ color: {p['subtle']}; background: {p['surface']}; }}
    QPushButton[kind="primary"] {{ background: {accent}; color: white; border-color: {accent}; }}
    QPushButton[kind="primary"]:hover {{ background: {accent}; border-color: white; }}
    QPushButton[kind="danger"] {{ color: {p['danger']}; }}
    QPushButton[nav="true"] {{ text-align: left; color: {p['muted']}; background: transparent; border: 0; border-radius: 8px; padding: 10px 14px; }}
    QPushButton[nav="true"]:hover {{ color: {p['text']}; background: {p['hover']}; }}
    QPushButton[nav="true"]:checked {{ color: white; background: {accent}; }}
    QLineEdit, QComboBox, QSpinBox, QTextEdit, QPlainTextEdit {{ background: {p['surface']}; color: {p['text']}; border: 1px solid {p['border']}; border-radius: 8px; padding: {pad}px; selection-background-color: {accent}; }}
    QLineEdit:focus, QComboBox:focus, QTextEdit:focus {{ border-color: {accent}; }}
    QComboBox::drop-down {{ border: 0; width: 24px; }}
    QComboBox#themeSwitcher {{ min-width: 92px; font-weight: 650; }}
    QComboBox QAbstractItemView {{ background: {p['surface_2']}; color: {p['text']}; border: 1px solid {p['border']}; selection-background-color: {accent}; padding: 4px; }}
    QTableWidget, QListWidget {{ background: transparent; alternate-background-color: {p['surface_2']}; border: 0; gridline-color: {p['border']}; selection-background-color: {accent}; selection-color: white; }}
    QTableWidget::item, QListWidget::item {{ min-height: {row}px; padding: 4px 8px; border-bottom: 1px solid {p['border']}; }}
    QListWidget::item {{ border-radius: 7px; border-bottom: 0; margin: 2px 0; }}
    QHeaderView::section {{ background: {p['surface']}; color: {p['muted']}; border: 0; border-bottom: 1px solid {p['border']}; padding: 9px 8px; font-weight: 650; }}
    QCheckBox {{ spacing: 8px; color: {p['muted']}; }}
    QCheckBox::indicator {{ width: 17px; height: 17px; border: 1px solid {p['subtle']}; border-radius: 5px; background: {p['surface']}; }}
    QCheckBox::indicator:checked {{ background: {accent}; border-color: {accent}; }}
    QTableWidget::indicator {{ width: 15px; height: 15px; border: 1px solid {p['subtle']}; border-radius: 4px; background: {p['surface_2']}; }}
    QTableWidget::indicator:checked {{ background: {accent}; border-color: {accent}; }}
    QPushButton[kind="danger"]:disabled {{ color: {p['subtle']}; }}
    QProgressBar {{ background: {p['surface_2']}; border: 0; border-radius: 4px; height: 8px; text-align: center; color: transparent; }}
    QProgressBar::chunk {{ background: {p['positive']}; border-radius: 4px; }}
    QScrollBar:vertical {{ background: transparent; width: 9px; margin: 2px; }}
    QScrollBar::handle:vertical {{ background: {p['border']}; border-radius: 4px; min-height: 30px; }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
    QSplitter::handle {{ background: {p['border']}; width: 1px; }}
    QToolTip {{ background: {p['surface_2']}; color: {p['text']}; border: 1px solid {p['border']}; padding: 6px; }}
    """
