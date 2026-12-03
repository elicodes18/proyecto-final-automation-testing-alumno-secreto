"""Cliente HTTP para las pruebas de API.

Envuelve una sesión de Requests: arma la URL completa, aplica un tiempo
de espera y deja en el log cada petición con su código y su duración.
"""

import logging

import requests

TIEMPO_ESPERA_SEGUNDOS = 15


class ClienteApi:
    """Cliente para una API REST con una URL base fija."""

    def __init__(self, url_base, timeout=TIEMPO_ESPERA_SEGUNDOS):
        self.url_base = url_base.rstrip("/")
        self.timeout = timeout
        self.sesion = requests.Session()
        self.sesion.headers.update({"Accept": "application/json"})
        self.log = logging.getLogger("ClienteApi")

    def _url(self, ruta):
        return f"{self.url_base}/{ruta.lstrip('/')}"

    def _enviar(self, metodo, ruta, **kwargs):
        url = self._url(ruta)
        self.log.info("%s %s %s", metodo, url, kwargs.get("params") or kwargs.get("json") or "")
        respuesta = self.sesion.request(metodo, url, timeout=self.timeout, **kwargs)
        self.log.info(
            "-> %s en %.0f ms", respuesta.status_code, respuesta.elapsed.total_seconds() * 1000
        )
        return respuesta

    def get(self, ruta, params=None):
        return self._enviar("GET", ruta, params=params)

    def post(self, ruta, datos):
        return self._enviar("POST", ruta, json=datos)

    def put(self, ruta, datos):
        return self._enviar("PUT", ruta, json=datos)

    def delete(self, ruta):
        return self._enviar("DELETE", ruta)

    def cerrar(self):
        self.sesion.close()
