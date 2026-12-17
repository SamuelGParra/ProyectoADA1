import unittest
from src.lista_doble import ListaDoble


class TestListaDoble(unittest.TestCase):
    def setUp(self):
        self.lista = ListaDoble()
        self.a, self.b, self.c = (self.lista.agregar_final(x) for x in "abc")

    def verificar(self, esperado):
        self.assertEqual(list(self.lista.recorrer()), esperado)
        self.assertEqual(self.lista.tamano(), len(esperado))
        # También revisa los enlaces hacia atrás
        nodo, atras = self.lista._cola, []
        while nodo is not None:
            atras.append(nodo.dato)
            nodo = nodo.ant
        self.assertEqual(atras, esperado[::-1])

    def test_quitar_cabeza(self):
        self.lista.quitar_nodo(self.a)
        self.verificar(["b", "c"])

    def test_quitar_cola(self):
        self.lista.quitar_nodo(self.c)
        self.verificar(["a", "b"])

    def test_quitar_medio(self):
        self.lista.quitar_nodo(self.b)
        self.verificar(["a", "c"])

    def test_quitar_unico(self):
        lista = ListaDoble()
        lista.quitar_nodo(lista.agregar_final("x"))
        self.assertEqual(list(lista.recorrer()), [])
        self.assertEqual(lista.tamano(), 0)
        lista.agregar_final("y")
        self.assertEqual(list(lista.recorrer()), ["y"])

    def test_lista_vacia(self):
        lista = ListaDoble()
        self.assertIsNone(lista.quitar_primero())
        self.assertEqual(lista.tamano(), 0)

    def test_fifo(self):
        salida = [self.lista.quitar_primero() for _ in range(3)]
        self.assertEqual(salida, ["a", "b", "c"])
        self.verificar([])

    def test_nodo_ajeno_o_ya_quitado(self):
        ajeno = ListaDoble().agregar_final("z")
        with self.assertRaises(ValueError):
            self.lista.quitar_nodo(ajeno)
        self.lista.quitar_nodo(self.b)
        with self.assertRaises(ValueError):
            self.lista.quitar_nodo(self.b)
        self.verificar(["a", "c"])


if __name__ == "__main__":
    unittest.main()