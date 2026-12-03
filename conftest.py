"""Fixtures compartidas.

Cada prueba de UI abre su propio navegador y lo cierra al terminar, así
la falla de una no afecta a las demás. Si la prueba falla, la captura
queda en reports/capturas/.
"""

from pathlib import Path

import pytest

from pages.login_page import LoginPage
from utils.configuracion import cargar_credenciales
from utils.navegador import crear_driver

RAIZ_PROYECTO = Path(__file__).resolve().parent
CARPETA_CAPTURAS = RAIZ_PROYECTO / "reports" / "capturas"


@pytest.fixture
def credenciales():
    return cargar_credenciales()


@pytest.fixture
def driver():
    navegador = crear_driver()
    yield navegador
    navegador.quit()


@pytest.fixture
def login_page(driver, credenciales):
    """Página de login abierta y lista para usar."""
    return LoginPage(driver, credenciales["url_base"]).abrir()


@pytest.fixture
def inventario(login_page, credenciales):
    """Sesión iniciada con standard_user: devuelve la página de inventario."""
    return login_page.iniciar_sesion(credenciales["usuario"], credenciales["contrasena"])


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Guarda una captura en reports/capturas/ cuando la prueba falla."""
    resultado = yield
    reporte = resultado.get_result()
    if reporte.when != "call" or not reporte.failed:
        return

    navegador = item.funcargs.get("driver")
    if navegador is None:
        return

    CARPETA_CAPTURAS.mkdir(parents=True, exist_ok=True)
    destino = CARPETA_CAPTURAS / f"{item.name}.png"
    try:
        navegador.save_screenshot(str(destino))
    except Exception as error:
        print(f"No se pudo guardar la captura: {error}")
        return
    print(f"Captura del fallo: {destino.relative_to(RAIZ_PROYECTO)}")


def pytest_collection_modifyitems(items):
    """Marca cada prueba como ui o api según su carpeta.

    Así se puede ejecutar un solo grupo: pytest -m api  /  pytest -m ui
    """
    for item in items:
        carpeta = item.path.parent.name
        if carpeta in ("ui", "api"):
            item.add_marker(carpeta)
