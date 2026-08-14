"""
modelo.py
---------
Define las estructuras base del sistema: las clases Usuario y Ticket,
y los conjuntos (set) de valores válidos para prioridad y estado.
Usar un set aquí garantiza que la validación sea O(1) y que no existan
valores duplicados o inventados.
"""

# Conjuntos de valores permitidos (estructura: set)
PRIORIDADES_VALIDAS = {"baja", "media", "alta"}
ESTADOS_VALIDOS = {"pendiente", "en proceso", "cerrado"}


class Usuario:
    """Representa a un usuario que puede reportar tickets."""

    def __init__(self, id_usuario, nombre, correo):
        self.id_usuario = id_usuario
        self.nombre = nombre
        self.correo = correo

    def to_dict(self):
        """Convierte el usuario a diccionario, listo para guardar en Redis (hash)."""
        return {
            "id_usuario": self.id_usuario,
            "nombre": self.nombre,
            "correo": self.correo,
        }

    def __str__(self):
        return f"[{self.id_usuario}] {self.nombre} <{self.correo}>"


class Ticket:
    """Representa un ticket de soporte."""

    def __init__(self, codigo, titulo, descripcion, usuario_reporta,
                 prioridad, estado="pendiente", responsable=None):
        self.codigo = codigo
        self.titulo = titulo
        self.descripcion = descripcion
        self.usuario_reporta = usuario_reporta
        self.prioridad = prioridad
        self.estado = estado
        self.responsable = responsable

    def to_dict(self):
        """Convierte el ticket a diccionario, listo para guardar en Redis (hash)."""
        return {
            "codigo": self.codigo,
            "titulo": self.titulo,
            "descripcion": self.descripcion,
            "usuario_reporta": self.usuario_reporta,
            "prioridad": self.prioridad,
            "estado": self.estado,
            "responsable": self.responsable or "",
        }

    def __str__(self):
        return (f"[{self.codigo}] {self.titulo} | prioridad: {self.prioridad} "
                f"| estado: {self.estado} | responsable: {self.responsable or '-'}")
