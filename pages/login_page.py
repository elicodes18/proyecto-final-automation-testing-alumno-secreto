"""Página de acceso de SauceDemo (https://www.saucedemo.com/)."""

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class LoginPage(BasePage):
    """Formulario de usuario y contraseña."""

    CAMPO_USUARIO = (By.ID, "user-name")
    CAMPO_CONTRASENA = (By.ID, "password")
    BOTON_LOGIN = (By.ID, "login-button")
    MENSAJE_ERROR = (By.CSS_SELECTOR, "[data-test='error']")

    def __init__(self, driver, url_base):
        super().__init__(driver)
        self.url_base = url_base

    def abrir(self):
        """Abre la página y espera el formulario."""
        self.log.info("Abre %s", self.url_base)
        self.driver.get(self.url_base)
        self.esperar_visible(self.CAMPO_USUARIO)
        return self

    def completar_credenciales(self, usuario, contrasena):
        self.escribir(self.CAMPO_USUARIO, usuario, "usuario")
        # La contraseña no se escribe en el log.
        campo = self.esperar_visible(self.CAMPO_CONTRASENA)
        campo.clear()
        campo.send_keys(contrasena)
        self.log.info("Escribe la contraseña (%d caracteres)", len(contrasena))

    def enviar(self):
        self.hacer_clic(self.BOTON_LOGIN, "botón Login")

    def iniciar_sesion(self, usuario, contrasena):
        """Ingresa con las credenciales y espera el inventario.

        Devuelve la página de inventario para seguir el flujo.
        """
        from pages.inventory_page import InventoryPage

        self.completar_credenciales(usuario, contrasena)
        self.enviar()
        inventario = InventoryPage(self.driver)
        inventario.esperar_carga()
        self.log.info("Sesión iniciada como %s", usuario)
        return inventario

    def intentar_iniciar_sesion(self, usuario, contrasena):
        """Envía el formulario sin esperar el inventario (para casos negativos)."""
        self.completar_credenciales(usuario, contrasena)
        self.enviar()

    def mensaje_de_error(self):
        """Texto del recuadro de error que aparece cuando el login falla."""
        texto = self.leer_texto(self.MENSAJE_ERROR)
        self.log.info("Mensaje de error: %r", texto)
        return texto

    def hay_error(self):
        return self.esta_visible(self.MENSAJE_ERROR)
