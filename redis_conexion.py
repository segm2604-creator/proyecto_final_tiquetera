"""
redis_conexion.py
------------------
Encargado de abrir la conexión con el servidor Redis.
Si Redis no está disponible, el sistema no debe romperse: debe avisar
al usuario y seguir funcionando solo en memoria (diccionarios/listas/colas
de Python), tal como pide el enunciado.

Las credenciales se leen de variables de entorno (para no dejar la
contraseña de Redis Cloud escrita en el código ni subirla a GitHub).
Si no existen esas variables, se usa localhost como valor por defecto.
"""

import os
import redis

try:
    from dotenv import load_dotenv
    load_dotenv()  # carga las variables definidas en el archivo .env, si existe
except ImportError:
    pass  # si no está instalado python-dotenv, simplemente se usan variables de entorno del sistema


def conectar_redis(host=None, port=None, db=0, username=None, password=None):
    """
    Intenta conectar con Redis (local o Redis Cloud). Devuelve el cliente
    si tiene éxito, o None si Redis no está disponible.
    """
    host = host or os.environ.get("REDIS_HOST", "localhost")
    port = port or int(os.environ.get("REDIS_PORT", 6379))
    username = username or os.environ.get("REDIS_USERNAME", "default")
    password = password or os.environ.get("REDIS_PASSWORD", None)

    try:
        cliente = redis.Redis(
            host=host, port=port, db=db,
            username=username if password else None,
            password=password,
            decode_responses=True,
        )
        cliente.ping()  # fuerza la conexión real, no solo la creación del objeto
        return cliente
    except redis.exceptions.ConnectionError:
        print("⚠ No fue posible conectar con Redis. El sistema seguirá funcionando "
              "en memoria, pero los datos no se guardarán de forma persistente.")
        return None
    except Exception as e:
        print(f"⚠ Error inesperado al conectar con Redis: {e}")
        return None
