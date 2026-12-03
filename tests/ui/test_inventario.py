"""Navegación y verificación del catálogo de productos."""

import pytest


def test_titulo_de_inventario_es_correcto(inventario):
    """La pestaña dice Swag Labs y la sección, Products."""
    assert inventario.titulo_pestana == "Swag Labs"
    assert inventario.titulo_seccion() == "Products"


def test_hay_productos_visibles(inventario):
    """Comprueba que haya al menos un producto a la vista."""
    assert len(inventario.obtener_productos()) >= 1, "No hay productos en el inventario."


def test_menu_filtro_y_carrito_estan_visibles(inventario):
    """Comprueba el menú, el filtro de orden y el acceso al carrito."""
    assert inventario.menu_visible(), "No se ve el menú."
    assert inventario.filtro_visible(), "No se ve el filtro de productos."
    assert inventario.carrito_visible(), "No se ve el acceso al carrito."


def test_primer_producto_tiene_nombre_y_precio(inventario):
    """Deja en el reporte el nombre y el precio del primer producto."""
    primero = inventario.obtener_productos()[0]

    assert primero["nombre"], "El primer producto no tiene nombre."
    assert primero["precio"].startswith("$"), (
        f"El precio del primer producto no empieza con $: {primero['precio']!r}"
    )
    print(f"Primer producto: {primero['nombre']} | Precio: {primero['precio']}")


@pytest.mark.parametrize(
    "orden, descendente",
    [
        pytest.param("lohi", False, id="precio_menor_a_mayor"),
        pytest.param("hilo", True, id="precio_mayor_a_menor"),
    ],
)
def test_ordenar_por_precio(inventario, orden, descendente):
    """El filtro ordena los productos por precio."""
    inventario.ordenar_por(orden)
    precios = inventario.precios()

    assert precios == sorted(precios, reverse=descendente), f"Orden incorrecto: {precios}"


@pytest.mark.parametrize(
    "orden, descendente",
    [
        pytest.param("az", False, id="nombre_a_z"),
        pytest.param("za", True, id="nombre_z_a"),
    ],
)
def test_ordenar_por_nombre(inventario, orden, descendente):
    """El filtro ordena los productos por nombre."""
    inventario.ordenar_por(orden)
    nombres = inventario.nombres()

    assert nombres == sorted(nombres, reverse=descendente), f"Orden incorrecto: {nombres}"
