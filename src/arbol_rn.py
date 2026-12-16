"""Árbol rojinegro (clave = ID entero). Responsable: Samuel.

Sin borrado. Prohibido usar dict, sorted, bisect, etc.
"""

ROJO = True
NEGRO = False


class NodoRN:
    __slots__ = ("clave", "valor", "color", "izq", "der", "padre")

    def __init__(self, clave, valor):
        # TODO: inicializar campos (¿de qué color nace un nodo nuevo? ¿y los hijos vacíos?)
        raise NotImplementedError


class ArbolRN:
    def __init__(self):
        # TODO: raíz y tamaño
        raise NotImplementedError

    def insertar(self, clave, valor) -> bool:
        """Inserta. Devuelve False si la clave ya existe. Costo objetivo: O(log n)."""
        raise NotImplementedError

    def _arreglar_insercion(self, nodo):
        """Casos: tío rojo, tío negro (triángulo / línea)."""
        raise NotImplementedError

    def _rotar_izq(self, nodo):
        raise NotImplementedError

    def _rotar_der(self, nodo):
        raise NotImplementedError

    def buscar(self, clave):
        """Devuelve el valor o None. Costo objetivo: O(log n)."""
        raise NotImplementedError

    def inorden(self):
        """Devuelve los valores ordenados por ID. Costo objetivo: O(n)."""
        raise NotImplementedError

    def tamano(self) -> int:
        raise NotImplementedError

    def verificar_propiedades(self) -> bool:
        """Para pruebas: comprueba las 5 propiedades tras cada inserción."""
        raise NotImplementedError
