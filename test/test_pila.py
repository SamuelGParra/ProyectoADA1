import unittest

from src.pila import Pila


class TestPila(unittest.TestCase):

    def setUp(self):
        self.p = Pila()

    # ---------- Casos normales ----------

    def test_pila_vacia_al_inicio(self):
        self.assertTrue(self.p.esta_vacia())
        self.assertEqual(self.p.tamano(), 0)

    def test_apilar_y_tamano(self):
        self.p.apilar(10)
        self.p.apilar(20)
        self.p.apilar(30)
        self.assertEqual(self.p.tamano(), 3)
        self.assertFalse(self.p.esta_vacia())

    def test_desapilar_orden_lifo(self):
        """La pila saca lo último que entró (LIFO)."""
        self.p.apilar(1)
        self.p.apilar(2)
        self.p.apilar(3)
        self.assertEqual(self.p.desapilar(), 3)
        self.assertEqual(self.p.desapilar(), 2)
        self.assertEqual(self.p.desapilar(), 1)

    def test_tamano_disminuye_al_desapilar(self):
        self.p.apilar("a")
        self.p.apilar("b")
        self.assertEqual(self.p.tamano(), 2)
        self.p.desapilar()
        self.assertEqual(self.p.tamano(), 1)
        self.p.desapilar()
        self.assertEqual(self.p.tamano(), 0)
        self.assertTrue(self.p.esta_vacia())

    # ---------- Casos límite ----------

    def test_un_solo_elemento(self):
        self.p.apilar("unico")
        self.assertEqual(self.p.tamano(), 1)
        self.assertEqual(self.p.desapilar(), "unico")
        self.assertTrue(self.p.esta_vacia())

    def test_apilar_y_desapilar_varias_veces(self):
        """Alternar apilar/desapilar mantiene el tamaño correcto."""
        self.p.apilar(1)
        self.assertEqual(self.p.desapilar(), 1)
        self.p.apilar(2)
        self.p.apilar(3)
        self.assertEqual(self.p.desapilar(), 3)
        self.p.apilar(4)
        self.assertEqual(self.p.desapilar(), 4)
        self.assertEqual(self.p.desapilar(), 2)
        self.assertTrue(self.p.esta_vacia())

    def test_apilar_none(self):
        """La pila puede guardar None como dato válido."""
        self.p.apilar(None)
        self.assertEqual(self.p.tamano(), 1)
        self.assertIsNone(self.p.desapilar())
        self.assertTrue(self.p.esta_vacia())

    def test_datos_variados(self):
        """Acepta cualquier tipo de dato (dict, str, int, objetos)."""
        evento = {"tipo": "CAMBIO_ESTADO", "id": "S-001"}
        self.p.apilar(evento)
        self.p.apilar("texto")
        self.p.apilar(42)
        self.assertEqual(self.p.desapilar(), 42)
        self.assertEqual(self.p.desapilar(), "texto")
        self.assertEqual(self.p.desapilar(), evento)

    # ---------- Casos de error ----------

    def test_desapilar_vacia_lanza_index_error(self):
        with self.assertRaises(IndexError):
            self.p.desapilar()

    def test_desapilar_vacia_despues_de_vaciar(self):
        self.p.apilar(1)
        self.p.desapilar()
        with self.assertRaises(IndexError):
            self.p.desapilar()

    # ---------- Verificación de que no usa list.append/pop ----------

    def test_no_usa_lista_interna(self):
        """La pila usa nodos enlazados, no una list de Python."""
        self.p.apilar(1)
        self.p.apilar(2)
        # No debe existir un atributo que sea una list con los datos
        for attr_name, attr_val in vars(self.p).items():
            self.assertNotIsInstance(
                attr_val, list,
                f"El atributo {attr_name} es una list; la pila debe usar nodos enlazados"
            )

    def test_len_es_tamano(self):
        self.p.apilar(1)
        self.p.apilar(2)
        self.assertEqual(len(self.p), 2)
        self.p.desapilar()
        self.assertEqual(len(self.p), 1)


if __name__ == "__main__":
    unittest.main()