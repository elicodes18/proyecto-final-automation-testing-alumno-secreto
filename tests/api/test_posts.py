"""CRUD de /posts en JSONPlaceholder: GET, POST, PUT y DELETE.

JSONPlaceholder es una API de práctica: responde como una real, pero no
guarda los cambios. Por eso un POST siempre devuelve el id 101.
"""

import pytest

from utils.configuracion import cargar_json, como_parametros

POSTS_NUEVOS = cargar_json("api_posts.json")["posts_nuevos"]
TIPOS = {"int": int, "str": str}


def validar_estructura_post(post, campos_post):
    """Comprueba que el post tenga todos los campos y con el tipo correcto."""
    for campo, tipo in campos_post.items():
        assert campo in post, f"Falta el campo {campo!r} en {post}"
        assert isinstance(post[campo], TIPOS[tipo]), (
            f"{campo!r} tenía que ser {tipo} y es {type(post[campo]).__name__}"
        )


def test_get_post_existente(api, datos_api):
    """GET /posts/1 responde 200, en JSON, con la estructura esperada."""
    respuesta = api.get("/posts/1")

    assert respuesta.status_code == 200
    assert "application/json" in respuesta.headers["Content-Type"]
    post = respuesta.json()
    validar_estructura_post(post, datos_api["campos_post"])
    assert post["id"] == 1
    assert post["title"].strip(), "El título vino vacío."


def test_get_lista_de_posts(api, datos_api):
    """GET /posts devuelve los 100 posts, todos con la misma estructura."""
    respuesta = api.get("/posts")

    assert respuesta.status_code == 200
    posts = respuesta.json()
    assert isinstance(posts, list)
    assert len(posts) == 100
    for post in posts:
        validar_estructura_post(post, datos_api["campos_post"])
    assert len({p["id"] for p in posts}) == 100, "Hay ids repetidos."


@pytest.mark.parametrize("user_id", [1, 4, 9])
def test_get_posts_filtrados_por_usuario(api, user_id):
    """GET /posts?userId=N devuelve solo los posts de ese usuario."""
    respuesta = api.get("/posts", params={"userId": user_id})

    assert respuesta.status_code == 200
    posts = respuesta.json()
    assert posts, f"El usuario {user_id} no tiene posts."
    assert all(p["userId"] == user_id for p in posts)


def test_get_post_inexistente_devuelve_404(api):
    """Escenario de error: un id que no existe responde 404 y cuerpo vacío."""
    respuesta = api.get("/posts/99999")

    assert respuesta.status_code == 404
    assert respuesta.json() == {}


@pytest.mark.parametrize("post_nuevo", como_parametros(POSTS_NUEVOS))
def test_post_crea_un_post(api, datos_api, post_nuevo):
    """POST /posts responde 201 y devuelve el post enviado con un id nuevo."""
    datos = {k: v for k, v in post_nuevo.items() if k != "id"}

    respuesta = api.post("/posts", datos)

    assert respuesta.status_code == 201
    creado = respuesta.json()
    validar_estructura_post(creado, datos_api["campos_post"])
    for campo, valor in datos.items():
        assert creado[campo] == valor, f"{campo!r} volvió distinto: {creado[campo]!r}"
    assert creado["id"] == 101, "JSONPlaceholder asigna siempre el id 101 a lo creado."


def test_put_actualiza_un_post(api):
    """PUT /posts/1 responde 200 y devuelve el post con los datos nuevos."""
    cambios = {"id": 1, "userId": 1, "title": "Título actualizado", "body": "Cuerpo actualizado"}

    respuesta = api.put("/posts/1", cambios)

    assert respuesta.status_code == 200
    assert respuesta.json() == cambios


def test_delete_elimina_un_post(api):
    """DELETE /posts/1 responde 200 con un objeto vacío."""
    respuesta = api.delete("/posts/1")

    assert respuesta.status_code == 200
    assert respuesta.json() == {}
