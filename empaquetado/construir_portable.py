"""
construir_portable.py — genera el paquete portable para Windows (x64)
=====================================================================
Crea ``dist/TRUSS-CYTILAND-Plataforma-Windows.zip``: la plataforma completa con un
Python para Windows ya incluido (carpeta ``python/``) y todas las dependencias
instaladas. En el PC de destino basta con descomprimir y hacer doble clic en
``iniciar_plataforma.bat``: no hace falta instalar Python ni tener Internet.

Funciona desde Windows, Linux o macOS (descarga las piezas de Windows):

    python empaquetado/construir_portable.py
    python empaquetado/construir_portable.py --python 3.13.17 --salida dist

Fuentes oficiales:
  * Python para Windows: paquete NuGet oficial "python" (python.org lo publica en
    https://www.nuget.org/packages/python), carpeta ``tools/``.
  * Dependencias: ruedas binarias win_amd64 de PyPI (requirements.txt).

El paquete NUNCA incluye datos reales: solo código, configuración y los Excel de
ejemplo generados por sample_data.py.
"""
from __future__ import annotations

import argparse
import fnmatch
import io
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
NOMBRE_ZIP = "TRUSS-CYTILAND-Plataforma-Windows"
PYTHON_DEFECTO = "3.13.17"
URL_NUGET = "https://api.nuget.org/v3-flatcontainer/python/{v}/python.{v}.nupkg"

# Qué se copia de la suite al paquete
INCLUIR_RAIZ = ["plataforma.py", "lanzador.py", "iniciar_plataforma.bat", "requirements.txt",
                "README.md", ".streamlit/config.toml"]
MODULOS = ["01-auditor-recaudaciones", "02-gestor-contratos", "03-optimizador-rutas"]
EXCLUIR = ["__pycache__", "*.pyc", "*.db", "*.db-journal", "*.sqlite*", "config_columnas.json",
           ".venv", "docs", "*.csv", "*.xls", "*.xlsm", ".streamlit/secrets.toml",
           # Los lanzadores sueltos de cada módulo necesitan Python instalado: en el paquete
           # portable se usa solo iniciar_plataforma.bat.
           "iniciar_*.bat", "lanzador.py"]
# Únicos Excel permitidos: los de ejemplo, 100 % ficticios
EXCEL_PERMITIDOS = {"datos_ejemplo_ips.xlsx", "datos_ejemplo_contratos.xlsx", "datos_ejemplo_rutas.xlsx"}

LEEME = """\
TRUSS & CYTILAND - Plataforma de Herramientas Operativas (IPS-Maq+)
===================================================================

COMO EMPEZAR
1. Descomprime este zip en una carpeta del PC (por ejemplo C:\\TRUSS-Plataforma
   o en Documentos). No lo ejecutes desde dentro del zip.
2. Haz doble clic en  iniciar_plataforma.bat
3. Se abrira el navegador con la plataforma. Deja abierta la ventana negra
   mientras la uses; para salir, cierrala.

No hace falta instalar Python ni tener Internet: va todo incluido.

VOLCAR LOS DATOS DE IPS-MAQ+
1. En IPS-Maq+ exporta el listado a Excel (.xlsx/.xls) o CSV.
2. En la plataforma abre la herramienta (Auditoria, Contratos o Rutas)
   y sube el archivo en la pestana "Carga de datos".
3. La primera vez asigna las columnas y pulsa "Guardar plantilla": las
   siguientes exportaciones con el mismo formato se cargan solas.

DONDE QUEDAN LOS DATOS
Todo se guarda en la carpeta  datos\\  de este mismo directorio
(bases SQLite y plantillas de columnas). No se sube nada a Internet.
- Copia de seguridad: copia la carpeta datos\\.
- Pasar a otro PC: copia la carpeta completa (o solo datos\\ sobre una
  instalacion nueva).
- Actualizar a una version nueva: descomprime la nueva version y copia
  dentro tu carpeta datos\\ antigua.

PROBLEMAS FRECUENTES
- Windows SmartScreen avisa al abrir el .bat: "Mas informacion" > "Ejecutar
  de todas formas" (es un script de texto, puedes abrirlo con el Bloc de notas).
- El navegador no se abre solo: entra en la direccion http://localhost:8501
  que aparece en la ventana negra.
"""


def _excluido(rel: Path) -> bool:
    texto = rel.as_posix()
    if rel.suffix.lower() == ".xlsx" and rel.name not in EXCEL_PERMITIDOS:
        return True
    return any(fnmatch.fnmatch(parte, pat) for parte in rel.parts for pat in EXCLUIR) or \
        any(fnmatch.fnmatch(texto, pat) for pat in EXCLUIR)


def copiar_suite(destino: Path) -> None:
    for rel in INCLUIR_RAIZ:
        (destino / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(RAIZ / rel, destino / rel)
    for modulo in MODULOS:
        for f in (RAIZ / modulo).rglob("*"):
            rel = f.relative_to(RAIZ)
            if f.is_dir() or _excluido(rel.relative_to(modulo)):
                continue
            (destino / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, destino / rel)
    (destino / "LEEME.txt").write_bytes(LEEME.replace("\n", "\r\n").encode("cp1252", "replace"))
    (destino / "datos").mkdir(exist_ok=True)


def descargar_python(version: str, destino: Path) -> None:
    url = URL_NUGET.format(v=version)
    print(f"  · Descargando Python {version} para Windows (NuGet oficial)...")
    with urllib.request.urlopen(url, timeout=300) as r:
        datos = r.read()
    with zipfile.ZipFile(io.BytesIO(datos)) as z:
        for info in z.infolist():
            if not info.filename.startswith("tools/") or info.is_dir():
                continue
            rel = Path(info.filename).relative_to("tools")
            salida = destino / rel
            salida.parent.mkdir(parents=True, exist_ok=True)
            salida.write_bytes(z.read(info))
    if not (destino / "python.exe").exists():
        raise SystemExit("El paquete NuGet no contiene tools/python.exe")


def instalar_dependencias(version: str, site_packages: Path) -> None:
    mayor_menor = ".".join(version.split(".")[:2])
    print(f"  · Instalando dependencias (ruedas win_amd64, Python {mayor_menor})...")
    subprocess.run([
        sys.executable, "-m", "pip", "install", "--disable-pip-version-check", "-q",
        "-r", str(RAIZ / "requirements.txt"),
        "--target", str(site_packages),
        "--platform", "win_amd64", "--python-version", mayor_menor,
        "--implementation", "cp", "--only-binary=:all:", "--upgrade",
    ], check=True)
    # Los lanzadores .exe de --target no sirven en otra ruta; la plataforma no los usa.
    shutil.rmtree(site_packages / "bin", ignore_errors=True)
    for cache in site_packages.rglob("__pycache__"):
        shutil.rmtree(cache, ignore_errors=True)


def comprimir(carpeta: Path, zip_salida: Path) -> None:
    print(f"  · Comprimiendo {zip_salida.name}...")
    zip_salida.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_salida, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(carpeta.rglob("*")):
            if f.is_file():
                z.write(f, Path(NOMBRE_ZIP) / f.relative_to(carpeta))
        z.writestr(f"{NOMBRE_ZIP}/datos/", "")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--python", default=PYTHON_DEFECTO, help="Versión de Python para Windows a incluir")
    ap.add_argument("--salida", default=str(RAIZ / "dist"), help="Carpeta donde dejar el zip")
    ap.add_argument("--sin-zip", action="store_true", help="Deja la carpeta sin comprimir (pruebas)")
    args = ap.parse_args()

    salida = Path(args.salida).resolve()
    with tempfile.TemporaryDirectory() as tmp:
        paquete = Path(tmp) / NOMBRE_ZIP
        print(f"Construyendo {NOMBRE_ZIP}...")
        copiar_suite(paquete)
        descargar_python(args.python, paquete / "python")
        instalar_dependencias(args.python, paquete / "python" / "Lib" / "site-packages")
        if args.sin_zip:
            destino = salida / NOMBRE_ZIP
            shutil.rmtree(destino, ignore_errors=True)
            shutil.copytree(paquete, destino)
            print(f"Listo: {destino}")
            return
        zip_salida = salida / f"{NOMBRE_ZIP}.zip"
        comprimir(paquete, zip_salida)
    print(f"Listo: {zip_salida} ({zip_salida.stat().st_size / 1e6:.0f} MB)")


if __name__ == "__main__":
    main()
