"""Lectura de los datos de prueba guardados en datos/ (JSON y CSV).

Los datos están fuera del código para poder agregar casos nuevos sin
tocar las pruebas: alcanza con sumar una fila al CSV o un objeto al JSON.
"""

import csv
import json
from pathlib import Path

import pytest

RAIZ_PROYECTO = Path(__file__).resolve().parents[1]
CARPETA_DATOS = RAIZ_PROYECTO / "datos"


def cargar_json(nombre_archivo):
    """Lee un archivo JSON de datos/ y devuelve su contenido."""
    with (CARPETA_DATOS / nombre_archivo).open(encoding="utf-8") as archivo:
        return json.load(archivo)


def cargar_csv(nombre_archivo):
    """Lee un archivo CSV de datos/ y devuelve una lista de diccionarios.

    Las celdas vacías quedan como cadena vacía ("").
    """
    with (CARPETA_DATOS / nombre_archivo).open(encoding="utf-8", newline="") as archivo:
        return list(csv.DictReader(archivo))


def cargar_credenciales():
    """URL base, usuario y contraseña de la demo (datos/credenciales.json)."""
    return cargar_json("credenciales.json")


def como_parametros(casos):
    """Convierte una lista de casos en parámetros de pytest.

    Cada caso tiene que traer un campo "id", que es el nombre con el que
    aparece en la salida de pytest y en el reporte HTML.
    """
    return [pytest.param(caso, id=caso["id"]) for caso in casos]
