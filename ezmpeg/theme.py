"""Estilos y utilidades de renderizado HTML para la interfaz."""

from __future__ import annotations

from string import Template

from PySide6.QtCore import Qt

LIGHT = "light"
DARK = "dark"

_LIGHT_TOKENS = {
    "text": "#1f2430",
    "title": "#232a3d",
    "subtitle": "#7b829b",
    "panel_title": "#2b3350",
    "label": "#8a90a6",
    "window_bg": "#eef1f8",
    "panel_bg": "#ffffff",
    "panel_border": "#dde1ee",
    "button_bg": "#f2f4fb",
    "button_border": "#d7dcec",
    "button_text": "#333c5a",
    "button_hover": "#e8ebf7",
    "button_pressed": "#dfe3f2",
    "accent": "#5b6cff",
    "accent_hover": "#4c5cf0",
    "accent_pressed": "#4353e0",
    "accent_text": "#5b6cff",
    "success": "#12b886",
    "success_hover": "#0da678",
    "ghost_border": "#c3c9df",
    "ghost_hover": "#f0f2ff",
    "table_bg": "#ffffff",
    "table_border": "#e3e7f3",
    "gridline": "#eef1f8",
    "selection_bg": "#e4e8ff",
    "selection_text": "#232a3d",
    "item_border": "#f1f3fa",
    "header_bg": "#f7f8fd",
    "header_text": "#6b7290",
    "input_bg": "#fbfcff",
    "command_bg": "#1e2233",
    "command_border": "#2c3350",
    "command_text": "#9fe8c9",
    "scrollbar": "#ccd2e6",
    "scrollbar_hover": "#b3bad4",
    "progress_bg": "#eef1f8",
    "html_text": "#2b3350",
    "html_muted": "#8a90a6",
    "html_accent": "#12b886",
    "html_strike": "#aab0c4",
}

_DARK_TOKENS = {
    "text": "#d9deec",
    "title": "#f0f3fa",
    "subtitle": "#98a0b7",
    "panel_title": "#e3e8f4",
    "label": "#8b94ab",
    "window_bg": "#14161d",
    "panel_bg": "#1c1f2a",
    "panel_border": "#2b3040",
    "button_bg": "#262b39",
    "button_border": "#353c4e",
    "button_text": "#d5dae8",
    "button_hover": "#2f3547",
    "button_pressed": "#383f54",
    "accent": "#5e6bdd",
    "accent_hover": "#525fc9",
    "accent_pressed": "#46529f",
    "accent_text": "#9aa6ff",
    "success": "#0e8563",
    "success_hover": "#0b7154",
    "ghost_border": "#3a4155",
    "ghost_hover": "#242a38",
    "table_bg": "#1c1f2a",
    "table_border": "#2b3040",
    "gridline": "#232838",
    "selection_bg": "#33406b",
    "selection_text": "#f0f3fa",
    "item_border": "#232838",
    "header_bg": "#222736",
    "header_text": "#9aa3ba",
    "input_bg": "#181b24",
    "command_bg": "#0f1117",
    "command_border": "#2b3040",
    "command_text": "#8fe0bb",
    "scrollbar": "#3a4155",
    "scrollbar_hover": "#4a5270",
    "progress_bg": "#232838",
    "html_text": "#d9deec",
    "html_muted": "#8b94ab",
    "html_accent": "#3ad6a4",
    "html_strike": "#5f677d",
}

_TOKENS = {LIGHT: _LIGHT_TOKENS, DARK: _DARK_TOKENS}
_current: dict[str, str] = _LIGHT_TOKENS

_TEMPLATE = Template(
    """
* {
    font-family: "Segoe UI", "Inter", system-ui, sans-serif;
    font-size: 13px;
    color: $text;
}

QMainWindow, QWidget#root {
    background: $window_bg;
}

QDialog, QMessageBox, QProgressDialog {
    background: $window_bg;
}

QToolTip {
    background: $panel_bg;
    color: $text;
    border: 1px solid $panel_border;
    padding: 4px 6px;
}

QLabel {
    background: transparent;
}

QLabel#appTitle {
    font-size: 22px;
    font-weight: 700;
    color: $title;
}

QLabel#appSubtitle {
    font-size: 12px;
    color: $subtitle;
}

QLabel#panelTitle {
    font-size: 14px;
    font-weight: 700;
    color: $panel_title;
}

QLabel#panelSubtitle, QLabel#fieldLabel {
    font-size: 11px;
    font-weight: 600;
    color: $label;
    text-transform: uppercase;
    letter-spacing: 0.6px;
}

QLabel#badge {
    color: $accent_text;
    background: $ghost_hover;
    border-radius: 6px;
    padding: 2px 8px;
    font-weight: 600;
}

QLabel#hint {
    color: $subtitle;
}

QLabel#unit {
    color: $label;
}

QLabel#command {
    background: $command_bg;
    border: 1px solid $command_border;
    border-radius: 6px;
    padding: 8px;
    color: $command_text;
    font-family: "Cascadia Mono", "Consolas", monospace;
}

QFrame#panel {
    background: $panel_bg;
    border: 1px solid $panel_border;
    border-radius: 12px;
}

QPushButton {
    background: $button_bg;
    border: 1px solid $button_border;
    border-radius: 8px;
    padding: 7px 14px;
    font-weight: 600;
    color: $button_text;
}

QPushButton:hover {
    background: $button_hover;
}

QPushButton:pressed {
    background: $button_pressed;
}

QPushButton:disabled {
    color: $label;
    background: $button_bg;
    border-color: $button_border;
}

QPushButton#primary {
    background: $accent;
    border: 1px solid $accent;
    color: #ffffff;
}

QPushButton#primary:hover {
    background: $accent_hover;
}

QPushButton#primary:pressed {
    background: $accent_pressed;
}

QPushButton#success {
    background: $success;
    border: 1px solid $success;
    color: #ffffff;
}

QPushButton#success:hover {
    background: $success_hover;
}

QPushButton#ghost {
    background: transparent;
    border: 1px dashed $ghost_border;
    color: $accent_text;
}

QPushButton#ghost:hover {
    background: $ghost_hover;
}

QLineEdit {
    background: $input_bg;
    border: 1px solid $table_border;
    border-radius: 8px;
    padding: 7px 10px;
    color: $text;
    selection-background-color: $selection_bg;
    selection-color: $selection_text;
}

QLineEdit:focus {
    border-color: $accent;
}

QComboBox {
    background: $input_bg;
    border: 1px solid $table_border;
    border-radius: 8px;
    padding: 6px 10px;
    color: $text;
}

QComboBox:focus {
    border-color: $accent;
}

QComboBox::drop-down {
    border: none;
    width: 22px;
}

QComboBox QAbstractItemView {
    background: $panel_bg;
    color: $text;
    border: 1px solid $panel_border;
    selection-background-color: $selection_bg;
    selection-color: $selection_text;
    outline: none;
}

QTableWidget {
    background: $table_bg;
    border: 1px solid $table_border;
    border-radius: 8px;
    gridline-color: $gridline;
    selection-background-color: $selection_bg;
    selection-color: $selection_text;
    outline: none;
    alternate-background-color: $window_bg;
}

QTableWidget::item {
    padding: 6px 8px;
    border-bottom: 1px solid $item_border;
}

QTableCornerButton::section {
    background: $header_bg;
    border: none;
}

QHeaderView {
    background: $header_bg;
}

QHeaderView::section {
    background: $header_bg;
    color: $header_text;
    padding: 7px 8px;
    border: none;
    border-bottom: 1px solid $table_border;
    font-weight: 700;
}

QTextEdit {
    background: $input_bg;
    border: 1px solid $table_border;
    border-radius: 8px;
    padding: 8px;
    color: $text;
    selection-background-color: $selection_bg;
    selection-color: $selection_text;
}

QTextEdit#command {
    background: $command_bg;
    border: 1px solid $command_border;
    color: $command_text;
    font-family: "Cascadia Mono", "Consolas", monospace;
    font-size: 12px;
}

QListWidget {
    background: $table_bg;
    border: 1px solid $table_border;
    border-radius: 8px;
    outline: none;
}

QListWidget::item {
    padding: 8px 10px;
    border-bottom: 1px solid $item_border;
    color: $text;
}

QListWidget::item:selected {
    background: $selection_bg;
    color: $selection_text;
}

QProgressBar {
    background: $progress_bg;
    border: 1px solid $table_border;
    border-radius: 6px;
    text-align: center;
    color: $text;
}

QProgressBar::chunk {
    background: $accent;
    border-radius: 5px;
}

QSplitter::handle {
    background: transparent;
}

QScrollBar:vertical {
    background: transparent;
    width: 10px;
    margin: 4px 2px;
}

QScrollBar::handle:vertical {
    background: $scrollbar;
    border-radius: 5px;
    min-height: 28px;
}

QScrollBar::handle:vertical:hover {
    background: $scrollbar_hover;
}

QScrollBar::add-line, QScrollBar::sub-line {
    height: 0;
}

QScrollBar:horizontal {
    background: transparent;
    height: 10px;
    margin: 2px 4px;
}

QScrollBar::handle:horizontal {
    background: $scrollbar;
    border-radius: 5px;
    min-width: 28px;
}

QScrollBar::handle:horizontal:hover {
    background: $scrollbar_hover;
}

QScrollBar::add-page, QScrollBar::sub-page {
    background: transparent;
}
"""
)


def name_of(color_scheme: Qt.ColorScheme) -> str:
    """Convierte el esquema de Qt en ``"dark"`` o ``"light"``."""

    return DARK if color_scheme == Qt.ColorScheme.Dark else LIGHT


def detect_scheme(app) -> str:
    try:
        return name_of(app.styleHints().colorScheme())
    except AttributeError:
        return LIGHT


def apply(app, scheme: str) -> None:
    """Aplica el estilo e indica a los renderizadores qué paleta usar."""

    global _current
    _current = _TOKENS.get(scheme, _LIGHT_TOKENS)
    app.setStyleSheet(_TEMPLATE.substitute(**_current))


def current_scheme() -> str:
    return DARK if _current is _DARK_TOKENS else LIGHT


def _escape(value: str) -> str:
    return (
        str(value)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def _row(name: str, value_html: str) -> str:
    return (
        "<tr>"
        f'<td style="padding:3px 14px 3px 0; color:{_current["html_muted"]}; white-space:nowrap;">'
        f"{_escape(name)}</td>"
        f'<td style="padding:3px 0; color:{_current["html_text"]};">{value_html}</td>'
        "</tr>"
    )


def original_html(rows: list[tuple[str, str]]) -> str:
    body = "".join(_row(name, _escape(value)) for name, value in rows)
    return f'<table cellspacing="0" cellpadding="0">{body}</table>'


def modified_html(rows: list[tuple[str, str, str | None]]) -> str:
    cells = []
    for name, original, new_value in rows:
        if new_value is None:
            value_html = _escape(original)
        else:
            value_html = (
                f'<span style="color:{_current["html_strike"]}; '
                f'text-decoration:line-through;">{_escape(original)}</span>'
                f'<span style="color:{_current["html_muted"]};">&nbsp;→&nbsp;</span>'
                f'<b style="color:{_current["html_accent"]};">{_escape(new_value)}</b>'
            )
        cells.append(_row(name, value_html))
    body = "".join(cells)
    return f'<table cellspacing="0" cellpadding="0">{body}</table>'


def placeholder_html(message: str) -> str:
    return (
        f'<span style="color:{_current["html_muted"]}; font-style:italic;">'
        f"{_escape(message)}</span>"
    )
