"""
plataforma.py — TRUSS & CYTILAND · Plataforma de Herramientas Operativas (IPS-Maq+)
==================================================================================
Une las tres herramientas de la suite en una sola aplicación Streamlit multipágina:

    🏠 Inicio                       → portada con el estado de cada herramienta
    🎰 Auditoría de Recaudaciones   → 01-auditor-recaudaciones/app.py
    📄 Contratos y Préstamos        → 02-gestor-contratos/app.py
    🗺️ Rutas y Averías              → 03-optimizador-rutas/app.py

Cada herramienta conserva su propio código y sigue pudiendo ejecutarse sola.
Aquí solo se añade la navegación y una carpeta de datos común (``datos/``).

Ejecuta:  streamlit run plataforma.py      (en Windows: iniciar_plataforma.bat)
"""
from __future__ import annotations

import os
import shutil
from pathlib import Path

import streamlit as st

RAIZ = Path(__file__).resolve().parent
EMPRESA = "TRUSS & CYTILAND"
NOMBRE = "Plataforma de Herramientas Operativas"

# --------------------------------------------------------------------------- #
# Carpeta de datos local (nunca se versiona: .gitignore excluye datos/)
# --------------------------------------------------------------------------- #
# Las bases SQLite y las plantillas de columnas de las tres herramientas se guardan
# en datos/<herramienta>/. Se puede cambiar con la variable SUITE_DATOS_DIR
# (p. ej. a una carpeta de red o a Documentos). Se fija ANTES de cargar las páginas.
os.environ.setdefault("SUITE_DATOS_DIR", str(RAIZ / "datos"))
DATOS = Path(os.environ["SUITE_DATOS_DIR"])

HERRAMIENTAS = [
    {
        "carpeta": "01-auditor-recaudaciones", "url": "auditoria", "icono": "🎰",
        "titulo": "Auditoría de Recaudaciones",
        "resumen": "Descuadres entre contadores y efectivo, caídas de recaudación por bar e informe "
                   "ejecutivo para dirección.",
        "listados": "Listado de recaudaciones (fecha, bar, máquina, teórico, real).",
        "archivos": ["auditoria.db", "config_columnas.json"],
    },
    {
        "carpeta": "02-gestor-contratos", "url": "contratos", "icono": "📄",
        "titulo": "Contratos y Préstamos",
        "resumen": "Vencimientos de contratos con hosteleros, seguimiento de renovaciones y control "
                   "de préstamos descontados de la recaudación.",
        "listados": "Contratos (obligatorio), préstamos y recaudación mensual (opcionales).",
        "archivos": ["gestor_contratos.db", "config_columnas.json"],
    },
    {
        "carpeta": "03-optimizador-rutas", "url": "rutas", "icono": "🗺️",
        "titulo": "Rutas y Averías",
        "resumen": "Ruta de recaudación del día optimizada, reparto semanal y averías por modelo "
                   "de máquina.",
        "listados": "Parque de máquinas/establecimientos (obligatorio) y averías (opcional).",
        "archivos": ["optimizador_rutas.db", "config_columnas.json"],
    },
]


def migrar_datos_antiguos() -> list[str]:
    """Copia (una sola vez) los datos que las herramientas guardaban junto a su código.

    Antes de la plataforma, cada app guardaba su .db y su config_columnas.json en su
    propia carpeta. Si existen y aún no hay copia en datos/, se copian (no se borran).
    """
    copiados = []
    for h in HERRAMIENTAS:
        for nombre in h["archivos"]:
            origen = RAIZ / h["carpeta"] / nombre
            destino = DATOS / h["carpeta"] / nombre
            if origen.exists() and not destino.exists():
                destino.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(origen, destino)
                copiados.append(f"{h['carpeta']}/{nombre}")
    return copiados


@st.cache_resource(show_spinner=False)
def _migracion_inicial() -> list[str]:
    try:
        return migrar_datos_antiguos()
    except OSError:
        return []


def _estado(h: dict) -> str:
    db = DATOS / h["carpeta"] / h["archivos"][0]
    if not db.exists():
        return "Sin datos todavía"
    kb = db.stat().st_size / 1024
    return f"Base de datos local · {kb:,.0f} KB".replace(",", ".")


# --------------------------------------------------------------------------- #
# Portada
# --------------------------------------------------------------------------- #
def portada() -> None:
    st.set_page_config(page_title=f"{NOMBRE} · {EMPRESA}", page_icon="🎰", layout="wide",
                       initial_sidebar_state="collapsed")
    st.markdown(
        """
        <style>
          .block-container {padding-top: 4rem; max-width: 1200px;}
          .marca {font-size: .78rem; font-weight: 700; letter-spacing: .18em; color: var(--primary-color, #0F4C81);
                  text-transform: uppercase;}
          .titulo {font-size: 2rem; font-weight: 750; margin: .1rem 0 0 0;}
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(f'<div class="marca">{EMPRESA}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="titulo">{NOMBRE}</div>', unsafe_allow_html=True)
    st.caption("Auditoría, contratos y rutas a partir de las exportaciones de IPS-Maq+, en una sola aplicación. "
               "Elige una herramienta en la barra superior o en las tarjetas.")

    copiados = _migracion_inicial()
    if copiados:
        st.success("Se han copiado a la carpeta `datos/` los datos que ya tenías: " + ", ".join(copiados))

    cols = st.columns(3)
    for col, h in zip(cols, HERRAMIENTAS):
        with col.container(border=True):
            st.markdown(f"### {h['icono']} {h['titulo']}")
            st.write(h["resumen"])
            st.caption(f"**Listados de IPS-Maq+:** {h['listados']}")
            st.caption(f"**Estado:** {_estado(h)}")
            st.page_link(PAGINAS[h["url"]], label=f"Abrir {h['titulo']}", icon="➡️")

    st.divider()
    c1, c2 = st.columns([3, 2])
    with c1:
        st.markdown("#### Cómo volcar los datos de IPS-Maq+")
        st.markdown(
            "1. En IPS-Maq+ exporta el listado a **Excel (.xlsx/.xls) o CSV**.\n"
            "2. Abre la herramienta correspondiente y súbelo en la pestaña **Carga de datos**.\n"
            "3. La primera vez, asigna las columnas y pulsa **Guardar plantilla**: las siguientes "
            "exportaciones con el mismo formato se cargan solas.\n"
            "4. ¿Solo quieres probar? Usa **Cargar datos de demostración** (datos ficticios)."
        )
    with c2:
        st.markdown("#### Dónde se guardan tus datos")
        st.markdown(
            f"Todo se queda **en este ordenador**, en la carpeta:\n\n`{DATOS}`\n\n"
            "Para llevarlo a otro PC o hacer copia de seguridad, copia esa carpeta. "
            "Nada se sube a Internet."
        )


# --------------------------------------------------------------------------- #
# Navegación
# --------------------------------------------------------------------------- #
PAGINAS: dict[str, st.Page] = {
    "inicio": st.Page(portada, title="Inicio", icon="🏠", default=True),
}
for _h in HERRAMIENTAS:
    PAGINAS[_h["url"]] = st.Page(str(RAIZ / _h["carpeta"] / "app.py"), title=_h["titulo"],
                                 icon=_h["icono"], url_path=_h["url"])

st.navigation(list(PAGINAS.values()), position="top").run()
