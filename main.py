"""
main.py
--------
Punto de entrada del sistema. Conecta con Redis (si está disponible),
carga datos previos o de prueba, y presenta el menú interactivo.
"""

from redis_conexion import conectar_redis
from gestion_usuarios import registrar_usuario, cargar_usuarios_desde_redis, usuarios
from gestion_tickets import (
    crear_ticket, mostrar_tickets, mostrar_pendientes, buscar_ticket,
    asignar_ticket, cambiar_estado, cerrar_ticket, atender_siguiente,
    filtrar_por_estado, ordenar_por_prioridad, cargar_tickets_desde_redis, tickets
)
from datos_prueba import cargar_datos_prueba


MENU = """
========== SISTEMA DE TICKETS DE SOPORTE ==========
 1. Registrar usuario
 2. Crear ticket
 3. Mostrar todos los tickets
 4. Mostrar tickets pendientes
 5. Buscar ticket por código
 6. Asignar ticket para atención
 7. Cambiar estado de un ticket
 8. Cerrar ticket
 9. Atender siguiente ticket de la cola
10. Filtrar tickets por estado
11. Ordenar tickets por prioridad
12. Recargar datos desde Redis
 0. Salir
=====================================================
"""


def menu():
    r = conectar_redis()
    if r:
        print("✓ Conectado a Redis.")
        cargar_usuarios_desde_redis(r)
        cargar_tickets_desde_redis(r)
    else:
        print("⚠ Trabajando sin conexión a Redis (solo en memoria).")

    # Si no hay nada cargado (ni en memoria ni en Redis), se cargan datos de prueba
    if not usuarios and not tickets:
        cargar_datos_prueba(r)

    while True:
        print(MENU)
        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            id_usuario = input("Identificación: ").strip()
            nombre = input("Nombre: ").strip()
            correo = input("Correo: ").strip()
            registrar_usuario(id_usuario, nombre, correo, r)

        elif opcion == "2":
            codigo = input("Código del ticket: ").strip()
            titulo = input("Título: ").strip()
            descripcion = input("Descripción: ").strip()
            usuario_reporta = input("ID del usuario que reporta: ").strip()
            prioridad = input("Prioridad (baja/media/alta): ").strip().lower()
            crear_ticket(codigo, titulo, descripcion, usuario_reporta, prioridad, r)

        elif opcion == "3":
            mostrar_tickets()

        elif opcion == "4":
            mostrar_pendientes()

        elif opcion == "5":
            codigo = input("Código a buscar: ").strip()
            ticket = buscar_ticket(codigo)
            if ticket:
                mostrar_tickets([ticket])

        elif opcion == "6":
            codigo = input("Código del ticket: ").strip()
            responsable = input("Responsable: ").strip()
            asignar_ticket(codigo, responsable, r)

        elif opcion == "7":
            codigo = input("Código del ticket: ").strip()
            estado = input("Nuevo estado (pendiente/en proceso/cerrado): ").strip().lower()
            cambiar_estado(codigo, estado, r)

        elif opcion == "8":
            codigo = input("Código del ticket a cerrar: ").strip()
            cerrar_ticket(codigo, r)

        elif opcion == "9":
            atender_siguiente(r)

        elif opcion == "10":
            estado = input("Estado a filtrar (pendiente/en proceso/cerrado): ").strip().lower()
            resultado = filtrar_por_estado(estado)
            mostrar_tickets(resultado)

        elif opcion == "11":
            resultado = ordenar_por_prioridad()
            mostrar_tickets(resultado)

        elif opcion == "12":
            cargar_usuarios_desde_redis(r)
            cargar_tickets_desde_redis(r)
            print("✓ Datos recargados desde Redis.")

        elif opcion == "0":
            print("Saliendo del sistema. ¡Hasta luego!")
            break

        else:
            print("✗ Opción inválida, intente de nuevo.")


if __name__ == "__main__":
    menu()
