"""Lista doblemente enlazada genérica (cola FIFO y lista por estado). Responsable: Valentina."""


class NodoLista:
    __slots__ = ("dato", "ant", "sig", "lista")

    def __init__(self, dato):
        self.dato = dato
        self.ant = None
        self.sig = None
        self.lista = None  # lista a la que pertenece


class ListaDoble:
    def __init__(self):
        self._cabeza = None
        self._cola = None
        self._tamano = 0

    def agregar_final(self, dato) -> NodoLista:
        """Devuelve el nodo creado (el gestor lo guardará). O(1)."""
        nodo = NodoLista(dato)
        nodo.lista = self
        nodo.ant = self._cola
        if self._cola is None:
            self._cabeza = nodo
        else:
            self._cola.sig = nodo
        self._cola = nodo
        self._tamano += 1
        return nodo

    def quitar_primero(self):
        """Devuelve el dato, o None si está vacía. O(1)."""
        if self._cabeza is None:
            return None
        nodo = self._cabeza
        self.quitar_nodo(nodo)
        return nodo.dato

    def quitar_nodo(self, nodo) -> None:
        """Quita un nodo dado. O(1). Casos: cabeza, cola, medio, único."""
        if nodo.lista is not self:
            raise ValueError("el nodo no pertenece a esta lista")

        if nodo.ant is None:
            self._cabeza = nodo.sig
        else:
            nodo.ant.sig = nodo.sig

        if nodo.sig is None:
            self._cola = nodo.ant
        else:
            nodo.sig.ant = nodo.ant

        nodo.ant = nodo.sig = nodo.lista = None
        self._tamano -= 1

    def recorrer(self):
        """Devuelve los datos en orden. O(n)."""
        actual = self._cabeza
        while actual is not None:
            siguiente = actual.sig  # permite quitar el nodo actual al recorrer
            yield actual.dato
            actual = siguiente

    def tamano(self) -> int:
        return self._tamano