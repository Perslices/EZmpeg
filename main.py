"""Punto de entrada de la aplicación EZmpeg."""

from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from ezmpeg import theme
from ezmpeg.window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("EZmpeg")
    theme.apply(app, theme.detect_scheme(app))

    window = MainWindow()
    window.show()

    app.styleHints().colorSchemeChanged.connect(
        lambda scheme: window.apply_scheme(theme.name_of(scheme))
    )
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
