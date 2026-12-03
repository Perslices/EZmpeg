"""Modelos de datos de la aplicación EZmpeg."""

from __future__ import annotations

from dataclasses import dataclass

AUDIO = "audio"
VIDEO = "video"
BOTH = "both"

TARGET_LABELS = {
    AUDIO: "Solo audio",
    VIDEO: "Solo video",
    BOTH: "Audio y video",
}


@dataclass
class MediaFile:
    """Un archivo multimedia cargado en la aplicación."""

    name: str
    kind: str
    path: str = ""
    duration: str = "—"
    duration_seconds: float = 0.0
    bitrate: str = "—"
    framerate: str = "—"
    resolution: str = "—"
    codec: str = "—"
    size: str = "—"
    channels: str = "—"
    sample_rate: str = "—"

    def attributes(self) -> list[tuple[str, str]]:
        return [
            ("Nombre", self.name),
            ("Tipo", self.kind),
            ("Duración", self.duration),
            ("Tasa de bits", self.bitrate),
            ("Tasa de fotogramas", self.framerate),
            ("Resolución", self.resolution),
            ("Códec", self.codec),
            ("Tamaño", self.size),
            ("Canales", self.channels),
            ("Frecuencia de muestreo", self.sample_rate),
        ]


@dataclass
class Modifier:
    """Un modificador activo que se aplicará al archivo de salida."""

    key: str
    name: str
    value: str
    target: str = AUDIO
    unit: str = ""
    attribute: str = ""
    description: str = ""
    audio_filter: str = ""
    video_filter: str = ""
    audio_args: str = ""
    video_args: str = ""

    @property
    def applies_to(self) -> str:
        return TARGET_LABELS.get(self.target, self.target)

    def uses_audio(self) -> bool:
        return self.target in (AUDIO, BOTH) and bool(
            self.audio_filter or self.audio_args
        )

    def uses_video(self) -> bool:
        return self.target in (VIDEO, BOTH) and bool(
            self.video_filter or self.video_args
        )

    def display_value(self) -> str:
        if not self.value:
            return "—"
        if self.unit == "×":
            return f"{self.value}×"
        if self.unit:
            return f"{self.value} {self.unit}"
        return self.value

    def fragment(self, media_kind: str | None = None) -> str:
        """Representación legible de los parámetros que genera el modificador.

        ``media_kind`` permite omitir la pista de video cuando el archivo no la
        tiene, de modo que la tabla muestre solo lo que se aplicará de verdad.
        """

        skip_video = media_kind is not None and media_kind != "Video"
        parts: list[str] = []
        if self.uses_audio():
            if self.audio_filter:
                parts.append(f"-af {self.audio_filter}")
            if self.audio_args:
                parts.append(self.audio_args)
        if self.uses_video() and not skip_video:
            if self.video_filter:
                parts.append(f"-vf {self.video_filter}")
            if self.video_args:
                parts.append(self.video_args)
        return "   ".join(parts)


@dataclass(frozen=True)
class ModifierDef:
    """Definición de un modificador disponible en el catálogo."""

    key: str
    name: str
    unit: str
    default: str
    attribute: str
    description: str
    audio_filter: str = ""
    video_filter: str = ""
    audio_args: str = ""
    video_args: str = ""

    @property
    def targets(self) -> tuple[str, ...]:
        has_audio = bool(self.audio_filter or self.audio_args)
        has_video = bool(self.video_filter or self.video_args)
        if has_audio and has_video:
            return (AUDIO, VIDEO, BOTH)
        return (VIDEO,) if has_video else (AUDIO,)

    @property
    def default_target(self) -> str:
        targets = self.targets
        return BOTH if len(targets) > 1 else targets[0]

    @property
    def applies_to(self) -> str:
        return TARGET_LABELS[self.default_target]

    def default_for(self, target: str | None) -> str:
        return self.default

    def preview_fragment(self, value: str, target: str | None = None) -> str:
        target = target or self.default_target
        parts: list[str] = []
        if target in (AUDIO, BOTH):
            if self.audio_filter:
                parts.append(f"-af {self.audio_filter.format(value=value)}")
            if self.audio_args:
                parts.append(self.audio_args.format(value=value))
        if target in (VIDEO, BOTH):
            if self.video_filter:
                parts.append(f"-vf {self.video_filter.format(value=value)}")
            if self.video_args:
                parts.append(self.video_args.format(value=value))
        return "   ".join(parts)

    def build(self, value: str | None = None, target: str | None = None) -> Modifier:
        target = target or self.default_target
        resolved = self.default_for(target) if value is None else value
        use_audio = target in (AUDIO, BOTH)
        use_video = target in (VIDEO, BOTH)
        return Modifier(
            key=self.key,
            name=self.name,
            value=resolved,
            target=target,
            unit=self.unit,
            attribute=self.attribute,
            description=self.description,
            audio_filter=(
                self.audio_filter.format(value=resolved)
                if use_audio and self.audio_filter
                else ""
            ),
            video_filter=(
                self.video_filter.format(value=resolved)
                if use_video and self.video_filter
                else ""
            ),
            audio_args=(
                self.audio_args.format(value=resolved)
                if use_audio and self.audio_args
                else ""
            ),
            video_args=(
                self.video_args.format(value=resolved)
                if use_video and self.video_args
                else ""
            ),
        )


def preview_attributes(
    media: MediaFile, modifiers: list[Modifier]
) -> list[tuple[str, str, str | None]]:
    """Atributos del archivo con los modificadores ya aplicados.

    Devuelve tuplas ``(nombre, valor_original, valor_modificado)`` donde el
    tercer elemento es ``None`` cuando el modificador no afecta al atributo.
    """

    changes: dict[str, str] = {}
    for modifier in modifiers:
        if modifier.attribute:
            changes[modifier.attribute] = modifier.display_value()

    rows: list[tuple[str, str, str | None]] = []
    for name, value in media.attributes():
        rows.append((name, value, changes.pop(name, None)))
    for name, value in changes.items():
        rows.append((name, "—", value))
    return rows
