"""
gestion_usuarios.py
--------------------
Maneja el registro y consulta de usuarios.

Estructura principal: diccionario `usuarios`, donde la clave es la
identificación del usuario (id_usuario) y el valor es el objeto Usuario.
Usar un diccionario permite verificar existencia y buscar en O(1),
que es justo lo que se necesita para validar duplicados.
"""

from modelo import Usuario

# Diccionario: id_usuario -> Usuario
usuarios = {}


def registrar_usuario(id_usuario, nombre, correo, r=None):
    """
    Registra un nuevo usuario.
    Valida que los campos no estén vacíos y que la identificación no
    esté repetida. Si hay conexión a Redis, guarda el usuario también
    como hash y agrega su id al set 'usuarios:ids'.
    """
    if not id_usuario or not nombre or not correo:
        print("✗ Todos los campos (identificación, nombre, correo) son obligatorios.")
        return False

    if id_usuario in usuarios:
        print(f"✗ Ya existe un usuario con la identificación '{id_usuario}'.")
        return False

    usuario = Usuario(id_usuario, nombre, correo)
    usuarios[id_usuario] = usuario

    if r:
        try:
            r.hset(f"usuario:{id_usuario}", mapping=usuario.to_dict())
            r.sadd("usuarios:ids", id_usuario)
        except Exception:
            print("⚠ El usuario se registró en memoria, pero no se pudo guardar en Redis.")

    print(f"✓ Usuario '{nombre}' registrado correctamente.")
    return True


def existe_usuario(id_usuario):
    """Verifica si un usuario existe (búsqueda O(1) en diccionario)."""
    return id_usuario in usuarios


def cargar_usuarios_desde_redis(r):
    """Recupera todos los usuarios guardados en Redis y los carga en memoria."""
    if not r:
        return
    try:
        ids = r.smembers("usuarios:ids")
        for id_usuario in ids:
            datos = r.hgetall(f"usuario:{id_usuario}")
            if datos:
                usuarios[id_usuario] = Usuario(
                    datos["id_usuario"], datos["nombre"], datos["correo"]
                )
    except Exception:
        print("⚠ No se pudieron cargar los usuarios desde Redis.")
