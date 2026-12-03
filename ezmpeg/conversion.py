"""Construcción del comando de ffmpeg para convertir un archivo."""

from __future__ import annotations

import os
import shlex

from .models import MediaFile, Modifier

PROGRESS_ARGUMENTS = ["-nostats", "-stats_period", "0.2", "-progress", "pipe:1"]


def output_suffix(media: MediaFile) -> str:
    return ".mp4" if media.kind == "Video" else ".mp3"


def suggested_output_name(media: MediaFile) -> str:
    stem = os.path.splitext(media.name)[0] or "salida"
    return f"salida_{stem}{output_suffix(media)}"


def _uses(modifier: Modifier, media: MediaFile | None, chain: str) -> bool:
    """Indica si el modificador debe aplicarse a ``chain`` en este archivo.

    Un audio no tiene pista de video: aplicar ``-vf`` haría fallar a ffmpeg, así
    que esa parte se omite aunque el modificador apunte a ambos.
    """

    if chain == "video":
        if media is not None and media.kind != "Video":
            return False
        return modifier.uses_video()
    return modifier.uses_audio()


def modifier_arguments(
    modifiers: list[Modifier], media: MediaFile | None = None
) -> list[str]:
    """Traduce los modificadores a argumentos de ffmpeg.

    Los filtros de cada pista se agrupan en una sola cadena (``-af``/``-vf``):
    repetir la opción haría que ffmpeg descartara las anteriores y solo aplicara
    la última. Un modificador con destino ``both`` aporta a las dos cadenas.
    """

    audio_filters: list[str] = []
    video_filters: list[str] = []
    arguments: list[str] = []

    for modifier in modifiers:
        if _uses(modifier, media, "audio"):
            if modifier.audio_filter:
                audio_filters.append(modifier.audio_filter)
            if modifier.audio_args:
                arguments.extend(shlex.split(modifier.audio_args))
        if _uses(modifier, media, "video"):
            if modifier.video_filter:
                video_filters.append(modifier.video_filter)
            if modifier.video_args:
                arguments.extend(shlex.split(modifier.video_args))

    result: list[str] = []
    if audio_filters:
        result.extend(["-af", ",".join(audio_filters)])
    if video_filters:
        result.extend(["-vf", ",".join(video_filters)])
    result.extend(arguments)
    return result


def speed_factor(modifiers: list[Modifier]) -> float:
    """Factor de velocidad total aplicado por los modificadores."""

    factor = 1.0
    for modifier in modifiers:
        if modifier.key != "velocidad":
            continue
        if not (modifier.uses_audio() or modifier.uses_video()):
            continue
        try:
            value = float(modifier.value.replace(",", "."))
        except ValueError:
            continue
        if value > 0:
            factor *= value
    return factor


def estimated_duration(media: MediaFile, modifiers: list[Modifier]) -> float:
    """Duración aproximada del archivo de salida, en segundos.

    La velocidad cambia la duración, así que el progreso debe medirse contra el
    resultado esperado y no contra la duración del archivo original.
    """

    if media.duration_seconds <= 0:
        return 0.0
    return media.duration_seconds / speed_factor(modifiers)


def _quote(argument: str) -> str:
    return f'"{argument}"' if " " in argument else argument


def build_arguments(media: MediaFile, modifiers: list[Modifier], output_path: str) -> list[str]:
    arguments = ["-hide_banner", *PROGRESS_ARGUMENTS, "-y", "-i", media.path or media.name]
    arguments.extend(modifier_arguments(modifiers, media))
    arguments.append(output_path)
    return arguments


def build_preview(media: MediaFile, modifiers: list[Modifier]) -> str:
    parts = ["ffmpeg", "-i", f'"{media.path or media.name}"']
    parts.extend(_quote(argument) for argument in modifier_arguments(modifiers, media))
    parts.append(f'"{suggested_output_name(media)}"')
    return " ".join(parts)
