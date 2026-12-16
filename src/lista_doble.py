"""Lista doblemente enlazada genérica (cola FIFO y lista por estado). Responsable: Valentina."""


class NodoLista:
    __slots__ = ("dato", "ant", "sig")

    def __init__(self, dato):
        # TODO: inicializar campos
        raise NotImplementedError


class ListaDoble:
    def __init__(self):
        # TODO: cabeza, cola, tamaño
        raise NotImplementedError

    def agregar_final(self, dato) -> NodoLista:
        """Devuelve el nodo creado (el gestor lo guardará). O(1)."""
        raise NotImplementedError

    def quitar_primero(self):
        """Devuelve el dato, o None si está vacía. O(1)."""
        raise NotImplementedError

    def quitar_nodo(self, nodo) -> None:
        """Quita un nodo dado. O(1). Casos: cabeza, cola, medio, único."""
        raise NotImplementedError

    def recorrer(self):
        """Devuelve los datos en orden. O(n)."""
        raise NotImplementedError

    def tamano(self) -> int:
        raise NotImplementedError
