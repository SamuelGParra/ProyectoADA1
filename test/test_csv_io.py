"""Pruebas de integración para src/csv_io.py con GestorSolicitudes. Responsable: Juan."""
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from src.csv_io import ENCABEZADO, cargar_csv, guardar_csv
from src.estado import Estado
from src.gestor import GestorSolicitudes
from src.solicitud import Solicitud


class TestCsvIO(unittest.TestCase):
    def test_cargar_demo_valido(self):
        gestor = GestorSolicitudes()
        cargadas, errores = cargar_csv("data/solicitudes_demo.csv", gestor)
        self.assertEqual(cargadas, 4)
        self.assertEqual(errores, [])

        lista = gestor.listar_por_id()
        self.assertEqual([s.id for s in lista], ["101", "102", "103", "104"])
        self.assertEqual(
            [s.estado for s in lista],
            [Estado.PENDIENTE, Estado.EN_ATENCION, Estado.RESUELTA, Estado.CANCELADA],
        )
        self.assertEqual(lista[0].descripcion, "Sin Wi-Fi en bloque B, salon 203")
        self.assertEqual(
            gestor.resumen(),
            {
                "total": 4,
                "por_estado": {
                    Estado.PENDIENTE: 1,
                    Estado.EN_ATENCION: 1,
                    Estado.RESUELTA: 1,
                    Estado.CANCELADA: 1,
                },
            },
        )
        # Cargar desde CSV no debe llenar la pila de deshacer.
        self.assertFalse(gestor.deshacer())

    def test_guardar_y_recargar_roundtrip(self):
        gestor_origen = GestorSolicitudes()
        fecha = datetime(2026, 12, 17, 10, 30, 0)
        solicitud = Solicitud(
            id=5,
            solicitante="Elena Paz",
            tipo="CONECTIVIDAD",
            descripcion='Red caída en "bloque A", piso 2',
            fecha_registro=fecha,
            estado=Estado.RESUELTA,
        )
        gestor_origen.registrar(solicitud)

        with tempfile.TemporaryDirectory() as tmpdir:
            ruta = Path(tmpdir) / "salida.csv"
            guardadas = guardar_csv(ruta, gestor_origen)
            self.assertEqual(guardadas, 1)

            gestor_destino = GestorSolicitudes()
            cargadas, errores = cargar_csv(ruta, gestor_destino)
            self.assertEqual(cargadas, 1)
            self.assertEqual(errores, [])

            cargada = gestor_destino.consultar(5)
            self.assertEqual(cargada.id, "5")
            self.assertEqual(cargada.descripcion, 'Red caída en "bloque A", piso 2')
            self.assertEqual(cargada.fecha_registro, fecha)
            self.assertEqual(cargada.estado, Estado.RESUELTA)

    def test_cambio_estado_persiste_al_guardar_y_recargar(self):
        gestor_origen = GestorSolicitudes()
        cargar_csv("data/solicitudes_demo.csv", gestor_origen)
        atendida = gestor_origen.siguiente_pendiente()
        self.assertEqual(atendida.id, "101")

        with tempfile.TemporaryDirectory() as tmpdir:
            ruta = Path(tmpdir) / "actualizado.csv"
            guardar_csv(ruta, gestor_origen)

            gestor_destino = GestorSolicitudes()
            cargadas, errores = cargar_csv(ruta, gestor_destino)
            self.assertEqual(cargadas, 4)
            self.assertEqual(errores, [])
            self.assertEqual(gestor_destino.consultar("101").estado, Estado.EN_ATENCION)
            self.assertEqual(
                gestor_destino.resumen()["por_estado"][Estado.PENDIENTE], 0
            )
            self.assertEqual(
                gestor_destino.resumen()["por_estado"][Estado.EN_ATENCION], 2
            )

    def test_solo_encabezado(self):
        gestor = GestorSolicitudes()
        cargadas, errores = cargar_csv("data/solo_encabezado.csv", gestor)
        self.assertEqual(cargadas, 0)
        self.assertEqual(errores, [])
        self.assertEqual(gestor.resumen()["total"], 0)

    def test_archivo_vacio_cero_bytes(self):
        gestor = GestorSolicitudes()
        cargadas, errores = cargar_csv("data/x.csv", gestor)
        self.assertEqual(cargadas, 0)
        self.assertEqual(len(errores), 1)

    def test_archivo_inexistente(self):
        gestor = GestorSolicitudes()
        cargadas, errores = cargar_csv("data/no_existe_jamas.csv", gestor)
        self.assertEqual(cargadas, 0)
        self.assertEqual(len(errores), 1)

    def test_encabezado_invalido(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            ruta = Path(tmpdir) / "mal_header.csv"
            ruta.write_text(
                "codigo,fecha,autor\n1,2026-12-17T08:00:00,Ana\n",
                encoding="utf-8",
            )
            gestor = GestorSolicitudes()
            cargadas, errores = cargar_csv(ruta, gestor)
            self.assertEqual(cargadas, 0)
            self.assertEqual(len(errores), 1)

    def test_csv_con_errores_mixtos_y_duplicados(self):
        gestor = GestorSolicitudes()
        cargar_csv("data/solicitudes_demo.csv", gestor)

        cargadas, errores = cargar_csv("data/solicitudes_errores.csv", gestor)
        self.assertEqual(cargadas, 1)  # Solo la fila válida con id=108
        self.assertEqual(len(errores), 5)
        self.assertIn("108", [s.id for s in gestor.listar_por_id()])
        self.assertTrue(any("duplicado" in e for e in errores))

    def test_encabezado_coincide_con_contrato(self):
        self.assertEqual(
            ENCABEZADO,
            ["id", "fecha_hora", "solicitante", "tipo", "descripcion", "estado"],
        )


if __name__ == "__main__":
    unittest.main()