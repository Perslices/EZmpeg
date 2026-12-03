"""Ventana principal de EZmpeg."""

from __future__ import annotations

import os

from PySide6.QtCore import QProcess, Qt
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QProgressDialog,
    QPushButton,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from . import theme
from .binaries import resolve
from .conversion import (
    build_arguments,
    build_preview,
    estimated_duration,
    suggested_output_name,
)
from .dialogs import ModifierDialog
from .models import MediaFile, preview_attributes
from .panels import FilePanel, ModifierPanel
from .probe import ProbeError, probe

MEDIA_FILTER = (
    "Archivos multimedia (*.mp4 *.mov *.mkv *.avi *.webm *.m4v "
    "*.mp3 *.wav *.aac *.flac *.ogg *.m4a *.opus *.wma);;Todos los archivos (*.*)"
)


def _format_clock(seconds: float) -> str:
    total = int(round(max(0.0, seconds)))
    minutes, secs = divmod(total, 60)
    hours, minutes = divmod(minutes, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("EZmpeg · Editor de conversión multimedia")
        self.resize(1360, 800)
        self.files: list[MediaFile] = []
        self._process: QProcess | None = None
        self._progress: QProgressDialog | None = None
        self._stderr = ""
        self._stdout_buffer = ""
        self._output_path = ""
        self._expected_duration = 0.0
        self._cancelled = False

        self._build_ui()
        self._connect_signals()
        self._refresh_command()

    # ------------------------------------------------------------------ UI
    def _build_ui(self) -> None:
        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)

        layout = QVBoxLayout(root)
        layout.setContentsMargins(18, 16, 18, 18)
        layout.setSpacing(14)

        layout.addWidget(self._build_header())

        self.source_panel = FilePanel("Archivos de origen", "Paso 1 · selecciona un archivo")
        self.modifier_panel = ModifierPanel()
        self.preview_panel = FilePanel("Vista previa de salida", "Paso 3 · resultado con los modificadores")
        self.preview_panel.set_attribute_builder(self._preview_attributes)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(self.source_panel)
        splitter.addWidget(self.modifier_panel)
        splitter.addWidget(self.preview_panel)
        splitter.setSizes([430, 500, 430])
        splitter.setChildrenCollapsible(False)
        layout.addWidget(splitter, 1)

    def _build_header(self) -> QWidget:
        header = QWidget()
        row = QHBoxLayout(header)
        row.setContentsMargins(4, 0, 4, 0)
        row.setSpacing(12)

        titles = QVBoxLayout()
        titles.setSpacing(0)
        title = QLabel("EZmpeg")
        title.setObjectName("appTitle")
        subtitle = QLabel("Prepara conversiones de video y audio con ffmpeg")
        subtitle.setObjectName("appSubtitle")
        titles.addWidget(title)
        titles.addWidget(subtitle)
        row.addLayout(titles)
        row.addStretch()

        self.add_files_button = QPushButton("Agregar archivos")
        self.add_files_button.setObjectName("primary")
        self.start_button = QPushButton("Iniciar conversión")
        self.start_button.setObjectName("success")
        row.addWidget(self.add_files_button)
        row.addWidget(self.start_button)
        return header

    def _connect_signals(self) -> None:
        self.add_files_button.clicked.connect(self._choose_files)
        self.start_button.clicked.connect(self._start_conversion)
        self.modifier_panel.add_button.clicked.connect(self._open_modifier_dialog)
        self.modifier_panel.changed.connect(self._on_modifiers_changed)
        self.source_panel.fileSelected.connect(self._on_source_changed)

    # ---------------------------------------------------------------- tema
    def apply_scheme(self, scheme: str) -> None:
        """Reaplica el estilo y vuelve a dibujar el HTML con la nueva paleta."""

        app = QApplication.instance()
        if app is None:
            return
        theme.apply(app, scheme)
        self.source_panel.refresh()
        self.preview_panel.refresh()

    # --------------------------------------------------------------- datos
    def _choose_files(self) -> None:
        paths, _ = QFileDialog.getOpenFileNames(
            self, "Selecciona archivos multimedia", "", MEDIA_FILTER
        )
        if not paths:
            return

        failures: list[tuple[str, str]] = []
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            for path in paths:
                try:
                    media = probe(path)
                except ProbeError as exc:
                    failures.append((os.path.basename(path), str(exc)))
                    continue
                self.files.append(media)
                self.source_panel.add_file(media)
                self.preview_panel.add_file(media)
        finally:
            QApplication.restoreOverrideCursor()

        self._refresh_command()
        if failures:
            self._report_failures(failures)

    def _report_failures(self, failures: list[tuple[str, str]]) -> None:
        details = "\n".join(f"• {name}: {message}" for name, message in failures)
        QMessageBox.warning(
            self,
            "No se pudieron leer algunos archivos",
            "Estos archivos no se agregaron porque no se pudieron analizar:\n\n" + details,
        )

    # ------------------------------------------------------------ acciones
    def _open_modifier_dialog(self) -> None:
        media = self.source_panel.current_file()
        dialog = ModifierDialog(self, media_kind=media.kind if media else None)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            modifier = dialog.modifier()
            if modifier is not None:
                self.modifier_panel.add_modifier(modifier)

    def _start_conversion(self) -> None:
        media = self.source_panel.current_file()
        if media is None:
            QMessageBox.information(
                self,
                "Iniciar conversión",
                "Primero agrega un archivo y selecciónalo en la tabla.",
            )
            return

        executable = resolve("ffmpeg")
        if executable is None:
            QMessageBox.critical(
                self,
                "ffmpeg no encontrado",
                "No se encontró ffmpeg. Coloca ffmpeg.exe en vendor/ffmpeg o "
                "instálalo en el PATH.",
            )
            return

        suggested = os.path.join(
            os.path.dirname(media.path) if media.path else "",
            suggested_output_name(media),
        )
        output_path, _ = QFileDialog.getSaveFileName(
            self, "Guardar archivo convertido", suggested, self._output_filter(media)
        )
        if not output_path:
            return

        arguments = build_arguments(media, self.modifier_panel.modifiers(), output_path)
        expected = estimated_duration(media, self.modifier_panel.modifiers())
        self._run_process(executable, arguments, output_path, expected)

    @staticmethod
    def _output_filter(media: MediaFile) -> str:
        if media.kind == "Video":
            return "Video MP4 (*.mp4);;Matroska (*.mkv);;Todos los archivos (*.*)"
        return "Audio MP3 (*.mp3);;Audio M4A (*.m4a);;Todos los archivos (*.*)"

    def _run_process(
        self,
        executable: str,
        arguments: list[str],
        output_path: str,
        expected_duration: float = 0.0,
    ) -> None:
        self._stderr = ""
        self._stdout_buffer = ""
        self._output_path = output_path
        self._expected_duration = expected_duration
        self._cancelled = False

        self._process = QProcess(self)
        self._process.setProgram(executable)
        self._process.setArguments(arguments)
        self._process.readyReadStandardError.connect(self._read_stderr)
        self._process.readyReadStandardOutput.connect(self._read_progress)
        self._process.finished.connect(self._on_process_finished)
        self._process.errorOccurred.connect(self._on_process_error)

        known_duration = expected_duration > 0
        self._progress = QProgressDialog(
            "Convirtiendo el archivo…",
            "Cancelar",
            0,
            100 if known_duration else 0,
            self,
        )
        self._progress.setWindowTitle("Conversión en curso")
        self._progress.setWindowModality(Qt.WindowModality.WindowModal)
        self._progress.setMinimumDuration(0)
        self._progress.setAutoClose(False)
        self._progress.setAutoReset(False)
        self._progress.canceled.connect(self._cancel_process)
        if known_duration:
            self._progress.setValue(0)
            self._progress.setLabelText(
                f"Convirtiendo el archivo… 0 %\n00:00 de {_format_clock(expected_duration)}"
            )
        self._progress.show()

        self.start_button.setEnabled(False)
        self._process.start()

    def _read_stderr(self) -> None:
        if self._process is not None:
            self._stderr += bytes(self._process.readAllStandardError()).decode(
                "utf-8", "replace"
            )

    def _read_progress(self) -> None:
        if self._process is None:
            return
        chunk = bytes(self._process.readAllStandardOutput()).decode("utf-8", "replace")
        self._stdout_buffer += chunk
        while "\n" in self._stdout_buffer:
            line, self._stdout_buffer = self._stdout_buffer.split("\n", 1)
            self._handle_progress_line(line.strip())

    def _handle_progress_line(self, line: str) -> None:
        if not line or "=" not in line:
            return
        key, _, value = line.partition("=")
        if key in ("out_time_us", "out_time_ms"):
            try:
                seconds = int(value) / 1_000_000
            except ValueError:
                return
            self._update_progress(seconds)
        elif key == "progress" and value.strip() == "end":
            self._update_progress(self._expected_duration, force_complete=True)

    def _update_progress(self, seconds: float, force_complete: bool = False) -> None:
        if self._progress is None or self._expected_duration <= 0:
            return
        percent = 100 if force_complete else int(
            min(100.0, max(0.0, seconds / self._expected_duration * 100))
        )
        self._progress.setValue(percent)
        shown = min(seconds, self._expected_duration)
        self._progress.setLabelText(
            f"Convirtiendo el archivo… {percent} %\n"
            f"{_format_clock(shown)} de {_format_clock(self._expected_duration)}"
        )

    def _cancel_process(self) -> None:
        if self._process is None:
            return
        self._cancelled = True
        self._process.kill()

    def _on_process_finished(self, exit_code: int, exit_status: QProcess.ExitStatus) -> None:
        self._read_stderr()
        succeeded = (
            exit_status == QProcess.ExitStatus.NormalExit and exit_code == 0
        )
        cancelled = self._cancelled
        self._finish_process()

        if cancelled:
            return
        if succeeded:
            QMessageBox.information(
                self,
                "Conversión terminada",
                f"Archivo generado:\n{self._output_path}",
            )
            return

        detail = self._stderr.strip()
        lines = detail.splitlines()[-8:]
        QMessageBox.warning(
            self,
            "No se pudo convertir",
            "\n".join(lines) if lines else "ffmpeg terminó con un error.",
        )

    def _on_process_error(self, _error: QProcess.ProcessError) -> None:
        message = self._process.errorString() if self._process else "Error desconocido."
        self._finish_process()
        QMessageBox.critical(self, "No se pudo ejecutar ffmpeg", message)

    def _finish_process(self) -> None:
        if self._progress is not None:
            self._progress.close()
            self._progress = None
        if self._process is not None:
            self._process.deleteLater()
            self._process = None
        self.start_button.setEnabled(True)

    # ------------------------------------------------------------- refresco
    def _on_source_changed(self, media: MediaFile | None) -> None:
        if media is not None:
            self.modifier_panel.set_media_kind(media.kind)
        self._refresh_command()

    def _on_modifiers_changed(self) -> None:
        self._refresh_command()
        self.preview_panel.refresh()

    def _preview_attributes(self, media: MediaFile) -> str:
        rows = preview_attributes(media, self.modifier_panel.modifiers())
        return theme.modified_html(rows)

    def _refresh_command(self) -> None:
        media = self.source_panel.current_file()
        if media is None and self.files:
            media = self.files[0]
        if media is None:
            self.modifier_panel.set_command('ffmpeg -i "<archivo>" … "salida.mp4"')
            return

        self.modifier_panel.set_command(
            build_preview(media, self.modifier_panel.modifiers())
        )
