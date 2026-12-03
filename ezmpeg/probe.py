"""Lectura de metadatos multimedia mediante ``ffprobe``."""

from __future__ import annotations

import json
import os
import subprocess
from fractions import Fraction

from .binaries import resolve
from .models import MediaFile

_CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
_CHANNEL_NAMES = {1: "mono", 2: "estéreo"}
_EMPTY = {"", "N/A", "n/a", "unknown", "None"}


class ProbeError(RuntimeError):
    """Error al leer los metadatos de un archivo."""


def ffprobe_available() -> bool:
    return resolve("ffprobe") is not None


def probe(path: str) -> MediaFile:
    """Lee los atributos de ``path`` invocando ``ffprobe``.

    Lanza :class:`ProbeError` si ffprobe no está disponible o si el archivo no
    puede analizarse.
    """

    executable = resolve("ffprobe")
    if executable is None:
        raise ProbeError(
            "No se encontró ffprobe. Coloca ffprobe.exe en vendor/ffmpeg o "
            "instala ffmpeg y asegúrate de que esté en el PATH."
        )

    command = [
        executable,
        "-v",
        "error",
        "-print_format",
        "json",
        "-show_format",
        "-show_streams",
        str(path),
    ]
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            creationflags=_CREATE_NO_WINDOW,
        )
    except OSError as exc:  # ffprobe no ejecutable
        raise ProbeError(f"No se pudo ejecutar ffprobe: {exc}") from exc

    if result.returncode != 0:
        detail = (result.stderr or "").strip().splitlines()
        message = detail[-1] if detail else "ffprobe no pudo leer el archivo."
        raise ProbeError(message)

    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise ProbeError("ffprobe devolvió una respuesta ilegible.") from exc

    return _to_media_file(path, data)


# ------------------------------------------------------------------ parsing
def _is_cover_art(stream: dict) -> bool:
    """Las portadas incrustadas (ID3, M4A…) llegan como streams de video."""

    disposition = stream.get("disposition") or {}
    if disposition.get("attached_pic"):
        return True
    tags = stream.get("tags") or {}
    return str(tags.get("title", "")).strip().lower() == "cover"


def _is_real_video(stream: dict) -> bool:
    return (
        stream.get("codec_type") == "video"
        and not _is_cover_art(stream)
        and bool(stream.get("codec_name"))
    )


def _to_media_file(path: str, data: dict) -> MediaFile:
    streams = data.get("streams") or []
    container = data.get("format") or {}

    video = next((s for s in streams if _is_real_video(s)), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)

    if video is not None:
        kind = "Video"
    elif audio is not None:
        kind = "Audio"
    else:
        kind = "Desconocido"

    primary = video if video is not None else audio

    duration = _first_value(
        container.get("duration"),
        video.get("duration") if video else None,
        audio.get("duration") if audio else None,
    )
    bitrate = _first_value(
        container.get("bit_rate"),
        video.get("bit_rate") if video else None,
        audio.get("bit_rate") if audio else None,
    )

    framerate = None
    resolution = "—"
    if video is not None:
        framerate = _first_value(video.get("avg_frame_rate"), video.get("r_frame_rate"))
        width, height = video.get("width"), video.get("height")
        if width and height:
            resolution = f"{width}x{height}"

    codec = "—"
    if primary is not None:
        codec = primary.get("codec_name") or "—"

    channels = "—"
    sample_rate = "—"
    if audio is not None:
        channels = _format_channels(audio.get("channels"))
        sample_rate = _format_sample_rate(audio.get("sample_rate"))

    return MediaFile(
        name=os.path.basename(path),
        kind=kind,
        path=path,
        duration=_format_duration(duration),
        duration_seconds=_to_float(duration) or 0.0,
        bitrate=_format_bitrate(bitrate),
        framerate=_format_framerate(framerate),
        resolution=resolution,
        codec=codec,
        size=_format_size(container.get("size")),
        channels=channels,
        sample_rate=sample_rate,
    )


def _first_value(*candidates):
    for candidate in candidates:
        if candidate is None:
            continue
        if isinstance(candidate, str) and candidate.strip() in _EMPTY:
            continue
        return candidate
    return None


def _to_float(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _grouped(number: int) -> str:
    return f"{number:,}".replace(",", " ")


def _spanish_decimal(text: str) -> str:
    return text.replace(".", ",")


def _format_duration(raw) -> str:
    total = _to_float(raw)
    if total is None or total < 0:
        return "—"
    milliseconds = int(round(total * 1000))
    hours, remainder = divmod(milliseconds, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    seconds, millis = divmod(remainder, 1000)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}.{millis:03d}"


def _format_bitrate(raw) -> str:
    bits = _to_float(raw)
    if bits is None or bits <= 0:
        return "—"
    return f"{_grouped(int(round(bits / 1000)))} kbps"


def _format_framerate(raw) -> str:
    if raw is None:
        return "—"
    try:
        value = float(Fraction(str(raw)))
    except (ValueError, ZeroDivisionError):
        return "—"
    if value <= 0:
        return "—"
    if abs(value - round(value)) < 0.005:
        return f"{int(round(value))} fps"
    return f"{_spanish_decimal(f'{value:.2f}')} fps"


def _format_size(raw) -> str:
    size = _to_float(raw)
    if size is None or size < 0:
        return "—"
    units = ["B", "KB", "MB", "GB", "TB"]
    index = 0
    while size >= 1024 and index < len(units) - 1:
        size /= 1024
        index += 1
    if index == 0:
        return f"{int(size)} B"
    if size < 10:
        text = f"{size:.2f}"
    elif size < 100:
        text = f"{size:.1f}"
    else:
        text = f"{size:.0f}"
    return f"{_spanish_decimal(text)} {units[index]}"


def _format_channels(raw) -> str:
    count = _to_float(raw)
    if count is None or count <= 0:
        return "—"
    count = int(count)
    label = _CHANNEL_NAMES.get(count)
    return f"{count} ({label})" if label else f"{count} canales"


def _format_sample_rate(raw) -> str:
    rate = _to_float(raw)
    if rate is None or rate <= 0:
        return "—"
    return f"{_grouped(int(rate))} Hz"
