"""
gestion_tickets.py
--------------------
Núcleo del sistema. Aquí se combinan todas las estructuras de datos
pedidas en el enunciado:

- Diccionario `tickets`        -> almacena los tickets usando su código como clave.
- Cola `cola_pendientes`       -> collections.deque, tickets pendientes en orden de llegada (FIFO).
- Conjunto `tickets_asignados` -> set con los códigos de tickets que ya tienen responsable.
- Listas                       -> se generan al vuelo (list(tickets.values())) para mostrar,
                                   filtrar y ordenar.
- Redis                        -> cada ticket se guarda como hash, el set de códigos
                                   como Redis set, y la cola como Redis list.
"""

from collections import deque
from modelo import Ticket, PRIORIDADES_VALIDAS, ESTADOS_VALIDOS
from gestion_usuarios import existe_usuario

# Diccionario: codigo -> Ticket
tickets = {}

# Cola FIFO de códigos de tickets pendientes (estructura: cola)
cola_pendientes = deque()

# Conjunto de códigos de tickets que ya tienen un responsable asignado
tickets_asignados = set()

# Orden numérico para ordenar por prioridad (alta primero)
ORDEN_PRIORIDAD = {"alta": 0, "media": 1, "baja": 2}


def _sincronizar_redis(r, ticket):
    """Actualiza el hash del ticket en Redis después de un cambio."""
    if not r:
        return
    try:
        r.hset(f"ticket:{ticket.codigo}", mapping=ticket.to_dict())
    except Exception:
        print("⚠ No se pudo sincronizar el ticket con Redis.")


def crear_ticket(codigo, titulo, descripcion, usuario_reporta, prioridad, r=None):
    """
    Crea un nuevo ticket, valida duplicados, existencia del usuario y
    prioridad válida. Al crearse, se agrega automáticamente a la cola
    de pendientes (dict + cola + Redis list).
    """
    if not codigo or not titulo or not usuario_reporta:
        print("✗ Código, título y usuario que reporta son obligatorios.")
        return False

    if codigo in tickets:
        print(f"✗ Ya existe un ticket con el código '{codigo}'.")
        return False

    if not existe_usuario(usuario_reporta):
        print(f"✗ El usuario '{usuario_reporta}' no existe. Regístrelo primero.")
        return False

    if prioridad not in PRIORIDADES_VALIDAS:
        print(f"✗ Prioridad inválida. Valores permitidos: {', '.join(PRIORIDADES_VALIDAS)}.")
        return False

    ticket = Ticket(codigo, titulo, descripcion, usuario_reporta, prioridad)
    tickets[codigo] = ticket
    cola_pendientes.append(codigo)  # se agrega automáticamente a la cola de espera

    if r:
        try:
            r.hset(f"ticket:{codigo}", mapping=ticket.to_dict())
            r.sadd("tickets:codigos", codigo)
            r.rpush("cola:pendientes", codigo)
        except Exception:
            print("⚠ El ticket se creó en memoria, pero no se pudo guardar en Redis.")

    print(f"✓ Ticket '{codigo}' creado y agregado a la cola de pendientes.")
    return True


def asignar_ticket(codigo, responsable, r=None):
    """
    Asigna un responsable a un ticket. Un ticket cerrado nunca puede
    volver a asignarse. Al asignarse, sale de la cola de pendientes y
    entra al set de tickets_asignados.
    """
    ticket = tickets.get(codigo)
    if not ticket:
        print(f"✗ No existe el ticket '{codigo}'.")
        return False

    if ticket.estado == "cerrado":
        print("✗ Un ticket cerrado no puede volver a ser asignado.")
        return False

    ticket.responsable = responsable
    ticket.estado = "en proceso"
    tickets_asignados.add(codigo)

    if codigo in cola_pendientes:
        cola_pendientes.remove(codigo)
        if r:
            try:
                r.lrem("cola:pendientes", 0, codigo)
            except Exception:
                pass

    _sincronizar_redis(r, ticket)
    print(f"✓ Ticket '{codigo}' asignado a {responsable}.")
    return True


def cambiar_estado(codigo, nuevo_estado, r=None):
    """Cambia el estado de un ticket, validando que sea un estado permitido."""
    ticket = tickets.get(codigo)
    if not ticket:
        print(f"✗ No existe el ticket '{codigo}'.")
        return False

    if nuevo_estado not in ESTADOS_VALIDOS:
        print(f"✗ Estado inválido. Valores permitidos: {', '.join(ESTADOS_VALIDOS)}.")
        return False

    if ticket.estado == "cerrado":
        print("✗ Un ticket cerrado no puede cambiar de estado.")
        return False

    ticket.estado = nuevo_estado
    _sincronizar_redis(r, ticket)
    print(f"✓ Ticket '{codigo}' cambió al estado '{nuevo_estado}'.")
    return True


def cerrar_ticket(codigo, r=None):
    """Cierra un ticket y lo saca de la cola y del set de asignados."""
    ticket = tickets.get(codigo)
    if not ticket:
        print(f"✗ No existe el ticket '{codigo}'.")
        return False

    ticket.estado = "cerrado"
    tickets_asignados.discard(codigo)
    if codigo in cola_pendientes:
        cola_pendientes.remove(codigo)

    _sincronizar_redis(r, ticket)
    print(f"✓ Ticket '{codigo}' cerrado.")
    return True


def atender_siguiente(r=None):
    """
    Saca (FIFO) el siguiente ticket de la cola de pendientes.
    Esto es lo que permite "continuar con el siguiente ticket pendiente"
    cuando uno termina.
    """
    if not cola_pendientes:
        print("✗ No hay tickets pendientes en la cola.")
        return None

    codigo = cola_pendientes.popleft()
    if r:
        try:
            r.lpop("cola:pendientes")
        except Exception:
            pass

    ticket = tickets[codigo]
    print(f"→ Atendiendo el siguiente ticket de la cola: [{codigo}] {ticket.titulo}")
    return ticket


def buscar_ticket(codigo):
    """Búsqueda directa por clave en el diccionario de tickets (O(1))."""
    if not codigo:
        print("✗ Debe ingresar un código para buscar.")
        return None

    ticket = tickets.get(codigo)
    if not ticket:
        print(f"✗ No se encontró ningún ticket con el código '{codigo}'.")
    return ticket


def filtrar_por_estado(estado):
    """Genera una lista (a partir del diccionario) filtrada por estado."""
    if not estado:
        print("✗ Debe indicar un estado para filtrar.")
        return []
    return [t for t in tickets.values() if t.estado == estado]


def ordenar_por_prioridad():
    """
    Devuelve una lista de tickets ordenada por prioridad (alta -> media -> baja)
    usando sorted() con una función key basada en ORDEN_PRIORIDAD.
    """
    lista = list(tickets.values())
    return sorted(lista, key=lambda t: ORDEN_PRIORIDAD.get(t.prioridad, 99))


def mostrar_tickets(lista=None):
    """Imprime una lista de tickets. Si no se pasa lista, muestra todos."""
    lista = lista if lista is not None else list(tickets.values())
    if not lista:
        print("No hay tickets para mostrar.")
        return
    for t in lista:
        print(t)


def mostrar_pendientes():
    """Muestra la cola de pendientes respetando el orden de llegada (FIFO)."""
    if not cola_pendientes:
        print("No hay tickets pendientes.")
        return
    print("Cola de tickets pendientes (orden de llegada):")
    for codigo in cola_pendientes:
        print(f"  {tickets[codigo]}")


def cargar_tickets_desde_redis(r):
    """Recupera todos los tickets guardados en Redis y reconstruye la cola y el set."""
    if not r:
        return
    try:
        codigos = r.smembers("tickets:codigos")
        for codigo in codigos:
            datos = r.hgetall(f"ticket:{codigo}")
            if not datos:
                continue
            tickets[codigo] = Ticket(
                datos["codigo"], datos["titulo"], datos["descripcion"],
                datos["usuario_reporta"], datos["prioridad"],
                datos["estado"], datos["responsable"] or None
            )
            if datos["responsable"]:
                tickets_asignados.add(codigo)

        # Reconstruir la cola en el mismo orden guardado en Redis
        cola_redis = r.lrange("cola:pendientes", 0, -1)
        cola_pendientes.clear()
        for codigo in cola_redis:
            cola_pendientes.append(codigo)
    except Exception:
        print("⚠ No se pudieron cargar los tickets desde Redis.")
