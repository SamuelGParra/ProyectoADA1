import unittest
from math import log2
from src.arbol_rn import ArbolRN, NodoRN, ROJO, NEGRO
 
 
class TestArbolRN(unittest.TestCase):
    def test_insertar_y_buscar(self):
        arbol = ArbolRN()
 
        self.assertTrue(arbol.insertar(10, "diez"))
        self.assertTrue(arbol.insertar(5, "cinco"))
        self.assertTrue(arbol.insertar(15, "quince"))
 
        self.assertEqual(arbol.buscar(10), "diez")
        self.assertEqual(arbol.buscar(5), "cinco")
        self.assertEqual(arbol.buscar(15), "quince")
        self.assertIsNone(arbol.buscar(99))
 
    def test_duplicado_rechazado(self):
        arbol = ArbolRN()
 
        self.assertTrue(arbol.insertar(7, "primero"))
        self.assertFalse(arbol.insertar(7, "segundo"))
        self.assertEqual(arbol.tamano(), 1)
        self.assertEqual(arbol.buscar(7), "primero")
 
    def test_inorden_ordenado(self):
        arbol = ArbolRN()
        valores = [20, 10, 30, 5, 15, 25, 35]
 
        for clave in valores:
            arbol.insertar(clave, clave * 10)
 
        self.assertEqual(arbol.inorden(), [50, 100, 150, 200, 250, 300, 350])
 
    def test_propiedades_tras_cada_insercion(self):
        arbol = ArbolRN()
 
        for clave in [50, 30, 70, 20, 40, 60, 80, 10, 25, 35, 45]:
            self.assertTrue(arbol.insertar(clave, clave))
            self.assertTrue(arbol.verificar_propiedades())
 
    def test_arbol_vacio_y_un_solo_nodo(self):
        arbol = ArbolRN()
 
        self.assertTrue(arbol.verificar_propiedades())
        self.assertEqual(arbol.tamano(), 0)
        self.assertEqual(arbol.inorden(), [])
        self.assertIsNone(arbol.buscar(10))
 
        self.assertTrue(arbol.insertar(10, "diez"))
        self.assertTrue(arbol.verificar_propiedades())
        self.assertEqual(arbol.raiz.clave, 10)
        self.assertEqual(arbol.raiz.color, NEGRO)
        self.assertEqual(arbol.tamano(), 1)
 
    def test_inserciones_que_requieren_cada_tipo_de_rotacion(self):
        for claves in ([30, 20, 10], [10, 20, 30], [30, 10, 20], [10, 30, 20]):
            with self.subTest(claves=claves):
                arbol = ArbolRN()
                for clave in claves:
                    self.assertTrue(arbol.insertar(clave, clave))
                    self.assertTrue(arbol.verificar_propiedades())
                self.assertEqual(arbol.inorden(), [10, 20, 30])
 
    def test_forma_exacta_de_insercion_10_20_30(self):
        arbol = ArbolRN()
        for clave in (10, 20, 30):
            arbol.insertar(clave, clave)
 
        self.assertEqual(arbol.raiz.clave, 20)
        self.assertEqual(arbol.raiz.color, NEGRO)
        self.assertEqual(arbol.raiz.izq.clave, 10)
        self.assertEqual(arbol.raiz.izq.color, ROJO)
        self.assertEqual(arbol.raiz.der.clave, 30)
        self.assertEqual(arbol.raiz.der.color, ROJO)
        self.assertTrue(arbol.verificar_propiedades())
 
    def test_rotaciones_con_subarboles_en_nodos_no_raiz(self):
        arbol = ArbolRN()
        raiz = NodoRN(50, 50)
        pivote_izq = NodoRN(20, 20)
        hijo_der = NodoRN(40, 40)
        subarbol_izq = NodoRN(30, 30)
        pivote_der = NodoRN(80, 80)
        hijo_izq = NodoRN(60, 60)
        subarbol_der = NodoRN(70, 70)
 
        arbol.raiz = raiz
        raiz.izq = pivote_izq
        pivote_izq.padre = raiz
        pivote_izq.der = hijo_der
        hijo_der.padre = pivote_izq
        hijo_der.izq = subarbol_izq
        subarbol_izq.padre = hijo_der
        raiz.der = pivote_der
        pivote_der.padre = raiz
        pivote_der.izq = hijo_izq
        hijo_izq.padre = pivote_der
        hijo_izq.der = subarbol_der
        subarbol_der.padre = hijo_izq
        arbol._tamano = 7
 
        arbol._rotar_izq(pivote_izq)
        self.assertIs(raiz.izq, hijo_der)
        self.assertIs(hijo_der.padre, raiz)
        self.assertIs(hijo_der.izq, pivote_izq)
        self.assertIs(pivote_izq.padre, hijo_der)
        self.assertIs(pivote_izq.der, subarbol_izq)
        self.assertIs(subarbol_izq.padre, pivote_izq)
 
        arbol._rotar_der(pivote_der)
        self.assertIs(raiz.der, hijo_izq)
        self.assertIs(hijo_izq.padre, raiz)
        self.assertIs(hijo_izq.der, pivote_der)
        self.assertIs(pivote_der.padre, hijo_izq)
        self.assertIs(pivote_der.izq, subarbol_der)
        self.assertIs(subarbol_der.padre, pivote_der)
 
    def test_insercion_ascendente_hasta_cien(self):
        arbol = ArbolRN()
 
        for clave in range(1, 101):
            with self.subTest(clave=clave):
                self.assertTrue(arbol.insertar(clave, clave))
                self.assertTrue(arbol.verificar_propiedades())
 
        self.assertEqual(arbol.inorden(), list(range(1, 101)))
 
    def test_insercion_descendente_de_cien_a_uno(self):
        arbol = ArbolRN()
 
        for clave in range(100, 0, -1):
            with self.subTest(clave=clave):
                self.assertTrue(arbol.insertar(clave, clave))
                self.assertTrue(arbol.verificar_propiedades())
 
        self.assertEqual(arbol.inorden(), list(range(1, 101)))
 
    def test_insercion_mezclada_fija(self):
        # 101 es primo y 37 no es múltiplo de 101: (i * 37) % 101 recorre
        # las claves 1..100 sin repetir, en un orden desordenado pero fijo.
        claves = [(i * 37) % 101 for i in range(1, 101)]
        self.assertEqual(len(set(claves)), 100)
 
        arbol = ArbolRN()
        for clave in claves:
            with self.subTest(clave=clave):
                self.assertTrue(arbol.insertar(clave, clave))
                self.assertTrue(arbol.verificar_propiedades())
 
        self.assertEqual(arbol.tamano(), 100)
        self.assertEqual(arbol.inorden(), list(range(1, 101)))
 
    def test_altura_con_muchas_claves_es_logaritmica(self):
        arbol = ArbolRN()
        cantidad = 2048
 
        for clave in range(cantidad):
            self.assertTrue(arbol.insertar(clave, clave))
 
        def altura(nodo):
            if nodo is None:
                return 0
            return 1 + max(altura(nodo.izq), altura(nodo.der))
 
        self.assertTrue(arbol.verificar_propiedades())
        self.assertLess(altura(arbol.raiz), 2 * log2(arbol.tamano() + 1))
 
    def test_rotaciones_invalidas_muestran_error(self):
        arbol = ArbolRN()
        arbol.insertar(10, "diez")
        arbol.insertar(5, "cinco")
 
        with self.assertRaises(RuntimeError):
            arbol._rotar_izq(arbol.raiz.izq)
 
        with self.assertRaises(RuntimeError):
            arbol._rotar_der(arbol.raiz.izq)
 
    def test_detecta_padre_inexistente_en_nodo_no_raiz(self):
        arbol = ArbolRN()
        arbol.insertar(10, "diez")
        arbol.insertar(5, "cinco")
 
        arbol.raiz.izq.padre = None
 
        self.assertFalse(arbol.verificar_propiedades())
 
    def test_detecta_hijo_sin_relacion_inversa_con_padre(self):
        arbol = ArbolRN()
        arbol.insertar(10, "diez")
        arbol.insertar(5, "cinco")
        arbol.insertar(15, "quince")
 
        arbol.raiz.izq.padre = arbol.raiz.der
 
        self.assertFalse(arbol.verificar_propiedades())
 
    def test_detecta_referencias_ciclicas_o_duplicadas(self):
        arbol = ArbolRN()
        arbol.insertar(10, "diez")
        arbol.insertar(5, "cinco")
        arbol.insertar(15, "quince")
 
        arbol.raiz.der = arbol.raiz.izq
 
        self.assertFalse(arbol.verificar_propiedades())
 
    def test_detecta_ciclo_real_sin_colgarse(self):
        arbol = ArbolRN()
        arbol.insertar(10, "diez")
        arbol.insertar(5, "cinco")
        arbol.insertar(15, "quince")
 
        # El hijo izquierdo apunta de vuelta a la raíz: el recorrido
        # nunca terminaría sin el tope por _tamano.
        arbol.raiz.izq.izq = arbol.raiz
 
        self.assertFalse(arbol.verificar_propiedades())
 
    def test_detecta_raiz_roja(self):
        arbol = ArbolRN()
        arbol.insertar(10, "diez")
        self.assertTrue(arbol.verificar_propiedades())
 
        arbol.raiz.color = ROJO
 
        self.assertFalse(arbol.verificar_propiedades())
 
    def test_detecta_color_invalido(self):
        arbol = ArbolRN()
        arbol.insertar(10, "diez")
        arbol.insertar(5, "cinco")
        self.assertTrue(arbol.verificar_propiedades())
 
        # Un valor que no es ROJO ni NEGRO, en un nodo que no es la raíz.
        arbol.raiz.izq.color = "azul"
 
        self.assertFalse(arbol.verificar_propiedades())
 
    def test_detecta_dos_rojos_seguidos(self):
        arbol = ArbolRN()
        for clave in (10, 5, 15):
            arbol.insertar(clave, clave)
        self.assertTrue(arbol.verificar_propiedades())
 
        # Se cuelga a mano un nodo rojo bajo el 5, que ya es rojo.
        # Las alturas negras siguen iguales: solo se rompe la propiedad 4.
        nieto = NodoRN(1, 1)
        nieto.padre = arbol.raiz.izq
        arbol.raiz.izq.izq = nieto
        arbol._tamano += 1
 
        self.assertEqual(arbol.raiz.izq.color, ROJO)
        self.assertEqual(nieto.color, ROJO)
        self.assertFalse(arbol.verificar_propiedades())
 
    def test_detecta_distinta_cantidad_de_negros_por_camino(self):
        arbol = ArbolRN()
        for clave in (10, 5, 15):
            arbol.insertar(clave, clave)
        self.assertTrue(arbol.verificar_propiedades())
 
        # Sin dos rojos seguidos: solo se rompe la propiedad 5.
        arbol.raiz.izq.color = NEGRO
 
        self.assertFalse(arbol.verificar_propiedades())
 
    def test_detecta_orden_bst_invalido(self):
        arbol = ArbolRN()
        arbol.insertar(10, "diez")
        arbol.insertar(5, "cinco")
 
        arbol.raiz.izq.clave = arbol.raiz.clave
 
        self.assertFalse(arbol.verificar_propiedades())
 
    def test_detecta_tamano_incorrecto(self):
        arbol = ArbolRN()
        arbol.insertar(10, "diez")
        arbol._tamano += 1
 
        self.assertFalse(arbol.verificar_propiedades())
 
 
    def test_detecta_raiz_con_padre(self):
        arbol = ArbolRN()
        arbol.insertar(10, "diez")
        self.assertTrue(arbol.verificar_propiedades())
 
        arbol.raiz.padre = NodoRN(99, 99)
 
        self.assertFalse(arbol.verificar_propiedades())
 
    def test_detecta_orden_bst_invalido_en_subarbol_derecho(self):
        arbol = ArbolRN()
        for clave in (10, 5, 15):
            arbol.insertar(clave, clave)
        self.assertTrue(arbol.verificar_propiedades())
 
        # El hijo derecho queda menor que la raíz.
        arbol.raiz.der.clave = 3
 
        self.assertFalse(arbol.verificar_propiedades())
 
    def test_detecta_dos_rojos_seguidos_por_la_derecha(self):
        arbol = ArbolRN()
        for clave in (10, 5, 15):
            arbol.insertar(clave, clave)
        self.assertTrue(arbol.verificar_propiedades())
 
        nieto = NodoRN(20, 20)
        nieto.padre = arbol.raiz.der
        arbol.raiz.der.der = nieto
        arbol._tamano += 1
 
        self.assertEqual(arbol.raiz.der.color, ROJO)
        self.assertEqual(nieto.color, ROJO)
        self.assertFalse(arbol.verificar_propiedades())
 
 
if __name__ == "__main__":
    unittest.main()
 