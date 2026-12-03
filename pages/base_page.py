"""Página base: lo que comparten todas las páginas.

Las demás páginas heredan de BasePage. Acá están las esperas explícitas
y las acciones comunes (escribir, hacer clic, leer texto), cada una con
su registro en el log.
"""

import logging

from selenium.webdriver.support import expected_conditions as condiciones
from selenium.webdriver.support.ui import WebDriverWait

TIEMPO_ESPERA_SEGUNDOS = 15


class BasePage:
    """Acciones comunes a todas las páginas de SauceDemo."""

    def __init__(self, driver, timeout=TIEMPO_ESPERA_SEGUNDOS):
        self.driver = driver
        self.timeout = timeout
        self.log = logging.getLogger(self.__class__.__name__)

    # --- Esperas explícitas ---

    def esperar_visible(self, localizador):
        """Espera hasta que el elemento esté visible y lo devuelve."""
        return WebDriverWait(self.driver, self.timeout).until(
            condiciones.visibility_of_element_located(localizador)
        )

    def esperar_clickeable(self, localizador):
        """Espera hasta que el elemento se pueda clickear y lo devuelve."""
        return WebDriverWait(self.driver, self.timeout).until(
            condiciones.element_to_be_clickable(localizador)
        )

    def esperar_url_contiene(self, texto):
        """Espera hasta que la URL actual contenga el texto indicado."""
        return WebDriverWait(self.driver, self.timeout).until(
            condiciones.url_contains(texto)
        )

    def esperar_texto(self, localizador, texto):
        """Espera hasta que el elemento contenga el texto indicado."""
        return WebDriverWait(self.driver, self.timeout).until(
            condiciones.text_to_be_present_in_element(localizador, texto)
        )

    # --- Acciones ---

    def escribir(self, localizador, texto, descripcion="campo"):
        """Limpia el campo y escribe el texto."""
        elemento = self.esperar_visible(localizador)
        elemento.clear()
        elemento.send_keys(texto)
        self.log.info("Escribe en %s: %r", descripcion, texto)

    def hacer_clic(self, localizador, descripcion="elemento"):
        """Espera que el elemento sea clickeable y hace clic."""
        self.esperar_clickeable(localizador).click()
        self.log.info("Clic en %s", descripcion)

    def leer_texto(self, localizador):
        """Devuelve el texto visible del elemento, sin espacios en los bordes."""
        return self.esperar_visible(localizador).text.strip()

    def esta_visible(self, localizador):
        """True si el elemento aparece visible dentro del tiempo de espera."""
        try:
            return self.esperar_visible(localizador).is_displayed()
        except Exception:
            return False

    # --- Datos de la página ---

    @property
    def url_actual(self):
        return self.driver.current_url

    @property
    def titulo_pestana(self):
        return self.driver.title
