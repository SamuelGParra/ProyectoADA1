"""Pila de historial con nodos enlazados (NO usar list.append/pop). Responsable: Scarllys."""


class NodoPila:
    __slots__ = ("dato", "sig")

    def __init__(self, dato, sig=None):
        self.dato = dato
        self.sig = sig


class Pila:
    def __init__(self):
        self._cima = None
        self._tamano = 0

    def apilar(self, dato) -> None:
        """Inserta en la cima. O(1)."""
        self._cima = NodoPila(dato, self._cima)
        self._tamano += 1

    def desapilar(self):
        """Quita y devuelve la cima. Lanza IndexError si está vacía. O(1)."""
        if self._cima is None:
            raise IndexError("No se puede desapilar: la pila está vacía.")
        nodo = self._cima
        self._cima = nodo.sig
        self._tamano -= 1
        return nodo.dato

    def esta_vacia(self) -> bool:
        """True si no hay elementos. O(1)."""
        return self._cima is None

    def tamano(self) -> int:
        """Cantidad de elementos. O(1)."""
        return self._tamano

    def __len__(self) -> int:
        return self._tamano

    def __repr__(self):
        return f"Pila(tamano={self._tamano})"

    