"""Modelo Solicitud y reglas de transición. Responsable: Scarllys."""
from datetime import datetime

from .estado import Estado

# TODO: definir cómo representar las transiciones válidas (decisión de diseño tuya)


class Solicitud:
    def __init__(self, id, solicitante, tipo, descripcion, fecha_hora=None):
        # TODO: id, fecha_hora, solicitante, tipo, descripcion, estado inicial
        # TODO: nodo_lista (referencia al nodo en la lista de su estado actual)
        raise NotImplementedError

    def puede_pasar_a(self, nuevo_estado) -> bool:
        raise NotImplementedError


class ErrorSolicitud(Exception):
    """Base. TODO: subclases para ID inexistente, solicitud cerrada, transición no permitida."""
