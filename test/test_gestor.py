import unittest

from src.estado import Estado
from src.errores import (
    IdDuplicadoError,
    SolicitudNoExisteError,
    NoHayPendientesError,
    SolicitudCerradaError,
    TransicionNoPermitidaError,
)
from src.gestor import GestorSolicitudes
from src.solicitud import Solicitud


class TestGestor(unittest.TestCase):

    def setUp(self):
        """Crea un gestor limpio y dos solicitudes base para cada test."""
        self.g = GestorSolicitudes()
        self.s1 = Solicitud("S-001", "Ana", "Conectividad", "Sin WiFi")
        self.s2 = Solicitud("S-002", "Luis", "Software", "Instalar Office")
        self.g.registrar(self.s1)
        self.g.registrar(self.s2)

    # ---------- Transiciones válidas ----------

    def test_transiciones_validas(self):
        """PENDIENTE -> EN_ATENCION -> RESUELTA debe funcionar."""
        self.g.cambiar_estado("S-001", Estado.EN_ATENCION)
        self.assertEqual(self.g.consultar("S-001").estado, Estado.EN_ATENCION)
        self.g.cambiar_estado("S-001", Estado.RESUELTA)
        self.assertEqual(self.g.consultar("S-001").estado, Estado.RESUELTA)

    def test_cancelar_pendiente(self):
        """PENDIENTE -> CANCELADA debe funcionar."""
        self.g.cancelar("S-001")
        self.assertEqual(self.g.consultar("S-001").estado, Estado.CANCELADA)

    def test_cancelar_en_atencion(self):
        """EN_ATENCION -> CANCELADA debe funcionar."""
        self.g.cambiar_estado("S-001", Estado.EN_ATENCION)
        self.g.cancelar("S-001")
        self.assertEqual(self.g.consultar("S-001").estado, Estado.CANCELADA)

    # ---------- Transiciones inválidas ----------

    def test_transicion_invalida(self):
        """PENDIENTE -> RESUELTA no está permitido."""
        with self.assertRaises(TransicionNoPermitidaError):
            self.g.cambiar_estado("S-001", Estado.RESUELTA)

    def test_transicion_invalida_en_atencion_a_pendiente(self):
        """EN_ATENCION -> PENDIENTE no está permitido en el flujo normal."""
        self.g.cambiar_estado("S-001", Estado.EN_ATENCION)
        with self.assertRaises(TransicionNoPermitidaError):
            self.g.cambiar_estado("S-001", Estado.PENDIENTE)

    # ---------- Solicitud cerrada ----------

    def test_solicitud_cerrada(self):
        """Una solicitud RESUELTA no admite más cambios."""
        self.g.cambiar_estado("S-001", Estado.EN_ATENCION)
        self.g.cambiar_estado("S-001", Estado.RESUELTA)
        with self.assertRaises(SolicitudCerradaError):
            self.g.cambiar_estado("S-001", Estado.EN_ATENCION)

    def test_cancelar_resuelta_falla(self):
        """No se puede cancelar una solicitud ya resuelta."""
        self.g.cambiar_estado("S-001", Estado.EN_ATENCION)
        self.g.cambiar_estado("S-001", Estado.RESUELTA)
        with self.assertRaises(SolicitudCerradaError):
            self.g.cancelar("S-001")

    def test_cancelar_cancelada_falla(self):
        """Una solicitud CANCELADA es terminal; no admite cambios."""
        self.g.cancelar("S-001")
        with self.assertRaises(SolicitudCerradaError):
            self.g.cambiar_estado("S-001", Estado.EN_ATENCION)

    # ---------- ID inexistente y duplicado ----------

    def test_id_inexistente(self):
        """Consultar/cambiar/cancelar un ID que no existe lanza error."""
        with self.assertRaises(SolicitudNoExisteError):
            self.g.consultar("NO-EXISTE")
        with self.assertRaises(SolicitudNoExisteError):
            self.g.cambiar_estado("NO-EXISTE", Estado.EN_ATENCION)
        with self.assertRaises(SolicitudNoExisteError):
            self.g.cancelar("NO-EXISTE")

    def test_id_duplicado(self):
        """Registrar dos veces el mismo ID lanza IdDuplicadoError."""
        s_dup = Solicitud("S-001", "Otra", "Equipo", "Duplicada")
        with self.assertRaises(IdDuplicadoError):
            self.g.registrar(s_dup)

    # ---------- Siguiente pendiente (FIFO) ----------

    def test_siguiente_pendiente_fifo(self):
        """El siguiente pendiente es el primero que llegó."""
        s = self.g.siguiente_pendiente()
        self.assertEqual(s.id, "S-001")
        self.assertEqual(s.estado, Estado.EN_ATENCION)
        s2 = self.g.siguiente_pendiente()
        self.assertEqual(s2.id, "S-002")

    def test_siguiente_pendiente_sin_pendientes(self):
        """Si no hay pendientes, lanza NoHayPendientesError."""
        self.g.siguiente_pendiente()   # S-001
        self.g.siguiente_pendiente()   # S-002
        with self.assertRaises(NoHayPendientesError):
            self.g.siguiente_pendiente()

    def test_siguiente_pendiente_salta_canceladas(self):
        """Si la primera pendiente fue cancelada, se salta y atiende la siguiente."""
        self.g.cancelar("S-001")
        s = self.g.siguiente_pendiente()
        self.assertEqual(s.id, "S-002")

    # ---------- Contadores y resumen ----------

    def test_contadores_consistentes(self):
        """El resumen (contadores incrementales) coincide con contar por recorrido."""
        self.g.cambiar_estado("S-001", Estado.EN_ATENCION)
        self.g.cancelar("S-002")
        resumen = self.g.resumen()
        self.assertEqual(resumen["total"], 2)
        self.assertEqual(resumen["por_estado"][Estado.EN_ATENCION], 1)
        self.assertEqual(resumen["por_estado"][Estado.CANCELADA], 1)
        self.assertEqual(resumen["por_estado"][Estado.PENDIENTE], 0)
        self.assertEqual(resumen["por_estado"][Estado.RESUELTA], 0)

        # Verificación cruzada contra contar_por_estado (O(n) en tests)
        conteo_real = Solicitud.contar_por_estado(self.g.listar_por_id())
        self.assertEqual(resumen["por_estado"], conteo_real)

    # ---------- Listados ----------

    def test_listar_por_id_ordenado(self):
        """listar_por_id devuelve las solicitudes en orden ascendente de ID."""
        s3 = Solicitud("S-000", "Cero", "Equipo", "Antes de todos")
        self.g.registrar(s3)
        ids = [s.id for s in self.g.listar_por_id()]
        self.assertEqual(ids, ["S-000", "S-001", "S-002"])

    def test_listar_por_estado(self):
        """listar_por_estado filtra correctamente por estado."""
        self.g.cambiar_estado("S-001", Estado.EN_ATENCION)
        pendientes = self.g.listar_por_estado(Estado.PENDIENTE)
        en_atencion = self.g.listar_por_estado(Estado.EN_ATENCION)
        self.assertEqual([s.id for s in pendientes], ["S-002"])
        self.assertEqual([s.id for s in en_atencion], ["S-001"])

    # ---------- Deshacer ----------

    def test_deshacer(self):
        """Deshacer revierte el último cambio de estado."""
        self.g.cambiar_estado("S-001", Estado.EN_ATENCION)
        self.assertEqual(self.g.consultar("S-001").estado, Estado.EN_ATENCION)
        ok = self.g.deshacer()
        self.assertTrue(ok)
        self.assertEqual(self.g.consultar("S-001").estado, Estado.PENDIENTE)

    def test_deshacer_sin_historial(self):
        """Si no hay cambios en el historial, deshacer devuelve False."""
        self.assertFalse(self.g.deshacer())

    def test_deshacer_varias_veces(self):
        """Deshacer dos veces revierte los dos últimos cambios."""
        self.g.cambiar_estado("S-001", Estado.EN_ATENCION)
        self.g.cambiar_estado("S-001", Estado.RESUELTA)
        self.assertTrue(self.g.deshacer())
        self.assertEqual(self.g.consultar("S-001").estado, Estado.EN_ATENCION)
        self.assertTrue(self.g.deshacer())
        self.assertEqual(self.g.consultar("S-001").estado, Estado.PENDIENTE)

    def test_deshacer_actualiza_contadores(self):
        """Deshacer también ajusta los contadores."""
        self.g.cambiar_estado("S-001", Estado.EN_ATENCION)
        self.g.deshacer()
        r = self.g.resumen()
        self.assertEqual(r["por_estado"][Estado.PENDIENTE], 2)
        self.assertEqual(r["por_estado"][Estado.EN_ATENCION], 0)

    # ---------- Normalización de ID ----------
    def test_normalizar_id_con_espacios(self):
        s = self.g.consultar("  S-001  ")
        self.assertEqual(s.id, "S-001")
        self.g.cambiar_estado("  S-001  ", Estado.EN_ATENCION)
        self.assertEqual(self.g.consultar("S-001").estado, Estado.EN_ATENCION)

    def test_normalizar_id_entero(self):
        g = GestorSolicitudes()
        g.registrar(Solicitud(12, "Ana", "Equipo", "No enciende"))
        self.assertEqual(g.consultar("12").id, "12")
        self.assertEqual(g.consultar(12).id, "12")


if __name__ == "__main__":
    unittest.main()
