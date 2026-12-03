"""Peticiones encadenadas: cada paso usa un dato de la respuesta anterior."""


def test_post_autor_y_sus_publicaciones(api, datos_api):
    """Post -> autor -> posts del autor.

    1. GET /posts/1 y toma su userId.
    2. GET /users/{userId}: el autor existe y tiene la estructura esperada.
    3. GET /posts?userId={userId}: entre sus posts está el post del paso 1.
    """
    post = api.get("/posts/1").json()
    user_id = post["userId"]

    respuesta_usuario = api.get(f"/users/{user_id}")
    assert respuesta_usuario.status_code == 200
    usuario = respuesta_usuario.json()
    assert usuario["id"] == user_id
    for campo in datos_api["campos_usuario"]:
        assert campo in usuario, f"Falta {campo!r} en el usuario."
    assert "@" in usuario["email"]

    posts_del_autor = api.get("/posts", params={"userId": user_id}).json()
    assert post["id"] in [p["id"] for p in posts_del_autor]
    print(f"Autor del post 1: {usuario['name']} ({len(posts_del_autor)} posts)")


def test_crear_post_y_consultar_su_autor(api, datos_api):
    """Crea un post y usa el userId de la respuesta para traer al autor."""
    nuevo = datos_api["posts_nuevos"][1]
    creado = api.post("/posts", {k: v for k, v in nuevo.items() if k != "id"}).json()

    autor = api.get(f"/users/{creado['userId']}")

    assert autor.status_code == 200
    assert autor.json()["id"] == nuevo["userId"]


def test_comentarios_de_un_post(api):
    """Toma el primer post de un usuario y trae sus comentarios."""
    primer_post = api.get("/posts", params={"userId": 2}).json()[0]

    respuesta = api.get(f"/posts/{primer_post['id']}/comments")

    assert respuesta.status_code == 200
    comentarios = respuesta.json()
    assert comentarios, "El post no tiene comentarios."
    for comentario in comentarios:
        assert comentario["postId"] == primer_post["id"]
        assert "@" in comentario["email"]
