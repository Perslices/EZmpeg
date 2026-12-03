# EZmpeg

Aplicación de escritorio en Python (PySide6/Qt) para preparar conversiones de
video y audio con **ffmpeg**. Permite agregar archivos —de los que se leen sus
metadatos reales con `ffprobe`—, combinarlos con modificadores, ver una vista
previa del resultado y ejecutar la conversión con progreso en tiempo real.

> **Descarga rápida:** el ejecutable ya compilado está en la sección
> [**Releases**](../../releases). No necesita instalar Python ni ffmpeg.

---

## Requisitos

### Para usar el ejecutable de Release

Nada. Descarga el `.zip` del release, descomprímelo y ejecuta `EZmpeg.exe`.
Windows 10/11 de 64 bits.

### Para ejecutar el código fuente

| Requisito | Versión | Notas |
| --- | --- | --- |
| **Python** | 3.10 o superior | Probado con 3.14 |
| **PySide6** | 6.6 o superior | Se instala desde `requirements.txt` |
| **ffmpeg / ffprobe** | 6.0 o superior | **No están en el repositorio**, ver abajo |

Los binarios de ffmpeg **no se versionan en este repositorio** porque cada uno
supera el límite de 100 MB por archivo de GitHub. Hay tres formas de
conseguirlos, en orden de preferencia.

---

## Obtener los binarios de ffmpeg (build desde cero)

### Opción A — Script automático (recomendado)

Descarga la versión fijada en `tools/ffmpeg-manifest.json`, **verifica su
SHA-256** y la coloca en el lugar correcto:

```powershell
powershell -ExecutionPolicy Bypass -File tools/fetch_ffmpeg.ps1
```

Al terminar tendrás:

```
vendor/ffmpeg/ffmpeg.exe
vendor/ffmpeg/ffprobe.exe
vendor/ffmpeg/LICENSE.txt
```

El manifiesto fija la versión (`9.0.2`, build `essentials_build` de
[gyan.dev](https://www.gyan.dev/ffmpeg/builds/)) y su hash, así que todos
compilan exactamente lo mismo. Si el hash no coincide, el script aborta.

### Opción B — Descarga manual

1. Entra en <https://www.gyan.dev/ffmpeg/builds/>.
2. Descarga **`ffmpeg-release-essentials.zip`** (o la versión que prefieras).
3. Descomprime y copia **solo** estos archivos:

```
ffmpeg-<version>-essentials_build/
└── bin/
    ├── ffmpeg.exe    →  vendor/ffmpeg/ffmpeg.exe
    └── ffprobe.exe   →  vendor/ffmpeg/ffprobe.exe
```

> **Importante:** deben quedar directamente dentro de `vendor/ffmpeg/`, no en
> una subcarpeta. `ezmpeg/binaries.py` busca exactamente esa ruta.

También sirven los builds de
[BtbN/FFmpeg-Builds](https://github.com/BtbN/FFmpeg-Builds/releases), que
publican assets versionados junto a su archivo `.sha256`.

### Opción C — Usar el ffmpeg del sistema

Si ya lo tienes instalado y en el `PATH`, no necesitas nada en `vendor/`:

```powershell
winget install Gyan.FFmpeg
# o
scoop install ffmpeg
```

`binaries.py` busca primero `vendor/ffmpeg/` y, si no lo encuentra, recurre al
`PATH`.

**Requisitos del build de ffmpeg:** necesita `libx264`, `libmp3lame`, `aac` y el
filtro `rubberband` (usado por el modificador *Intonación*). El build
`essentials` de gyan.dev los incluye todos. Un ffmpeg antiguo de una
distribución Linux (4.x de Ubuntu 20.04) **no sirve**: falla en `-stats_period`
y probablemente no incluya `rubberband`.

---

## Instalación y ejecución

```powershell
# 1. Dependencias de Python
python -m pip install -r requirements.txt

# 2. Binarios de ffmpeg
powershell -ExecutionPolicy Bypass -File tools/fetch_ffmpeg.ps1

# 3. Ejecutar
python main.py
```

---

## Uso

### 1. Agregar archivos

Pulsa **Agregar archivos** y selecciona uno o varios archivos multimedia. Cada
uno se analiza con `ffprobe` y se agrega a las tablas de origen y de vista
previa. Los archivos ilegibles se omiten y se indica cuál falló y por qué.

Formatos del selector: `mp4, mov, mkv, avi, webm, m4v, mp3, wav, aac, flac, ogg,
m4a, opus, wma` (o cualquiera con *Todos los archivos*, si ffmpeg puede leerlo).

### 2. Seleccionar un archivo

Haz clic en una fila de la tabla **Archivos de origen**. Debajo aparecen sus
atributos reales: duración, tasa de bits, tasa de fotogramas, resolución, códec,
tamaño, canales y frecuencia de muestreo.

### 3. Agregar modificadores

Pulsa **Agregar modificador** y elige uno de la lista:

| Modificador | Aplica a | Efecto |
| --- | --- | --- |
| Volumen | Audio | `volume=` — 1.0 es el nivel original |
| Velocidad | Audio y video | `atempo=` y/o `setpts=PTS/…` |
| Intonación | Audio | `rubberband=pitch=` — cambia el tono sin alterar la duración |
| Tasa de bits (audio) | Audio | `-b:a` |
| Tasa de bits (video) | Video | `-b:v` |
| Resolución | Video | `scale=` — ancho:alto, por ejemplo `1280:720` |
| Tasa de fotogramas | Video | `-r` |
| Códec de video | Video | `-c:v` |
| Códec de audio | Audio | `-c:a` |

Los modificadores que existen para ambas pistas (**Velocidad**) muestran un
selector **Aplicar a**: *Solo audio*, *Solo video* o *Audio y video*. Si el
archivo seleccionado es de audio, la opción *Solo video* no se ofrece.

Bajo la tabla se muestra el comando de ffmpeg que se va construyendo. Los
filtros se agrupan en una sola cadena `-af` / `-vf`, porque repetir la opción
haría que ffmpeg descartara los anteriores y solo aplicara el último.

### 4. Vista previa de salida

La tabla de la derecha muestra los mismos archivos con los atributos
modificados: el valor original tachado y el nuevo resaltado en verde.

### 5. Iniciar conversión

Pulsa **Iniciar conversión**, elige dónde guardar y espera. El diálogo muestra
el **progreso real**: porcentaje y tiempo transcurrido sobre el total esperado
(por ejemplo `35 % — 00:05 de 00:15`). Puedes cancelar en cualquier momento.

El progreso se mide contra la duración estimada del resultado: si aplicas
velocidad ×2, el total esperado es la mitad del original.

### Tema claro y oscuro

La interfaz sigue el esquema de color del sistema operativo y cambia en vivo
cuando este cambia, incluidos los colores del HTML de los atributos.

---

## Compilar el ejecutable

```powershell
powershell -ExecutionPolicy Bypass -File tools/build.ps1
```

Genera `dist\EZmpeg\EZmpeg.exe` y `dist\EZmpeg-0.1.0-win64.zip`.

Para indicar otra versión:

```powershell
powershell -ExecutionPolicy Bypass -File tools/build.ps1 -Version 0.2.0
```

El script usa `--onedir` (carpeta), no `--onefile`: con ~200 MB de ffmpeg
dentro, el archivo único tarda varios segundos en arrancar porque se descomprime
en un temporal, y los antivirus lo marcan con más frecuencia.

### Publicar un Release

```powershell
git tag -a v0.1.0 -m "EZmpeg v0.1.0"
git push origin v0.1.0

gh release create v0.1.0 dist\EZmpeg-0.1.0-win64.zip `
  --title "EZmpeg v0.1.0" --notes "Primera versión."
```

O desde la web: **Releases → Draft a new release**, elige la etiqueta y adjunta
el `.zip` como asset.

---

## Estructura del proyecto

```
main.py                  Punto de entrada
requirements.txt         Dependencias de Python
tools/
  fetch_ffmpeg.ps1       Descarga y verifica ffmpeg/ffprobe
  ffmpeg-manifest.json   Versión y SHA-256 fijados
  build.ps1              Compila con PyInstaller y empaqueta el .zip
vendor/ffmpeg/           ffmpeg y ffprobe (NO versionados, ver arriba)
  README.md              Origen, versión y licencia de los binarios
  LICENSE.txt            GPL v3 de ffmpeg
ezmpeg/
  __init__.py
  models.py              MediaFile, Modifier y ModifierDef
  catalog.py             Catálogo de modificadores disponibles
  binaries.py            Localiza ffmpeg/ffprobe (vendor → PATH)
  probe.py               Lectura de metadatos con ffprobe
  conversion.py          Construcción del comando de conversión
  theme.py               Paletas clara/oscura, estilos y HTML
  dialogs.py             Diálogo "Agregar modificador"
  panels.py              Paneles de archivos y de modificadores
  window.py              Ventana principal
```

---

## Licencia

El código de EZmpeg se distribuye bajo la **licencia MIT**. Consulta el archivo
[`LICENSE`](LICENSE). Puedes usar, modificar y redistribuir el proyecto citando
la autoría original.

La licencia MIT se aplica **solo al código de este repositorio**. Los binarios de
ffmpeg que se descargan o que van incluidos en el ejecutable tienen su propia
licencia, descrita a continuación.

## Aviso sobre ffmpeg y la GPL

Los binarios de ffmpeg **no forman parte de este repositorio**. Se distribuyen
bajo **GPL v3** (`--enable-gpl --enable-version3`).

El ejecutable publicado en *Releases* **sí los incluye**, así que al
redistribuirlo se deben cumplir las obligaciones de la GPL v3:

- incluir el texto de la licencia y el aviso de copyright de ffmpeg
  (`vendor/ffmpeg/LICENSE.txt`, ya empaquetado dentro de la aplicación),
- ofrecer el código fuente correspondiente de esa versión concreta, por ejemplo
  enlazando a <https://ffmpeg.org/download.html> o al build de
  [gyan.dev](https://www.gyan.dev/ffmpeg/builds/) usado.

Consulta [`vendor/ffmpeg/README.md`](vendor/ffmpeg/README.md) para el detalle de
versión y compilación.

---

## Próximos pasos

1. Estimar el tiempo restante con la velocidad de codificación que reporta ffmpeg.
2. Permitir editar los modificadores ya agregados.
3. Escribir la salida a un archivo temporal y renombrar solo al terminar.
4. Convertir varios archivos en lote.
