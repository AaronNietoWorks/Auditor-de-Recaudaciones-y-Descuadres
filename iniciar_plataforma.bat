@echo off
setlocal EnableExtensions
REM ==========================================================================
REM  TRUSS y CYTILAND - Plataforma de Herramientas Operativas (IPS-Maq+)
REM  Doble clic para abrir las tres herramientas en el navegador:
REM    - Auditoria de Recaudaciones
REM    - Contratos y Prestamos
REM    - Rutas y Averias
REM
REM  Paquete portable (zip de la release): usa el Python incluido en .\python
REM  y no instala nada. Copia del repositorio: usa el Python del sistema y
REM  crea un entorno .venv con las dependencias la primera vez.
REM  Los datos se guardan en .\datos (no se suben a ningun sitio).
REM ==========================================================================
cd /d "%~dp0"
title TRUSS ^& CYTILAND - Plataforma de Herramientas Operativas

echo.
echo  ======================================================
echo    TRUSS ^& CYTILAND - PLATAFORMA DE HERRAMIENTAS OPERATIVAS
echo  ======================================================
echo.

REM ---- 1. Python portable incluido en el paquete ---------------------------
set "VPY=%~dp0python\python.exe"
if exist "%VPY%" (
    "%VPY%" -c "import streamlit, pandas, plotly, openpyxl" >nul 2>&1
    if errorlevel 1 (
        echo  [ERROR] El Python portable de la carpeta "python" esta incompleto.
        echo          Vuelve a descomprimir el paquete completo y prueba de nuevo.
        pause
        exit /b 1
    )
    echo  [OK] Usando el Python portable incluido ^(no hace falta instalar nada^)
    goto ARRANCAR
)

REM ---- 2. Sin Python portable: localizar Python 3.10 o superior -----------
set "PY="
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1
if not errorlevel 1 set "PY=py -3"
if not defined PY (
    python -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1
    if not errorlevel 1 set "PY=python"
)
if not defined PY (
    echo  [ERROR] No se ha encontrado Python 3.10 o superior.
    echo.
    echo  Opcion A ^(recomendada^): descarga el paquete portable para Windows, que ya
    echo  incluye Python, desde la pagina de Releases del repositorio en GitHub.
    echo.
    echo  Opcion B: instala Python desde https://www.python.org/downloads/
    echo  marcando la casilla "Add python.exe to PATH" y vuelve a abrir este archivo.
    echo.
    start "" "https://www.python.org/downloads/"
    pause
    exit /b 1
)
echo  [OK] Python encontrado: %PY%

REM ---- 3. Crear entorno virtual si no existe -------------------------------
set "VPY=%~dp0.venv\Scripts\python.exe"
if not exist "%VPY%" (
    echo  [..] Creando entorno virtual .venv ^(solo la primera vez^)...
    %PY% -m venv "%~dp0.venv"
    if errorlevel 1 (
        echo  [ERROR] No se pudo crear el entorno virtual.
        pause
        exit /b 1
    )
)

REM ---- 4. Instalar dependencias si faltan o si requirements.txt cambio -----
set "MARCA=%~dp0.venv\requirements.instalado"
set "INSTALAR=0"
if not exist "%MARCA%" set "INSTALAR=1"
if exist "%MARCA%" (
    fc /b "%~dp0requirements.txt" "%MARCA%" >nul 2>&1
    if errorlevel 1 set "INSTALAR=1"
)
"%VPY%" -c "import streamlit, pandas, plotly, openpyxl, xlsxwriter, xlrd" >nul 2>&1
if errorlevel 1 set "INSTALAR=1"

if "%INSTALAR%"=="1" (
    echo  [..] Instalando dependencias ^(puede tardar 1-3 minutos la primera vez^)...
    "%VPY%" -m pip install --upgrade pip --disable-pip-version-check -q
    "%VPY%" -m pip install -r "%~dp0requirements.txt" --disable-pip-version-check -q
    if errorlevel 1 (
        echo.
        echo  [ERROR] Fallo la instalacion de dependencias. Revisa tu conexion a Internet
        echo          o el proxy de la empresa, o usa el paquete portable de Releases.
        pause
        exit /b 1
    )
    copy /y "%~dp0requirements.txt" "%MARCA%" >nul
)
echo  [OK] Dependencias listas

:ARRANCAR
REM ---- 5. Arrancar la plataforma (puerto libre + navegador automatico) ----
if not defined SUITE_DATOS_DIR set "SUITE_DATOS_DIR=%~dp0datos"
echo  [OK] Tus datos se guardan en: %SUITE_DATOS_DIR%
echo.
echo  Deja esta ventana abierta mientras uses la plataforma.
echo  Para cerrarla, cierra esta ventana o pulsa Ctrl+C.
echo.
"%VPY%" "%~dp0lanzador.py"
if errorlevel 1 (
    echo.
    echo  [ERROR] La plataforma se ha detenido con un error. Revisa los mensajes de arriba.
    pause
)
endlocal
