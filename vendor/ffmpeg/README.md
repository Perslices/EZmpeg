# Binarios de ffmpeg

Esta carpeta contiene los ejecutables de ffmpeg incluidos con la aplicación, de
modo que no hace falta instalarlo en el sistema.

| Archivo | Descripción |
| --- | --- |
| `ffmpeg.exe` | Codificador/decodificador usado para convertir los archivos. |
| `ffprobe.exe` | Lector de metadatos usado al agregar archivos. |
| `LICENSE.txt` | Texto de la licencia GPL v3. |

- **Versión:** ffmpeg 9.0.2 `essentials_build` (compilación estática de
  [gyan.dev](https://www.gyan.dev/ffmpeg/builds/)).
- **Licencia:** GPL v3 (`--enable-gpl --enable-version3`). Si distribuyes esta
  aplicación, debes cumplir la GPL: incluir este aviso y ofrecer el código
  fuente correspondiente de ffmpeg (https://ffmpeg.org/download.html).

`ezmpeg/binaries.py` busca primero estos binarios y, si no existen, recurre a los
que estén instalados en el `PATH`.
