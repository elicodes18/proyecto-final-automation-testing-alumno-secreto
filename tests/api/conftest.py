"""Fixtures de las pruebas de API."""

import pytest

from utils.api_client import ClienteApi
from utils.configuracion import cargar_json


@pytest.fixture(scope="session")
def datos_api():
    """Datos de datos/api_posts.json: URL base, posts nuevos y estructura esperada."""
    return cargar_json("api_posts.json")


@pytest.fixture(scope="session")
def api(datos_api):
    """Un cliente para toda la sesión. Las pruebas no comparten estado entre sí."""
    cliente = ClienteApi(datos_api["url_base"])
    yield cliente
    cliente.cerrar()
