"""Catálogo de modificadores disponibles para la conversión."""

from __future__ import annotations

from .models import ModifierDef

CATALOG: list[ModifierDef] = [
    ModifierDef(
        key="volumen",
        name="Volumen",
        unit="",
        default="1.5",
        attribute="Volumen",
        description="Ajusta el nivel del audio. 1.0 equivale al nivel original, 2.0 lo duplica.",
        audio_filter="volume={value}",
    ),
    ModifierDef(
        key="velocidad",
        name="Velocidad",
        unit="×",
        default="1.25",
        attribute="Duración",
        description=(
            "Acelera o ralentiza la reproducción. 1.0 es la velocidad original. "
            "Puedes aplicarla solo al audio, solo al video o a ambos."
        ),
        audio_filter="atempo={value}",
        video_filter="setpts=PTS/{value}",
    ),
    ModifierDef(
        key="intonacion",
        name="Intonación",
        unit="",
        default="1.2",
        attribute="Tono",
        description="Modifica el tono (pitch) del audio sin alterar su duración.",
        audio_filter="rubberband=pitch={value}",
    ),
    ModifierDef(
        key="tasa_bits_audio",
        name="Tasa de bits (audio)",
        unit="kbps",
        default="192",
        attribute="Tasa de bits",
        description="Fija la tasa de bits de la pista de audio en kilobits por segundo.",
        audio_args="-b:a {value}k",
    ),
    ModifierDef(
        key="tasa_bits_video",
        name="Tasa de bits (video)",
        unit="kbps",
        default="2500",
        attribute="Tasa de bits",
        description="Fija la tasa de bits de la pista de video en kilobits por segundo.",
        video_args="-b:v {value}k",
    ),
    ModifierDef(
        key="resolucion",
        name="Resolución",
        unit="",
        default="1280:720",
        attribute="Resolución",
        description="Reescala el video. Se indica como ancho:alto, por ejemplo 1280:720.",
        video_filter="scale={value}",
    ),
    ModifierDef(
        key="tasa_fotogramas",
        name="Tasa de fotogramas",
        unit="fps",
        default="30",
        attribute="Tasa de fotogramas",
        description="Cambia los fotogramas por segundo del video resultante.",
        video_args="-r {value}",
    ),
    ModifierDef(
        key="codec_video",
        name="Códec de video",
        unit="",
        default="libx264",
        attribute="Códec",
        description="Selecciona el códec con el que se codificará la pista de video.",
        video_args="-c:v {value}",
    ),
    ModifierDef(
        key="codec_audio",
        name="Códec de audio",
        unit="",
        default="aac",
        attribute="Códec",
        description="Selecciona el códec con el que se codificará la pista de audio.",
        audio_args="-c:a {value}",
    ),
]


def find(key: str) -> ModifierDef | None:
    for definition in CATALOG:
        if definition.key == key:
            return definition
    return None
