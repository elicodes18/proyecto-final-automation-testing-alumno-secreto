"""Flujo completo de compra: catálogo, carrito, checkout y confirmación.

Los compradores y sus productos se leen de datos/checkout_compradores.csv.
Los casos negativos del formulario, de datos/checkout_invalidos.csv.
"""

import pytest

from utils.configuracion import cargar_csv, como_parametros

COMPRADORES = cargar_csv("checkout_compradores.csv")
DATOS_INVALIDOS = cargar_csv("checkout_invalidos.csv")


@pytest.mark.parametrize("comprador", como_parametros(COMPRADORES))
def test_compra_completa(inventario, comprador):
    """Agrega los productos del CSV, completa el checkout y confirma la compra."""
    productos = comprador["productos"].split("|")

    precios_catalogo = {nombre: inventario.agregar_producto(nombre) for nombre in productos}
    assert inventario.contador_carrito() == len(productos)

    carrito = inventario.ir_al_carrito()
    assert sorted(i["nombre"] for i in carrito.items()) == sorted(productos)

    datos = carrito.ir_al_checkout()
    datos.completar_datos(comprador["nombre"], comprador["apellido"], comprador["codigo_postal"])
    resumen = datos.continuar()

    # El resumen muestra los mismos productos y las cuentas cierran.
    assert sorted(resumen.nombres()) == sorted(productos)
    suma_catalogo = sum(float(p.lstrip("$")) for p in precios_catalogo.values())
    assert resumen.subtotal() == pytest.approx(suma_catalogo), "El subtotal no es la suma de los precios."
    total = resumen.total()
    assert total == pytest.approx(resumen.subtotal() + resumen.impuesto()), (
        "El total no es subtotal + impuesto."
    )

    confirmacion = resumen.finalizar()
    assert confirmacion.mensaje() == "Thank you for your order!"
    print(f"Compra de {comprador['nombre']}: {len(productos)} producto(s), total ${total:.2f}")


@pytest.mark.parametrize("caso", como_parametros(DATOS_INVALIDOS))
def test_checkout_sin_datos_obligatorios_muestra_error(inventario, caso):
    """Escenario negativo: el formulario no avanza si falta un dato obligatorio."""
    inventario.agregar_primer_producto()
    datos = inventario.ir_al_carrito().ir_al_checkout()
    datos.completar_datos(caso["nombre"], caso["apellido"], caso["codigo_postal"])

    assert datos.continuar_con_error() == caso["error_esperado"]
    assert "checkout-step-one.html" in datos.url_actual, "No tenía que pasar al resumen."

