"""
datos_prueba.py
-----------------
Carga datos de prueba mínimos: 5 usuarios y 8 tickets, cubriendo las
tres prioridades y los tres estados (incluyendo al menos un cerrado).
"""

from gestion_usuarios import registrar_usuario
from gestion_tickets import crear_ticket, asignar_ticket, cambiar_estado, cerrar_ticket


def cargar_datos_prueba(r=None):
    print("Cargando datos de prueba...\n")

    # 5 usuarios
    registrar_usuario("U001", "Ana Pérez", "ana.perez@correo.com", r)
    registrar_usuario("U002", "Luis Gómez", "luis.gomez@correo.com", r)
    registrar_usuario("U003", "María Rodríguez", "maria.rodriguez@correo.com", r)
    registrar_usuario("U004", "Carlos Sánchez", "carlos.sanchez@correo.com", r)
    registrar_usuario("U005", "Sofía Torres", "sofia.torres@correo.com", r)

    # 8 tickets con prioridades variadas
    crear_ticket("T001", "No enciende la impresora",
                 "La impresora del laboratorio no enciende.", "U001", "alta", r)
    crear_ticket("T002", "Correo no sincroniza",
                 "El correo institucional no sincroniza en el celular.", "U002", "media", r)
    crear_ticket("T003", "Solicitud de acceso a VPN",
                 "Se requiere acceso remoto a la red interna.", "U003", "baja", r)
    crear_ticket("T004", "Error al iniciar sesión",
                 "El sistema académico no permite iniciar sesión.", "U004", "alta", r)
    crear_ticket("T005", "Lentitud en el equipo",
                 "La computadora de la oficina está muy lenta.", "U005", "media", r)
    crear_ticket("T006", "Proyector sin señal",
                 "El proyector del aula 204 no recibe señal HDMI.", "U001", "media", r)
    crear_ticket("T007", "Cuenta bloqueada",
                 "La cuenta fue bloqueada tras varios intentos fallidos.", "U002", "alta", r)
    crear_ticket("T008", "Instalación de software",
                 "Se requiere instalar software estadístico en el laboratorio.", "U003", "baja", r)

    # Dejar algunos en proceso
    asignar_ticket("T001", "Soporte-Ivan", r)          # T001 -> en proceso
    asignar_ticket("T004", "Soporte-Karla", r)         # T004 -> en proceso

    # Cerrar al menos uno
    asignar_ticket("T007", "Soporte-Ivan", r)
    cerrar_ticket("T007", r)                           # T007 -> cerrado

    print("\n✓ Datos de prueba cargados: 5 usuarios y 8 tickets "
          "(T001 y T004 en proceso, T007 cerrado, el resto pendiente).\n")
