# Proyecto final de automation testing: SauceDemo + JSONPlaceholder

[![Pruebas automatizadas](https://github.com/elicodes18/proyecto-final-automation-testing-alumno-secreto/actions/workflows/pruebas.yml/badge.svg)](https://github.com/elicodes18/proyecto-final-automation-testing-alumno-secreto/actions/workflows/pruebas.yml)

Trabajo final integrador de **Talento Tech Automation QA**, Ciudad de Buenos Aires.

## Propósito del proyecto

Un framework de pruebas automatizadas en Python que junta todo lo visto en el curso:

- **Pruebas de UI** sobre [SauceDemo](https://www.saucedemo.com/) con Selenium WebDriver y el patrón **Page Object Model**: login, catálogo, carrito y checkout completo, con casos válidos y negativos.
- **Pruebas de API** sobre [JSONPlaceholder](https://jsonplaceholder.typicode.com/) con Requests: GET, POST, PUT y DELETE, códigos de estado, estructura del JSON y peticiones encadenadas.
- **Datos externos**: los casos parametrizados se leen de archivos JSON y CSV en `datos/`.
- **Reportes y evidencias**: reporte HTML con estado y duración de cada prueba, log detallado de la ejecución y captura de pantalla automática cuando una prueba de UI falla.
- **Integración continua**: GitHub Actions ejecuta todo en cada push y guarda el reporte como artefacto.

En total son **39 pruebas**: 25 de UI y 14 de API. Cada prueba de UI abre su propio navegador, así la falla de una no afecta a las demás.

## Tecnologías utilizadas

| Herramienta | Uso |
|---|---|
| Python 3 | Lenguaje principal |
| Pytest | Framework de pruebas, fixtures y parametrización |
| Selenium WebDriver | Pruebas de interfaz web |
| Requests | Pruebas de API |
| pytest-html | Reporte HTML |
| logging (biblioteca estándar) | Log de la ejecución |
| Git y GitHub | Control de versiones, con ramas por funcionalidad |
| GitHub Actions | Ejecución automática en cada push |

## Estructura del proyecto

```text
pages/                          Page Object Model: una clase por página
  base_page.py                  Esperas explícitas y acciones comunes (con log)
  login_page.py                 Login y mensajes de error
  inventory_page.py             Catálogo, filtro de orden, agregar al carrito
  cart_page.py                  Carrito
  checkout_page.py              Datos del comprador, resumen y confirmación

tests/
  ui/                           Pruebas de interfaz (Selenium)
    test_login.py               Login válido e inválido (parametrizado)
    test_inventario.py          Catálogo y orden por precio y nombre
    test_carrito.py             Agregar productos y verlos en el carrito
    test_checkout.py            Compra completa y formulario incompleto
  api/                          Pruebas de API (Requests)
    conftest.py                 Cliente de API compartido
    test_posts.py               GET, POST, PUT, DELETE y error 404
    test_flujos_encadenados.py  Peticiones que dependen de la anterior

datos/                          Datos de prueba, fuera del código
  credenciales.json             URL y usuario de la demo
  login_casos.json              Usuarios válidos e inválidos, con el error esperado
  checkout_compradores.csv      Compradores y los productos que compran
  checkout_invalidos.csv        Formularios incompletos y su error
  api_posts.json                URL de la API, posts a crear y estructura esperada

utils/
  navegador.py                  Crea Chrome, Brave o Firefox
  api_client.py                 Cliente HTTP con log de cada petición
  configuracion.py              Lectura de JSON y CSV

conftest.py                     Fixtures, log de cada prueba y capturas al fallar
pytest.ini                      Reporte HTML, log y marcadores ui / api
.github/workflows/pruebas.yml   GitHub Actions

reports/
  reporte.html                  Reporte HTML de la última ejecución
  ejecucion.log                 Log de la última ejecución (no se versiona)
  capturas/                     Capturas de las pruebas fallidas (no se versionan)
```

## Instalación de dependencias

Hace falta Python 3.10 o superior y al menos un navegador: Google Chrome, Brave o Firefox. La primera vez, Selenium Manager descarga solo el driver que corresponda.

Desde la raíz del proyecto:

```bash
python3 -m venv .venv
```

En macOS y Linux:

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

En Windows:

```bash
.venv\Scripts\activate
pip install -r requirements.txt
```

## Cómo ejecutar las pruebas

Todas las pruebas. El reporte y el log se generan solos en `reports/`:

```bash
pytest
```

Solo un grupo:

```bash
pytest -m ui     # interfaz
pytest -m api    # API
```

Un archivo o una sola prueba:

```bash
pytest tests/ui/test_checkout.py
pytest "tests/ui/test_login.py::test_login_invalido_muestra_error[usuario_bloqueado]"
```

Opciones del navegador:

```bash
MOSTRAR_NAVEGADOR=1 pytest -m ui     # ver la ventana (por defecto corre sin ventana)
NAVEGADOR=firefox pytest -m ui       # elegir: chrome, brave o firefox
```

## Casos de prueba

### UI (SauceDemo)

| Archivo | Qué verifica |
|---|---|
| `test_login.py` | Login con `standard_user` llega a `/inventory.html` con Products y Swag Labs. Login parametrizado con usuarios válidos. **Negativos**: usuario bloqueado, contraseña incorrecta, usuario inexistente, usuario vacío y contraseña vacía, cada uno con su mensaje de error. |
| `test_inventario.py` | Título, productos visibles, menú, filtro y carrito. Orden por precio (menor a mayor y al revés) y por nombre (A-Z y Z-A). |
| `test_carrito.py` | El contador sube a 1 y el producto aparece en el carrito con el mismo nombre y precio. |
| `test_checkout.py` | **Compra completa** para cada comprador del CSV: agrega sus productos, completa los datos, comprueba que el subtotal sea la suma de los precios y que total = subtotal + impuesto, y confirma la compra. **Negativos**: el formulario no avanza si falta nombre, apellido o código postal. |

### API (JSONPlaceholder)

| Archivo | Qué verifica |
|---|---|
| `test_posts.py` | `GET /posts/1` (200 y estructura), `GET /posts` (100 posts sin ids repetidos), filtro por usuario, **`GET` de un id inexistente (404)**, `POST` parametrizado desde JSON (201 y datos devueltos), `PUT` (200) y `DELETE` (200). |
| `test_flujos_encadenados.py` | Post → su autor → los posts del autor. Crear un post → traer a su autor. Posts de un usuario → comentarios del primero. |

JSONPlaceholder es una API de práctica: responde como una real pero no guarda cambios. Por eso un `POST` siempre devuelve el id 101 y los flujos encadenados usan datos que ya existen.

## Cómo agregar pruebas

- **Un caso más con los mismos pasos**: alcanza con sumar una fila al CSV o un objeto al JSON de `datos/`. El `id` es el nombre con el que aparece en el reporte.
- **Una página nueva**: crear una clase en `pages/` que herede de `BasePage`, con sus localizadores y métodos. Las pruebas llaman a esos métodos y no usan Selenium directamente.
- **Un endpoint nuevo**: usar la fixture `api` (`api.get`, `api.post`, `api.put`, `api.delete`) en un archivo de `tests/api/`.

## Cómo interpretar los reportes

### Reporte HTML (`reports/reporte.html`)

Se abre con cualquier navegador. Es un solo archivo, con las imágenes incluidas.

- **Arriba**: el resumen, con la cantidad de pruebas pasadas (*Passed*), fallidas (*Failed*), omitidas y con error, y la duración total. Cada estado es un filtro: por ejemplo, dejar marcado solo *Failed* para ver lo que falló.
- **Tabla**: una fila por prueba, con su resultado, su nombre (archivo, función y, si es parametrizada, el caso entre corchetes) y su duración. Las columnas se ordenan con un clic.
- **Detalle**: al hacer clic en una fila se ve lo que la prueba registró en el log (qué página abrió, qué escribió, qué petición hizo y con qué código respondió) y lo que imprimió.
- **Si una prueba de UI falla**: el detalle muestra el error de Pytest (qué se esperaba y qué llegó), la **captura de pantalla** del momento del fallo y un enlace a la URL donde estaba el navegador.

### Log (`reports/ejecucion.log`)

Un archivo de texto con una línea por paso: fecha y hora, nivel, quién lo registra (la página, el cliente de API o `pruebas`) y el mensaje. Cada prueba empieza con `INICIO` y termina con `RESULTADO PASÓ` o `RESULTADO FALLÓ`. Cuando falla, debajo está el detalle del error y la ruta de la captura. Para encontrar rápido los fallos: buscar `FALLÓ` o `ERROR`.

### Capturas (`reports/capturas/`)

Una imagen por prueba de UI fallida, con el nombre `AAAA-MM-DD_HH-MM-SS_<nombre-de-la-prueba>.png`.

### En GitHub Actions

Cada push ejecuta todas las pruebas (pestaña **Actions** del repositorio). Al final de cada ejecución, en **Artifacts**, se descarga `reporte-pruebas-<número>` con el reporte HTML, el log y las capturas. El artefacto se guarda aunque fallen pruebas.

## Anonimato de los commits

Hola, como estas? Hace más de diez años que evito publicar datos personales en GitHub, y prefiero no empezar ahora. 

Por eso este proyecto final figura a nombre de **Alumno Secreto** (`alumno.secreto@anon.local`), con un correo que no es personal. Esa identidad está configurada solo en esta carpeta y no cambia la de Git en el resto de la máquina.

Lo que había que aclarar ya está en las notas de AV: el profesor las vio. todo bien, saluditos
