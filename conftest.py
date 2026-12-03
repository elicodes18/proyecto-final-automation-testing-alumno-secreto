"""Fixtures y hooks compartidos.

- Cada prueba de UI abre su propio navegador y lo cierra al terminar, así
  la falla de una no afecta a las demás.
- Si una prueba de UI falla, se guarda una captura con fecha, hora y nombre
  de la prueba en reports/capturas/, y se embebe en el reporte HTML.
- El inicio y el resultado de cada prueba quedan en reports/ejecucion.log.
"""

import base64
import logging
import re
from datetime import datetime
from pathlib import Path

import pytest

from pages.login_page import LoginPage
from utils.configuracion import cargar_credenciales
from utils.navegador import crear_driver

RAIZ_PROYECTO = Path(__file__).resolve().parent
CARPETA_CAPTURAS = RAIZ_PROYECTO / "reports" / "capturas"

log = logging.getLogger("pruebas")


# --- Fixtures ---


@pytest.fixture
def credenciales():
    return cargar_credenciales()


@pytest.fixture
def driver():
    navegador = crear_driver()
    log.info("Navegador abierto: %s", navegador.capabilities.get("browserName"))
    yield navegador
    navegador.quit()
    log.info("Navegador cerrado")


@pytest.fixture
def login_page(driver, credenciales):
    """Página de login abierta y lista para usar."""
    return LoginPage(driver, credenciales["url_base"]).abrir()


@pytest.fixture
def inventario(login_page, credenciales):
    """Sesión iniciada con standard_user: devuelve la página de inventario."""
    return login_page.iniciar_sesion(credenciales["usuario"], credenciales["contrasena"])


# --- Marcadores ---


def pytest_collection_modifyitems(items):
    """Marca cada prueba como ui o api según su carpeta.

    Así se puede ejecutar un solo grupo: pytest -m api  /  pytest -m ui
    """
    for item in items:
        carpeta = item.path.parent.name
        if carpeta in ("ui", "api"):
            item.add_marker(carpeta)


# --- Log de cada prueba ---


def pytest_runtest_setup(item):
    log.info("=" * 60)
    log.info("INICIO %s", item.nodeid)


# --- Reporte HTML y capturas ---


def pytest_html_report_title(report):
    report.title = "Proyecto final: Automation Testing (SauceDemo + JSONPlaceholder)"


def nombre_de_captura(nombre_prueba):
    """'test_x[caso 1]' -> '2026-12-03_17-45-10_test_x_caso_1.png'"""
    fecha = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    limpio = re.sub(r"[^\w-]+", "_", nombre_prueba).strip("_")
    return f"{fecha}_{limpio}.png"


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Registra el resultado y, si una prueba de UI falla, guarda la captura."""
    resultado = yield
    reporte = resultado.get_result()

    if reporte.when == "call" or reporte.failed:
        estado = "PASÓ" if reporte.passed else "FALLÓ" if reporte.failed else "OMITIDA"
        log.info("RESULTADO %s: %s (%.2f s)", estado, item.nodeid, reporte.duration)
        if reporte.failed:
            log.error("Detalle del fallo:\n%s", reporte.longreprtext[-2000:])

    if reporte.when != "call" or not reporte.failed:
        return
    navegador = item.funcargs.get("driver")
    if navegador is None:
        return

    CARPETA_CAPTURAS.mkdir(parents=True, exist_ok=True)
    destino = CARPETA_CAPTURAS / nombre_de_captura(item.name)
    try:
        png = navegador.get_screenshot_as_png()
    except Exception as error:
        log.error("No se pudo tomar la captura: %s", error)
        return
    destino.write_bytes(png)
    log.info("Captura del fallo: %s", destino.relative_to(RAIZ_PROYECTO))

    # La captura se embebe en el reporte HTML, debajo de la prueba fallida.
    pytest_html = item.config.pluginmanager.getplugin("html")
    if pytest_html is not None:
        extras = getattr(reporte, "extras", [])
        extras.append(pytest_html.extras.png(base64.b64encode(png).decode("ascii"), "Captura del fallo"))
        extras.append(pytest_html.extras.url(navegador.current_url, "URL al fallar"))
        reporte.extras = extras
