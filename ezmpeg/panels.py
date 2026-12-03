"""Paneles de la ventana principal: archivos, modificadores y vista previa."""

from __future__ import annotations

from typing import Callable

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QAbstractItemView,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from . import theme
from .models import MediaFile, Modifier

AttributeBuilder = Callable[[MediaFile], str]


class FilePanel(QFrame):
    """Tabla de archivos con un visor de atributos debajo."""

    fileSelected = Signal(object)

    def __init__(self, title: str, subtitle: str = "", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("panel")
        self.files: list[MediaFile] = []
        self._attribute_builder: AttributeBuilder = self._default_attributes
        self._build_ui(title, subtitle)
        self.table.itemSelectionChanged.connect(self._on_selection_changed)

    def _build_ui(self, title: str, subtitle: str) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 16)
        layout.setSpacing(10)

        title_label = QLabel(title)
        title_label.setObjectName("panelTitle")
        layout.addWidget(title_label)
        if subtitle:
            subtitle_label = QLabel(subtitle)
            subtitle_label.setObjectName("panelSubtitle")
            layout.addWidget(subtitle_label)

        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["Archivo", "Tipo", "Duración"])
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        layout.addWidget(self.table, 1)

        field_label = QLabel("Atributos del archivo")
        field_label.setObjectName("fieldLabel")
        layout.addWidget(field_label)

        self.attributes = QTextEdit()
        self.attributes.setReadOnly(True)
        self.attributes.setMinimumHeight(180)
        layout.addWidget(self.attributes)

        self._refresh_attributes()

    # ------------------------------------------------------------- content
    def set_files(self, files: list[MediaFile]) -> None:
        self.files = list(files)
        self.table.setRowCount(0)
        for media in self.files:
            self._append_row(media)
        if self.files:
            self.table.selectRow(0)
        else:
            self._refresh_attributes()

    def add_file(self, media: MediaFile) -> None:
        self.files.append(media)
        self._append_row(media)
        if self.table.currentRow() < 0:
            self.table.selectRow(self.table.rowCount() - 1)

    def _append_row(self, media: MediaFile) -> None:
        row = self.table.rowCount()
        self.table.insertRow(row)
        name_item = QTableWidgetItem(media.name)
        name_item.setData(Qt.ItemDataRole.UserRole, media)
        self.table.setItem(row, 0, name_item)
        self.table.setItem(row, 1, QTableWidgetItem(media.kind))
        self.table.setItem(row, 2, QTableWidgetItem(media.duration))

    def current_file(self) -> MediaFile | None:
        row = self.table.currentRow()
        if row < 0:
            return None
        item = self.table.item(row, 0)
        return item.data(Qt.ItemDataRole.UserRole) if item else None

    # ------------------------------------------------------------ rendering
    def set_attribute_builder(self, builder: AttributeBuilder) -> None:
        self._attribute_builder = builder
        self._refresh_attributes()

    def refresh(self) -> None:
        self._refresh_attributes()

    def _default_attributes(self, media: MediaFile) -> str:
        return theme.original_html(media.attributes())

    def _refresh_attributes(self) -> None:
        media = self.current_file()
        if media is None:
            self.attributes.setHtml(
                theme.placeholder_html("Selecciona un archivo de la lista para ver sus atributos.")
            )
            return
        self.attributes.setHtml(self._attribute_builder(media))

    def _on_selection_changed(self) -> None:
        self._refresh_attributes()
        self.fileSelected.emit(self.current_file())


class ModifierPanel(QFrame):
    """Tabla de modificadores activos con la vista del comando ffmpeg."""

    changed = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("panel")
        self._media_kind = "Video"
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 16)
        layout.setSpacing(10)

        title_label = QLabel("Modificadores")
        title_label.setObjectName("panelTitle")
        layout.addWidget(title_label)

        subtitle_label = QLabel("Paso 2 · añade los ajustes a aplicar")
        subtitle_label.setObjectName("panelSubtitle")
        layout.addWidget(subtitle_label)

        button_row = QHBoxLayout()
        button_row.setSpacing(8)
        self.add_button = QPushButton("＋  Agregar modificador")
        self.add_button.setObjectName("primary")
        self.remove_button = QPushButton("Quitar")
        self.remove_button.clicked.connect(self.remove_selected)
        button_row.addWidget(self.add_button, 1)
        button_row.addWidget(self.remove_button)
        layout.addLayout(button_row)

        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["Modificador", "Valor", "Parámetro ffmpeg"])
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table, 1)

        field_label = QLabel("Comando ffmpeg")
        field_label.setObjectName("fieldLabel")
        layout.addWidget(field_label)

        self.command = QTextEdit()
        self.command.setObjectName("command")
        self.command.setReadOnly(True)
        self.command.setMinimumHeight(90)
        layout.addWidget(self.command)

    # ------------------------------------------------------------- content
    def add_modifier(self, modifier: Modifier) -> None:
        row = self.table.rowCount()
        self.table.insertRow(row)
        name_item = QTableWidgetItem(modifier.name)
        name_item.setData(Qt.ItemDataRole.UserRole, modifier)
        self.table.setItem(row, 0, name_item)
        self.table.setItem(row, 1, QTableWidgetItem(modifier.display_value()))
        self.table.setItem(row, 2, QTableWidgetItem(modifier.fragment(self._media_kind)))
        self.table.selectRow(row)
        self.changed.emit()

    def set_media_kind(self, kind: str) -> None:
        """Redibuja los parámetros según el archivo seleccionado.

        En un archivo de audio no se aplican los filtros de video, así que la
        tabla no debe mostrarlos.
        """

        if kind == self._media_kind:
            return
        self._media_kind = kind
        for row in range(self.table.rowCount()):
            item = self.table.item(row, 0)
            if item is None:
                continue
            modifier = item.data(Qt.ItemDataRole.UserRole)
            if isinstance(modifier, Modifier):
                self.table.setItem(
                    row, 2, QTableWidgetItem(modifier.fragment(kind))
                )

    def remove_selected(self) -> None:
        row = self.table.currentRow()
        if row < 0:
            return
        self.table.removeRow(row)
        self.changed.emit()

    def modifiers(self) -> list[Modifier]:
        result: list[Modifier] = []
        for row in range(self.table.rowCount()):
            item = self.table.item(row, 0)
            if item is None:
                continue
            modifier = item.data(Qt.ItemDataRole.UserRole)
            if isinstance(modifier, Modifier):
                result.append(modifier)
        return result

    def set_command(self, text: str) -> None:
        self.command.setPlainText(text)
