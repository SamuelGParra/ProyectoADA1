"""Pila de historial con nodos enlazados (NO usar list.append/pop). Responsable: Scarllys."""


class NodoPila:
    __slots__ = ("dato", "sig")

    def __init__(self, dato, sig=None):
        raise NotImplementedError


class Pila:
    def __init__(self):
        raise NotImplementedError

    def apilar(self, dato) -> None:
        raise NotImplementedError

    def desapilar(self):
        raise NotImplementedError

    def esta_vacia(self) -> bool:
        raise NotImplementedError

    def tamano(self) -> int:
        raise NotImplementedError
