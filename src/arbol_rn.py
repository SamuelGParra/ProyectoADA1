"""Árbol rojinegro (clave = ID entero). Responsable: Samuel.

Sin borrado. Prohibido usar dict, sorted, bisect, etc.
"""

ROJO = True
NEGRO = False


class NodoRN:
    __slots__ = ("clave", "valor", "color", "izq", "der", "padre")

    def __init__(self, clave, valor):
        self.clave = clave
        self.valor = valor
        self.color = ROJO
        self.izq = None
        self.der = None
        self.padre = None


class ArbolRN:
    def __init__(self):
        self.raiz = None
        self._tamano = 0

    def insertar(self, clave, valor) -> bool:
        """Inserta. Devuelve False si la clave ya existe. Costo objetivo: O(log n)."""
        padre = None
        actual = self.raiz

        while actual is not None:
            padre = actual
            if clave == actual.clave:
                return False
            if clave < actual.clave:
                actual = actual.izq
            else:
                actual = actual.der

        nuevo = NodoRN(clave, valor)
        nuevo.padre = padre

        if padre is None:
            self.raiz = nuevo
        elif clave < padre.clave:
            padre.izq = nuevo
        else:
            padre.der = nuevo

        self._tamano += 1
        self._arreglar_insercion(nuevo)
        return True

    def _arreglar_insercion(self, nodo):
        """Casos: tío rojo, tío negro (triángulo / línea)."""
        while nodo.padre is not None and nodo.padre.color == ROJO:
            padre = nodo.padre
            abuelo = padre.padre

            if abuelo is None:
                raise RuntimeError(
                    "Invariante inválida: un nodo padre rojo no tiene abuelo"
                )

            if padre is abuelo.izq:
                tio = abuelo.der

                if tio is not None and tio.color == ROJO:
                    padre.color = NEGRO
                    tio.color = NEGRO
                    abuelo.color = ROJO
                    nodo = abuelo
                    continue

                if nodo is padre.der:
                    nodo = padre
                    self._rotar_izq(nodo)
                    padre = nodo.padre
                    abuelo = padre.padre

                padre.color = NEGRO
                abuelo.color = ROJO
                self._rotar_der(abuelo)
            else:
                tio = abuelo.izq

                if tio is not None and tio.color == ROJO:
                    padre.color = NEGRO
                    tio.color = NEGRO
                    abuelo.color = ROJO
                    nodo = abuelo
                    continue

                if nodo is padre.izq:
                    nodo = padre
                    self._rotar_der(nodo)
                    padre = nodo.padre
                    abuelo = padre.padre

                padre.color = NEGRO
                abuelo.color = ROJO
                self._rotar_izq(abuelo)

        self.raiz.color = NEGRO

    def _rotar_izq(self, nodo):
        derecha = nodo.der
        if derecha is None:
            raise RuntimeError(
                "No se puede rotar a la izquierda: el nodo no tiene hijo derecho"
            )

        nodo.der = derecha.izq
        if derecha.izq is not None:
            derecha.izq.padre = nodo

        derecha.padre = nodo.padre
        if nodo.padre is None:
            self.raiz = derecha
        elif nodo is nodo.padre.izq:
            nodo.padre.izq = derecha
        else:
            nodo.padre.der = derecha

        derecha.izq = nodo
        nodo.padre = derecha

    def _rotar_der(self, nodo):
        izquierda = nodo.izq
        if izquierda is None:
            raise RuntimeError(
                "No se puede rotar a la derecha: el nodo no tiene hijo izquierdo"
            )

        nodo.izq = izquierda.der
        if izquierda.der is not None:
            izquierda.der.padre = nodo

        izquierda.padre = nodo.padre
        if nodo.padre is None:
            self.raiz = izquierda
        elif nodo is nodo.padre.der:
            nodo.padre.der = izquierda
        else:
            nodo.padre.izq = izquierda

        izquierda.der = nodo
        nodo.padre = izquierda

    def buscar(self, clave):
        """Devuelve el valor o None. Costo objetivo: O(log n)."""
        actual = self.raiz
        while actual is not None:
            if clave == actual.clave:
                return actual.valor
            if clave < actual.clave:
                actual = actual.izq
            else:
                actual = actual.der
        return None

    def inorden(self):
        """Devuelve los valores ordenados por ID. Costo objetivo: O(n)."""
        valores = []
        pila = []
        actual = self.raiz

        while actual is not None or pila:
            while actual is not None:
                pila.append(actual)
                actual = actual.izq
            actual = pila.pop()
            valores.append(actual.valor)
            actual = actual.der

        return valores

    def tamano(self) -> int:
        return self._tamano

    def verificar_propiedades(self) -> bool:
        """Para pruebas: comprueba las 5 propiedades tras cada inserción."""
        if self.raiz is None:
            return self._tamano == 0

        if self.raiz.padre is not None:
            return False
        if self.raiz.color != NEGRO:
            return False

        # Recorrido que cuenta nodos. Si cuenta más de _tamano, hay un ciclo
        # o un nodo repetido: se corta en O(n) y evita un bucle infinito.
        nodos = 0
        pila = [self.raiz]
        while pila:
            nodo = pila.pop()
            nodos += 1
            if nodos > self._tamano:
                return False
            if nodo.izq is not None:
                pila.append(nodo.izq)
            if nodo.der is not None:
                pila.append(nodo.der)
        if nodos != self._tamano:
            return False

        def verificar(nodo, padre, minimo, maximo):
            if nodo is None:
                return 1

            if nodo.padre is not padre:
                return -1
            if padre is not None:
                es_hijo_izq = padre.izq is nodo
                es_hijo_der = padre.der is nodo
                if es_hijo_izq == es_hijo_der:
                    return -1

            if minimo is not None and nodo.clave <= minimo:
                return -1
            if maximo is not None and nodo.clave >= maximo:
                return -1

            if nodo.color not in (ROJO, NEGRO):
                return -1

            if nodo.color == ROJO:
                if nodo.izq is not None and nodo.izq.color == ROJO:
                    return -1
                if nodo.der is not None and nodo.der.color == ROJO:
                    return -1

            altura_izq = verificar(nodo.izq, nodo, minimo, nodo.clave)
            if altura_izq == -1:
                return -1
            altura_der = verificar(nodo.der, nodo, nodo.clave, maximo)
            if altura_der == -1:
                return -1
            if altura_izq != altura_der:
                return -1

            return altura_izq + (1 if nodo.color == NEGRO else 0)

        return verificar(self.raiz, None, None, None) != -1
