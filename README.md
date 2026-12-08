# Automatizaciones TRUSS/CYTILAND

Suite modular de herramientas en Python/Streamlit para la gestión diaria de una operadora de máquinas recreativas, a partir de exportaciones del ERP IPS-Maq+.

## 🧩 Plataforma unificada

✅ [**Demo en vivo de la plataforma**](https://truss-cytiland-plataforma.streamlit.app/)

Las tres herramientas se usan desde **una sola aplicación** (`plataforma.py`) con navegación superior: **Inicio · Auditoría de Recaudaciones · Contratos y Préstamos · Rutas y Averías**. Cada herramienta conserva su lógica y sigue pudiendo ejecutarse sola (y sus demos individuales siguen funcionando).

```bash
pip install -r requirements.txt
streamlit run plataforma.py        # en Windows: doble clic en iniciar_plataforma.bat
```

Los datos (bases SQLite y plantillas de columnas) se guardan en `datos/<herramienta>/`, **en el propio ordenador y nunca en Git**. Si ya usabas las herramientas por separado, la plataforma copia tus `.db` y plantillas a `datos/` la primera vez (sin borrar los originales). Para usar otra carpeta, define la variable de entorno `SUITE_DATOS_DIR`.

## 💼 Llevar la plataforma al PC de la oficina (Windows)

**Opción A — paquete portable (recomendada, sin instalar nada):**

1. Descarga `TRUSS-CYTILAND-Plataforma-Windows.zip` de la [página de Releases](../../releases) (o del artefacto de la última ejecución de *Actions → Plataforma*). Incluye su propio Python y todas las dependencias (~110 MB).
2. Descomprímelo en una carpeta del PC (p. ej. `C:\TRUSS-Plataforma` o *Documentos*). No lo ejecutes desde dentro del zip.
3. Doble clic en **`iniciar_plataforma.bat`**. Se abre el navegador; deja la ventana negra abierta mientras la uses.

Si Windows SmartScreen avisa, pulsa *Más información → Ejecutar de todas formas* (el `.bat` es texto plano, puedes revisarlo con el Bloc de notas).

**Opción B — con Python instalado:** copia la carpeta del repositorio (o descárgala con *Code → Download ZIP*) y haz doble clic en `iniciar_plataforma.bat`. La primera vez crea un entorno `.venv` e instala las dependencias (necesita Internet).

**Volcar los datos de IPS-Maq+:**

1. En IPS-Maq+ exporta el listado a **Excel (.xlsx/.xls) o CSV**.
2. En la plataforma abre la herramienta y súbelo en la pestaña **Carga de datos**.
3. La primera vez asigna las columnas y pulsa **Guardar plantilla**: las siguientes exportaciones con el mismo formato se cargan solas.

**Copias de seguridad, cambio de PC y actualizaciones:** todo lo que importa está en la carpeta `datos\`. Para pasar a otro PC o actualizar a una versión nueva, descomprime la nueva versión y copia dentro tu carpeta `datos\` anterior.

**Generar el paquete tú mismo:** `python empaquetado/construir_portable.py` (funciona desde Windows, Linux o macOS; descarga Python para Windows del paquete NuGet oficial y las ruedas `win_amd64` de PyPI). Al publicar una Release en GitHub (*Releases → Draft a new release*, etiqueta p. ej. `v1.0.0`), GitHub Actions construye el zip, lo prueba en Windows y lo adjunta a esa Release en unos 3 minutos.

## Herramientas

| Módulo | Estado | Descripción |
|---|---|---|
| [`01-auditor-recaudaciones`](01-auditor-recaudaciones/) | ✅ [Demo en vivo](https://auditor-recaudaciones.streamlit.app/) | Descuadres contadores vs efectivo, caídas de recaudación e informe ejecutivo. |
| [`02-gestor-contratos`](02-gestor-contratos/) | ✅ [Demo en vivo](https://gestor-contratos.streamlit.app/) | Vencimientos de contratos con hosteleros, seguimiento de renovaciones y control de préstamos/anticipos. |
| [`03-optimizador-rutas`](03-optimizador-rutas/) | ✅ [Demo en vivo](https://optimizador-rutas-averias.streamlit.app/) | Ruta de recaudación del día optimizada (mapa, horas de llegada, Google Maps), reparto semanal y seguimiento de averías por modelo de máquina. |

Cada herramienta también funciona de forma independiente: tiene su propio `iniciar_*.bat`, `requirements.txt`, `.streamlit/config.toml` y `README.md`. Todas aceptan los listados de IPS-Maq+ en `.xlsx`, `.xls` o `.csv` con **mapeo de columnas** guiado y plantillas reutilizables, así que se adaptan al formato real de cada exportación.

> 🔒 Privacidad: el repositorio nunca contiene datos reales. Solo se versionan datos ficticios generados por `sample_data.py`. Ni `datos/` ni las bases `.db` ni las plantillas de columnas se suben a Git ni se incluyen en el paquete portable.

**Pruebas:** `pip install -r requirements.txt pytest && pytest -q` arranca cada herramienta (sola y dentro de la plataforma) con los datos de demostración.
