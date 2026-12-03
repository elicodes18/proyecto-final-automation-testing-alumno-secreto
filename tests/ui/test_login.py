"""Login en SauceDemo con el usuario estándar."""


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
