"""Agregar productos al carrito y verificarlos."""


def test_agregar_primer_producto_incrementa_el_contador(inventario):
    """Al agregar el primer producto, el contador del carrito queda en 1."""
    nombre, precio = inventario.agregar_primer_producto()

    assert inventario.contador_carrito() == 1, (
        f"El contador tenía que quedar en 1 y quedó en {inventario.contador_carrito()}."
    )
    print(f"Producto agregado: {nombre} | Precio: {precio}")


def test_producto_agregado_aparece_en_el_carrito(inventario):
    """El producto agregado aparece en cart.html, con el mismo nombre y precio."""
    nombre, precio = inventario.agregar_primer_producto()
    carrito = inventario.ir_al_carrito()

    items = carrito.items()
    assert len(items) == 1, f"En el carrito tenía que haber 1 producto y hay {len(items)}."
    assert items[0]["nombre"] == nombre
    assert items[0]["precio"] == precio
