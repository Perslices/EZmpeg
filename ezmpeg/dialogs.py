"""Diálogo para elegir y configurar un modificador del catálogo."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from .catalog import CATALOG
from .models import TARGET_LABELS, VIDEO, Modifier, ModifierDef


class ModifierDialog(QDialog):
    """Ventana con la lista de modificadores disponibles."""

    def __init__(
        self,
        parent: QWidget | None = None,
        media_kind: str | None = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Agregar modificador")
        self.setModal(True)
        self.resize(700, 460)
        self._definition: ModifierDef | None = None
        self._modifier: Modifier | None = None
        self._media_kind = media_kind

        self._build_ui()
        if self.list.count():
            self.list.setCurrentRow(0)

    # ------------------------------------------------------------------ UI
    def _build_ui(self) -> None:
        root = QHBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(16)

        self.list = QListWidget()
        self.list.setFixedWidth(250)
        for definition in CATALOG:
            item = QListWidgetItem(f"{definition.name}   ·   {definition.applies_to}")
            item.setData(Qt.ItemDataRole.UserRole, definition)
            self.list.addItem(item)
        self.list.currentItemChanged.connect(self._on_selection_changed)
        root.addWidget(self.list)

        root.addWidget(self._build_details(), 1)

    def _build_details(self) -> QWidget:
        details = QVBoxLayout()
        details.setSpacing(6)

        self.name_label = QLabel()
        self.name_label.setObjectName("panelTitle")
        details.addWidget(self.name_label)

        self.badge = QLabel()
        self.badge.setObjectName("badge")
        badge_row = QHBoxLayout()
        badge_row.addWidget(self.badge)
        badge_row.addStretch()
        details.addLayout(badge_row)

        self.description = QLabel()
        self.description.setObjectName("hint")
        self.description.setWordWrap(True)
        details.addWidget(self.description)

        details.addSpacing(10)

        self.target_label = QLabel("Aplicar a")
        self.target_label.setObjectName("fieldLabel")
        details.addWidget(self.target_label)

        self.target_combo = QComboBox()
        self.target_combo.currentIndexChanged.connect(self._on_target_changed)
        details.addWidget(self.target_combo)

        details.addSpacing(6)

        flag_label = QLabel("Parámetro ffmpeg")
        flag_label.setObjectName("fieldLabel")
        details.addWidget(flag_label)

        self.flag_preview = QLabel()
        self.flag_preview.setObjectName("command")
        details.addWidget(self.flag_preview)

        details.addSpacing(6)

        value_label = QLabel("Valor")
        value_label.setObjectName("fieldLabel")
        details.addWidget(value_label)

        value_row = QHBoxLayout()
        value_row.setSpacing(8)
        self.value_input = QLineEdit()
        self.value_input.setPlaceholderText("Escribe el valor…")
        self.value_input.textChanged.connect(self._update_flag_preview)
        self.unit_label = QLabel()
        self.unit_label.setObjectName("unit")
        value_row.addWidget(self.value_input, 1)
        value_row.addWidget(self.unit_label)
        details.addLayout(value_row)

        details.addStretch()

        buttons = QHBoxLayout()
        buttons.addStretch()
        self.cancel_button = QPushButton("Cancelar")
        self.cancel_button.clicked.connect(self.reject)
        self.add_button = QPushButton("Agregar modificador")
        self.add_button.setObjectName("primary")
        self.add_button.setDefault(True)
        self.add_button.clicked.connect(self._accept)
        buttons.addWidget(self.cancel_button)
        buttons.addWidget(self.add_button)
        details.addLayout(buttons)

        container = QWidget()
        container.setLayout(details)
        return container

    # -------------------------------------------------------------- events
    def _on_selection_changed(self, current: QListWidgetItem | None, _previous=None) -> None:
        if current is None:
            self._definition = None
            return
        definition: ModifierDef = current.data(Qt.ItemDataRole.UserRole)
        self._definition = definition
        self.name_label.setText(definition.name)
        self.description.setText(definition.description)
        self.unit_label.setText(
            f"({definition.unit})"
            if definition.unit and definition.unit != "×"
            else definition.unit
        )

        targets = definition.targets
        if self._media_kind is not None and self._media_kind != "Video":
            available = tuple(t for t in targets if t != VIDEO)
            if available:
                targets = available
        self.target_combo.blockSignals(True)
        self.target_combo.clear()
        for target in targets:
            self.target_combo.addItem(TARGET_LABELS[target], target)
        self.target_combo.setCurrentIndex(
            self.target_combo.findData(definition.default_target)
        )
        self.target_combo.blockSignals(False)

        multiple = len(targets) > 1
        self.target_label.setVisible(multiple)
        self.target_combo.setVisible(multiple)

        target = self.target_combo.currentData()
        self.badge.setText(TARGET_LABELS.get(target, definition.applies_to))
        self.value_input.blockSignals(True)
        self.value_input.setText(definition.default_for(target))
        self.value_input.blockSignals(False)
        self._update_flag_preview()

    def _on_target_changed(self) -> None:
        if self._definition is None:
            return
        target = self.target_combo.currentData()
        self.badge.setText(TARGET_LABELS.get(target, ""))
        if not self.value_input.text().strip():
            self.value_input.setText(self._definition.default_for(target))
        self._update_flag_preview()

    def _current_target(self) -> str | None:
        return self.target_combo.currentData()

    def _update_flag_preview(self) -> None:
        if self._definition is None:
            self.flag_preview.setText("")
            return
        target = self._current_target()
        value = self.value_input.text().strip() or self._definition.default_for(target)
        self.flag_preview.setText(self._definition.preview_fragment(value, target))

    def _accept(self) -> None:
        if self._definition is None:
            return
        target = self._current_target()
        value = self.value_input.text().strip() or self._definition.default_for(target)
        self._modifier = self._definition.build(value, target)
        self.accept()

    # --------------------------------------------------------------- result
    def modifier(self) -> Modifier | None:
        return self._modifier
