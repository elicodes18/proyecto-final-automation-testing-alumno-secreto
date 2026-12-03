"""Página del carrito: /cart.html."""

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CartPage(BasePage):
    """Productos agregados y botón para empezar el checkout."""

    TITULO_SECCION = (By.CLASS_NAME, "title")
    ITEM = (By.CLASS_NAME, "cart_item")
    NOMBRE_ITEM = (By.CLASS_NAME, "inventory_item_name")
    PRECIO_ITEM = (By.CLASS_NAME, "inventory_item_price")
    BOTON_CHECKOUT = (By.ID, "checkout")

    def esperar_carga(self):
        self.esperar_url_contiene("cart.html")
        self.esperar_texto(self.TITULO_SECCION, "Your Cart")
        return self

    def items(self):
        """Productos del carrito, cada uno con nombre y precio."""
        items = [
            {
                "nombre": item.find_element(*self.NOMBRE_ITEM).text.strip(),
                "precio": item.find_element(*self.PRECIO_ITEM).text.strip(),
            }
            for item in self.driver.find_elements(*self.ITEM)
        ]
        self.log.info("Productos en el carrito: %s", [i["nombre"] for i in items])
        return items

    def ir_al_checkout(self):
        """Hace clic en Checkout y devuelve el formulario de datos del comprador."""
        from pages.checkout_page import CheckoutInfoPage

        self.hacer_clic(self.BOTON_CHECKOUT, "botón Checkout")
        return CheckoutInfoPage(self.driver).esperar_carga()
