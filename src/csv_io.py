"""Lectura/escritura CSV. Responsable: Juan.

Formato (documentar en README):
id,fecha_hora,solicitante,tipo,descripcion,estado
"""


def cargar_csv(ruta, gestor):
    """Devuelve (cargadas, errores). No debe caerse con líneas mal formadas."""
    raise NotImplementedError


def guardar_csv(ruta, gestor):
    raise NotImplementedError