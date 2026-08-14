"""
pruebas.py
-----------
Ejecuta, en orden, todas las pruebas pedidas en el enunciado (punto 13)
e imprime el resultado de cada una. Esta salida es la que se usa como
evidencia de ejecución en el documento PDF.
"""

from redis_conexion import conectar_redis
from gestion_usuarios import registrar_usuario
from gestion_tickets import (
    crear_ticket, cola_pendientes, atender_siguiente, cambiar_estado,
    cerrar_ticket, buscar_ticket, filtrar_por_estado, ordenar_por_prioridad
)
from datos_prueba import cargar_datos_prueba


def linea(titulo):
    print("\n" + "-" * 60)
    print(titulo)
    print("-" * 60)


def ejecutar_pruebas():
    print("=" * 60)
    print("PRUEBAS DEL SISTEMA DE GESTIÓN DE TICKETS DE SOPORTE")
    print("=" * 60)

    r = conectar_redis()

    linea("Carga de datos de prueba (5 usuarios, 8 tickets)")
    cargar_datos_prueba(r)

    linea("1. Registro correcto de un usuario")
    registrar_usuario("U100", "Usuario de Prueba", "prueba@correo.com", r)

    linea("2. Intento de registrar un usuario repetido")
    registrar_usuario("U100", "Otro Nombre", "otro@correo.com", r)

    linea("3. Creación de un ticket")
    crear_ticket("T100", "Ticket de prueba", "Descripción de prueba", "U100", "media", r)

    linea("4. Intento de crear un ticket repetido")
    crear_ticket("T100", "Duplicado", "Descripción duplicada", "U100", "alta", r)

    linea("5. Ingreso de un ticket a la cola (verificación)")
    print(f"Cola de pendientes actual: {list(cola_pendientes)}")

    linea("6. Atención del siguiente ticket de la cola")
    atender_siguiente(r)

    linea("7. Cambio de estado")
    cambiar_estado("T002", "en proceso", r)

    linea("8. Cierre de un ticket")
    cerrar_ticket("T002", r)

    linea("9. Búsqueda por código")
    ticket = buscar_ticket("T002")
    if ticket:
        print(f"Encontrado: {ticket}")
    buscar_ticket("T999")  # código inexistente, para probar el mensaje de error

    linea("10. Filtrado por estado")
    cerrados = filtrar_por_estado("cerrado")
    print(f"Tickets cerrados: {[t.codigo for t in cerrados]}")

    linea("11. Ordenamiento por prioridad")
    ordenados = ordenar_por_prioridad()
    print([f"{t.codigo}({t.prioridad})" for t in ordenados])

    linea("12. Recuperación de información desde Redis")
    if r:
        try:
            datos = r.hgetall("ticket:T002")
            print(f"Datos recuperados de Redis para T002: {datos}")
        except Exception:
            print("⚠ No se pudo leer desde Redis.")
    else:
        print("⚠ Redis no está disponible: no se puede recuperar información persistente.")

    print("\n" + "=" * 60)
    print("FIN DE LAS PRUEBAS")
    print("=" * 60)


if __name__ == "__main__":
    ejecutar_pruebas()
