"""Login en SauceDemo: casos válidos e inválidos.

Los casos parametrizados se leen de datos/login_casos.json.
"""

import pytest

from utils.configuracion import cargar_json, como_parametros


def test_login_redirige_al_inventario(login_page, credenciales):
    """Entra con standard_user y verifica el paso a inventory.html."""
    inventario = login_page.iniciar_sesion(
        credenciales["usuario"], credenciales["contrasena"]
    )

    assert "inventory.html" in inventario.url_actual, (
        f"Después del login la URL no es el inventario: {inventario.url_actual}"
    )


def test_login_muestra_products_y_swag_labs(login_page, credenciales):
    """Después del login, comprueba Products y Swag Labs."""
    inventario = login_page.iniciar_sesion(
        credenciales["usuario"], credenciales["contrasena"]
    )

    assert inventario.titulo_pestana == "Swag Labs", (
        f"La pestaña no dice Swag Labs: {inventario.titulo_pestana!r}"
    )
    assert inventario.titulo_seccion() == "Products"
    assert inventario.texto_logo() == "Swag Labs"


# --- Casos parametrizados desde datos/login_casos.json ---

CASOS_LOGIN = cargar_json("login_casos.json")


@pytest.mark.parametrize("caso", como_parametros(CASOS_LOGIN["validos"]))
def test_login_valido_con_distintos_usuarios(login_page, caso):
    """Cada usuario válido del JSON llega al inventario."""
    inventario = login_page.iniciar_sesion(caso["usuario"], caso["contrasena"])

    assert "inventory.html" in inventario.url_actual
    assert inventario.titulo_seccion() == "Products"


@pytest.mark.parametrize("caso", como_parametros(CASOS_LOGIN["invalidos"]))
def test_login_invalido_muestra_error(login_page, caso):
    """Escenario negativo: con datos inválidos no se entra y aparece el error."""
    login_page.intentar_iniciar_sesion(caso["usuario"], caso["contrasena"])

    assert login_page.hay_error(), "No apareció el mensaje de error."
    assert login_page.mensaje_de_error() == caso["error_esperado"]
    assert "inventory.html" not in login_page.url_actual, (
        "Con credenciales inválidas no se tiene que llegar al inventario."
    )
