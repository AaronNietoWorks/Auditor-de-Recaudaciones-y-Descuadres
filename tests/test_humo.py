"""
Pruebas de humo de la suite: arrancan cada herramienta (sola y dentro de la
plataforma), cargan los datos de demostración y comprueban que ninguna
pestaña lanza excepciones. Solo usan datos ficticios de sample_data.py.

    pip install -r requirements.txt pytest
    pytest -q
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

RAIZ = Path(__file__).resolve().parents[1]
MODULOS = ["01-auditor-recaudaciones", "02-gestor-contratos", "03-optimizador-rutas"]
TIMEOUT = 180


@pytest.fixture()
def carpeta_datos(tmp_path, monkeypatch):
    """Cada prueba trabaja en una carpeta de datos temporal (nunca toca datos reales)."""
    monkeypatch.setenv("SUITE_DATOS_DIR", str(tmp_path))
    # Las rutas de datos se fijan al importar cada módulo: se descartan los ya cargados.
    for nombre in [n for n in sys.modules if n.startswith("suite_")]:
        del sys.modules[nombre]
    return tmp_path


def _sin_errores(at: AppTest) -> None:
    assert not at.exception, [e.value for e in at.exception]


def _pulsar_demo(at: AppTest) -> AppTest:
    boton = next(b for b in at.button if "demostración" in str(b.label))
    boton.click().run(timeout=TIMEOUT)
    return at


@pytest.mark.parametrize("modulo", MODULOS)
def test_modulo_independiente(modulo, carpeta_datos):
    at = AppTest.from_file(str(RAIZ / modulo / "app.py"), default_timeout=TIMEOUT).run()
    _sin_errores(at)
    _pulsar_demo(at)
    _sin_errores(at)
    # La base de datos se crea en la carpeta de datos indicada, no junto al código.
    assert any((carpeta_datos / modulo).glob("*.db"))


def test_plataforma_unificada(carpeta_datos):
    """Las tres herramientas conviven en la misma sesión sin pisarse los módulos."""
    at = AppTest.from_file(str(RAIZ / "plataforma.py"), default_timeout=TIMEOUT).run()
    _sin_errores(at)
    assert any("Plataforma" in str(m.value) for m in at.markdown)
    # Recorre las tres herramientas en la misma sesión, dos veces, cargando la demo.
    for vuelta in range(2):
        for modulo in MODULOS:
            at.switch_page(str(RAIZ / modulo / "app.py")).run()
            _sin_errores(at)
            if vuelta == 0:
                _pulsar_demo(at)
                _sin_errores(at)
    for modulo in MODULOS:
        assert any((carpeta_datos / modulo).glob("*.db")), modulo
    # La portada muestra ahora el estado (base de datos local) de cada herramienta.
    portada = AppTest.from_file(str(RAIZ / "plataforma.py"), default_timeout=TIMEOUT).run()
    _sin_errores(portada)
    assert sum("Base de datos local" in str(c.value) for c in portada.caption) == 3


def test_migracion_datos_antiguos(tmp_path, monkeypatch):
    """Los .db que las apps guardaban junto a su código se copian una vez a datos/."""
    import importlib.util

    monkeypatch.setenv("SUITE_DATOS_DIR", str(tmp_path / "datos"))
    falsa_raiz = tmp_path / "suite"
    (falsa_raiz / "02-gestor-contratos").mkdir(parents=True)
    (falsa_raiz / "02-gestor-contratos" / "gestor_contratos.db").write_bytes(b"x")
    spec = importlib.util.spec_from_file_location("_plataforma_prueba", RAIZ / "plataforma.py")
    texto = (RAIZ / "plataforma.py").read_text(encoding="utf-8")
    # Solo necesitamos la función de migración: se evalúa sin lanzar la navegación.
    codigo = texto.split("# Navegación")[0]
    ns: dict = {"__file__": str(falsa_raiz / "plataforma.py"), "__name__": "_plataforma_prueba"}
    exec(compile(codigo, str(spec.origin), "exec"), ns)  # noqa: S102 - código propio
    copiados = ns["migrar_datos_antiguos"]()
    assert copiados == ["02-gestor-contratos/gestor_contratos.db"]
    assert (tmp_path / "datos" / "02-gestor-contratos" / "gestor_contratos.db").exists()
    assert ns["migrar_datos_antiguos"]() == []  # segunda vez no copia nada
    sys.modules.pop("_plataforma_prueba", None)
