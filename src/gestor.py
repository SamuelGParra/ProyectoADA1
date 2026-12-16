"""Orquesta árbol + 4 listas + contadores + pila. Responsable: Scarllys (con Samuel y Valentina)."""
from .arbol_rn import ArbolRN
from .lista_doble import ListaDoble
from .pila import Pila
from .estado import Estado


class GestorSolicitudes:
    def __init__(self):
        # TODO: árbol, una ListaDoble por estado, contadores por estado, pila de historial
        raise NotImplementedError

    def registrar(self, solicitud) -> bool:
        """Falla si el ID está duplicado."""
        raise NotImplementedError

    def consultar(self, id):
        raise NotImplementedError

    def cambiar_estado(self, id, nuevo_estado) -> None:
        """Valida transición, mueve el nodo entre listas, ajusta contadores, apila historial."""
        raise NotImplementedError

    def cancelar(self, id) -> None:
        raise NotImplementedError

    def siguiente_pendiente(self):
        """Política: orden de llegada (cabeza de la lista PENDIENTE)."""
        raise NotImplementedError

    def listar_por_estado(self, estado):
        raise NotImplementedError

    def listar_por_id(self):
        raise NotImplementedError

    def resumen(self) -> dict:
        raise NotImplementedError

    def deshacer(self) -> bool:
        raise NotImplementedError
