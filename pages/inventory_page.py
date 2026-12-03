"""Página de inventario (catálogo de productos): /inventory.html."""

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from pages.base_page import BasePage


class InventoryPage(BasePage):
    """Catálogo: productos, filtro de orden, menú y acceso al carrito."""

    LOGO = (By.CLASS_NAME, "app_logo")
    TITULO_SECCION = (By.CLASS_NAME, "title")
    PRODUCTO = (By.CLASS_NAME, "inventory_item")
    NOMBRE_PRODUCTO = (By.CLASS_NAME, "inventory_item_name")
    PRECIO_PRODUCTO = (By.CLASS_NAME, "inventory_item_price")
    BOTON_PRODUCTO = (By.TAG_NAME, "button")
    MENU = (By.ID, "react-burger-menu-btn")
    FILTRO = (By.CLASS_NAME, "product_sort_container")
    LINK_CARRITO = (By.CLASS_NAME, "shopping_cart_link")
    CONTADOR_CARRITO = (By.CLASS_NAME, "shopping_cart_badge")

    def esperar_carga(self):
        """Espera la URL del inventario, el título Products y el logo."""
        self.esperar_url_contiene("inventory.html")
        self.esperar_texto(self.TITULO_SECCION, "Products")
        self.esperar_texto(self.LOGO, "Swag Labs")
        return self

    # --- Lectura ---

    def titulo_seccion(self):
        return self.leer_texto(self.TITULO_SECCION)

    def texto_logo(self):
        return self.leer_texto(self.LOGO)

    def obtener_productos(self):
        """Lista de productos visibles, cada uno con nombre y precio."""
        self.esperar_visible(self.PRODUCTO)
        productos = [
            {
                "nombre": item.find_element(*self.NOMBRE_PRODUCTO).text.strip(),
                "precio": item.find_element(*self.PRECIO_PRODUCTO).text.strip(),
            }
            for item in self.driver.find_elements(*self.PRODUCTO)
        ]
        self.log.info("Productos visibles: %d", len(productos))
        return productos

    def precios(self):
        """Precios de los productos, como números, en el orden en que se ven."""
        return [float(p["precio"].lstrip("$")) for p in self.obtener_productos()]

    def nombres(self):
        return [p["nombre"] for p in self.obtener_productos()]

    def menu_visible(self):
        return self.esta_visible(self.MENU)

    def filtro_visible(self):
        return self.esta_visible(self.FILTRO)

    def carrito_visible(self):
        return self.esta_visible(self.LINK_CARRITO)

    def contador_carrito(self):
        """Número del contador del carrito. Si no hay contador, devuelve 0."""
        elementos = self.driver.find_elements(*self.CONTADOR_CARRITO)
        return int(elementos[0].text) if elementos else 0

    # --- Acciones ---

    def ordenar_por(self, valor):
        """Elige una opción del filtro: az, za, lohi o hilo."""
        Select(self.esperar_visible(self.FILTRO)).select_by_value(valor)
        self.log.info("Ordena el catálogo por %r", valor)

    def agregar_producto(self, nombre):
        """Agrega al carrito el producto con ese nombre y devuelve su precio."""
        for item in self.driver.find_elements(*self.PRODUCTO):
            if item.find_element(*self.NOMBRE_PRODUCTO).text.strip() == nombre:
                precio = item.find_element(*self.PRECIO_PRODUCTO).text.strip()
                cantidad_antes = self.contador_carrito()
                item.find_element(*self.BOTON_PRODUCTO).click()
                self.esperar_texto(self.CONTADOR_CARRITO, str(cantidad_antes + 1))
                self.log.info("Agrega al carrito: %s (%s)", nombre, precio)
                return precio
        raise AssertionError(f"No está el producto {nombre!r} en el catálogo.")

    def agregar_primer_producto(self):
        """Agrega el primer producto y devuelve (nombre, precio)."""
        productos = self.obtener_productos()
        if not productos:
            raise AssertionError("No hay productos a la vista para agregar al carrito.")
        nombre = productos[0]["nombre"]
        precio = self.agregar_producto(nombre)
        return nombre, precio

    def ir_al_carrito(self):
        """Abre el carrito y devuelve su página."""
        from pages.cart_page import CartPage

        self.hacer_clic(self.LINK_CARRITO, "carrito")
        return CartPage(self.driver).esperar_carga()
