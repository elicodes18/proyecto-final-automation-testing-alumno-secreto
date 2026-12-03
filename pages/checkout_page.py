"""Las tres pantallas del checkout de SauceDemo.

1. CheckoutInfoPage      /checkout-step-one.html   datos del comprador
2. CheckoutOverviewPage  /checkout-step-two.html   resumen y totales
3. CheckoutCompletePage  /checkout-complete.html   confirmación
"""

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CheckoutInfoPage(BasePage):
    """Paso 1: nombre, apellido y código postal."""

    CAMPO_NOMBRE = (By.ID, "first-name")
    CAMPO_APELLIDO = (By.ID, "last-name")
    CAMPO_CODIGO_POSTAL = (By.ID, "postal-code")
    BOTON_CONTINUAR = (By.ID, "continue")
    MENSAJE_ERROR = (By.CSS_SELECTOR, "[data-test='error']")

    def esperar_carga(self):
        self.esperar_url_contiene("checkout-step-one.html")
        self.esperar_visible(self.CAMPO_NOMBRE)
        return self

    def completar_datos(self, nombre, apellido, codigo_postal):
        self.escribir(self.CAMPO_NOMBRE, nombre, "nombre")
        self.escribir(self.CAMPO_APELLIDO, apellido, "apellido")
        self.escribir(self.CAMPO_CODIGO_POSTAL, codigo_postal, "código postal")

    def continuar(self):
        """Envía los datos y devuelve el resumen de la compra."""
        self.hacer_clic(self.BOTON_CONTINUAR, "botón Continue")
        return CheckoutOverviewPage(self.driver).esperar_carga()

    def continuar_con_error(self):
        """Envía los datos esperando un error de validación. Devuelve el mensaje."""
        self.hacer_clic(self.BOTON_CONTINUAR, "botón Continue")
        texto = self.leer_texto(self.MENSAJE_ERROR)
        self.log.info("Error del formulario: %r", texto)
        return texto


class CheckoutOverviewPage(BasePage):
    """Paso 2: resumen con productos, subtotal, impuesto y total."""

    ITEM = (By.CLASS_NAME, "cart_item")
    NOMBRE_ITEM = (By.CLASS_NAME, "inventory_item_name")
    PRECIO_ITEM = (By.CLASS_NAME, "inventory_item_price")
    SUBTOTAL = (By.CLASS_NAME, "summary_subtotal_label")
    IMPUESTO = (By.CLASS_NAME, "summary_tax_label")
    TOTAL = (By.CLASS_NAME, "summary_total_label")
    BOTON_FINALIZAR = (By.ID, "finish")

    def esperar_carga(self):
        self.esperar_url_contiene("checkout-step-two.html")
        self.esperar_visible(self.TOTAL)
        return self

    def nombres(self):
        return [
            item.find_element(*self.NOMBRE_ITEM).text.strip()
            for item in self.driver.find_elements(*self.ITEM)
        ]

    def precios(self):
        return [
            float(item.find_element(*self.PRECIO_ITEM).text.strip().lstrip("$"))
            for item in self.driver.find_elements(*self.ITEM)
        ]

    @staticmethod
    def _monto(texto):
        """'Item total: $39.98' -> 39.98"""
        return float(texto.split("$")[-1])

    def subtotal(self):
        return self._monto(self.leer_texto(self.SUBTOTAL))

    def impuesto(self):
        return self._monto(self.leer_texto(self.IMPUESTO))

    def total(self):
        total = self._monto(self.leer_texto(self.TOTAL))
        self.log.info("Total de la compra: %.2f", total)
        return total

    def finalizar(self):
        """Confirma la compra y devuelve la pantalla de confirmación."""
        self.hacer_clic(self.BOTON_FINALIZAR, "botón Finish")
        return CheckoutCompletePage(self.driver).esperar_carga()


class CheckoutCompletePage(BasePage):
    """Paso 3: mensaje de compra realizada."""

    ENCABEZADO = (By.CLASS_NAME, "complete-header")
    BOTON_VOLVER = (By.ID, "back-to-products")

    def esperar_carga(self):
        self.esperar_url_contiene("checkout-complete.html")
        self.esperar_visible(self.ENCABEZADO)
        return self

    def mensaje(self):
        texto = self.leer_texto(self.ENCABEZADO)
        self.log.info("Mensaje final: %r", texto)
        return texto
