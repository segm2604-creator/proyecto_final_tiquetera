# Proyecto Final — Sistema de Gestión de Tickets de Soporte

Sistema de consola en Python para registrar usuarios, crear tickets de soporte,
administrar una cola de pendientes, asignar y cerrar tickets, y persistir la
información en Redis.

## Estructura del proyecto

```
proyecto_final_tiquetera/
├── modelo.py            # Clases Usuario y Ticket, catálogos de valores válidos
├── redis_conexion.py    # Conexión a Redis con manejo de errores
├── gestion_usuarios.py  # Registro y consulta de usuarios (diccionario)
├── gestion_tickets.py   # CRUD de tickets, cola, set de asignados, filtros, orden
├── datos_prueba.py      # Carga 5 usuarios y 8 tickets de prueba
├── pruebas.py           # Ejecuta las pruebas requeridas por el enunciado
├── main.py               # Menú interactivo (punto de entrada)
├── requirements.txt      # Dependencias (redis-py)
└── README.md
```

## Estructuras de datos utilizadas

| Estructura   | Dónde se usa                          | Para qué |
|--------------|----------------------------------------|----------|
| Diccionario  | `usuarios`, `tickets`                  | Acceso y validación de duplicados en O(1) usando id/código como clave |
| Cola (deque) | `cola_pendientes`                      | Atender tickets en orden de llegada (FIFO) |
| Conjunto     | `tickets_asignados`, `PRIORIDADES_VALIDAS`, `ESTADOS_VALIDOS` | Valores únicos y validación rápida |
| Lista        | Resultado de `filtrar_por_estado()` y `ordenar_por_prioridad()` | Mostrar, filtrar y ordenar tickets |
| Redis        | hash `usuario:{id}`, hash `ticket:{codigo}`, set `usuarios:ids`, set `tickets:codigos`, list `cola:pendientes` | Persistencia de toda la información |

## Requisitos

- Python 3.9+
- Una instancia de Redis. Puede ser:
  - Un servidor Redis local (`localhost:6379`), o
  - Una base de datos gratuita en **Redis Cloud** (redis.io/try-free), usada
    para esta presentación.
  - Si no hay ninguna disponible, el sistema funciona igual, solo en memoria,
    y lo indica con un mensaje.

## Instalación

```bash
cd proyecto_final_tiquetera
pip install -r requirements.txt
```

### Configurar la conexión a Redis Cloud

1. Copia `.env.example` como `.env`:
   ```bash
   cp .env.example .env
   ```
2. En el panel de Redis Cloud, entra a la base de datos y copia el
   **Public endpoint** (host y puerto) y la contraseña.
3. Completa `.env` con esos datos:
   ```
   REDIS_HOST=redis-XXXXX.c1.us-east-1-2.ec2.redns.redis-cloud.com
   REDIS_PORT=XXXXX
   REDIS_USERNAME=default
   REDIS_PASSWORD=tu_password
   ```
4. El archivo `.env` está en `.gitignore`: nunca se sube a GitHub.

## Uso

Ejecutar el menú interactivo:

```bash
python3 main.py
```

Ejecutar las pruebas automáticas del punto 13 del enunciado:

```bash
python3 pruebas.py
```

## Notas

- Si no hay datos guardados en Redis ni en memoria al iniciar `main.py`,
  el sistema carga automáticamente los datos de prueba (5 usuarios, 8 tickets).
- Los tickets cerrados no pueden volver a asignarse ni cambiar de estado.
- Los tickets nuevos se agregan automáticamente a la cola de pendientes.
