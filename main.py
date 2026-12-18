"""Menú de consola del sistema de solicitudes. Responsable: Juan.

Ejecutar desde la raíz del proyecto: python main.py
"""
from datetime import datetime

from src.csv_io import cargar_csv, guardar_csv
from src.errores import (
    EstadoInvalidoError,
    IdDuplicadoError,
    NoHayPendientesError,
    SolicitudCerradaError,
    SolicitudNoExisteError,
    TransicionNoPermitidaError,
)
from src.estado import Estado
from src.gestor import GestorSolicitudes
from src.solicitud import Solicitud


def _leer_texto(mensaje):
    while True:
        valor = input(mensaje).strip()
        if valor:
            return valor
        print("Este campo no puede estar vacío.")


def _leer_entero_positivo(mensaje):
    """Devuelve int > 0, o None si el usuario deja vacío o escribe 'cancelar'."""
    while True:
        entrada = input(mensaje).strip()
        if entrada == "" or entrada.lower() == "cancelar":
            return None
        try:
            numero = int(entrada)
            if numero <= 0:
                print("El ID debe ser un número entero positivo.")
                continue
            return numero
        except ValueError:
            print("Entrada inválida. Ingresa un entero positivo (o 'cancelar').")


def _elegir_estado(mensaje):
    estados = list(Estado)
    print(mensaje)
    for idx, estado in enumerate(estados, start=1):
        print(f"  {idx}. {estado.value}")
    print("  0. Cancelar")

    while True:
        opcion = input("Selecciona el número de estado: ").strip()
        if opcion == "0":
            return None
        try:
            indice = int(opcion)
            if 1 <= indice <= len(estados):
                return estados[indice - 1]
        except ValueError:
            pass
        print("Opción de estado inválida.")


def _mostrar_solicitud(sol):
    estado_txt = sol.estado.value if isinstance(sol.estado, Estado) else str(sol.estado)
    fecha_txt = (
        sol.fecha_registro.isoformat(timespec="seconds")
        if isinstance(sol.fecha_registro, datetime)
        else str(sol.fecha_registro)
    )
    print(
        f"[ID {sol.id}] {estado_txt} | {fecha_txt} | "
        f"{sol.solicitante} | {sol.tipo} | {sol.descripcion}"
    )


def _mostrar_menu():
    print("\n=== Sistema de Soporte Técnico Universitario ===")
    print("1. Registrar solicitud")
    print("2. Consultar solicitud por ID")
    print("3. Cambiar estado de solicitud")
    print("4. Cancelar solicitud")
    print("5. Atender siguiente solicitud pendiente (FIFO)")
    print("6. Listar solicitudes por estado")
    print("7. Listar solicitudes ordenadas por ID")
    print("8. Ver resumen")
    print("9. Deshacer último cambio de estado")
    print("10. Cargar solicitudes desde CSV")
    print("11. Guardar solicitudes en CSV")
    print("0. Salir")


def main():
    gestor = GestorSolicitudes()
    hay_cambios = False

    while True:
        _mostrar_menu()
        opcion = input("Elige una opción: ").strip()

        try:
            if opcion == "1":
                id_num = _leer_entero_positivo("ID entero positivo ('cancelar' para volver): ")
                if id_num is None:
                    continue
                solicitante = _leer_texto("Solicitante (nombre o código): ")
                print("Tipos sugeridos: FALLA_EQUIPO, CONECTIVIDAD, PLATAFORMA, SOFTWARE")
                tipo = _leer_texto("Tipo de requerimiento: ").upper()
                descripcion = _leer_texto("Descripción breve: ")
                solicitud = Solicitud(
                    id=id_num,
                    solicitante=solicitante,
                    tipo=tipo,
                    descripcion=descripcion,
                    fecha_registro=datetime.now().replace(microsecond=0),
                )
                gestor.registrar(solicitud)
                hay_cambios = True
                print(f"Solicitud {solicitud.id} registrada correctamente.")

            elif opcion == "2":
                id_num = _leer_entero_positivo("ID a consultar ('cancelar' para volver): ")
                if id_num is None:
                    continue
                sol = gestor.consultar(id_num)
                _mostrar_solicitud(sol)

            elif opcion == "3":
                id_num = _leer_entero_positivo("ID a actualizar ('cancelar' para volver): ")
                if id_num is None:
                    continue
                nuevo_estado = _elegir_estado("Nuevo estado:")
                if nuevo_estado is None:
                    continue
                gestor.cambiar_estado(id_num, nuevo_estado)
                hay_cambios = True
                print(f"Solicitud {id_num} actualizada a {nuevo_estado.value}.")

            elif opcion == "4":
                id_num = _leer_entero_positivo("ID a cancelar ('cancelar' para volver): ")
                if id_num is None:
                    continue
                gestor.cancelar(id_num)
                hay_cambios = True
                print(f"Solicitud {id_num} cancelada.")

            elif opcion == "5":
                sol = gestor.siguiente_pendiente()
                hay_cambios = True
                print("Siguiente solicitud tomada para atención (EN_ATENCION):")
                _mostrar_solicitud(sol)

            elif opcion == "6":
                estado = _elegir_estado("Estado a listar:")
                if estado is None:
                    continue
                lista = gestor.listar_por_estado(estado)
                if not lista:
                    print(f"No hay solicitudes en estado {estado.value}.")
                else:
                    for sol in lista:
                        _mostrar_solicitud(sol)

            elif opcion == "7":
                lista = gestor.listar_por_id()
                if not lista:
                    print("No hay solicitudes registradas.")
                else:
                    for sol in lista:
                        _mostrar_solicitud(sol)

            elif opcion == "8":
                resumen = gestor.resumen()
                print("\n--- Resumen ---")
                print(f"  TOTAL: {resumen['total']}")
                for estado, cantidad in resumen["por_estado"].items():
                    etiqueta = estado.value if isinstance(estado, Estado) else str(estado)
                    print(f"  {etiqueta}: {cantidad}")

            elif opcion == "9":
                if gestor.deshacer():
                    hay_cambios = True
                    print("Último cambio de estado revertido.")
                else:
                    print("No hay cambios de estado para deshacer.")

            elif opcion == "10":
                ruta = _leer_texto("Ruta del CSV (ej: data/solicitudes_demo.csv): ")
                cargadas, errores = cargar_csv(ruta, gestor)
                if cargadas > 0:
                    hay_cambios = True
                print(f"Solicitudes cargadas: {cargadas}")
                if errores:
                    print(f"Errores encontrados ({len(errores)}):")
                    for err in errores:
                        print(f"  - {err}")

            elif opcion == "11":
                ruta = _leer_texto("Ruta de destino CSV (ej: data/salida.csv): ")
                cantidad = guardar_csv(ruta, gestor)
                hay_cambios = False
                print(f"Se guardaron {cantidad} solicitudes en '{ruta}'.")

            elif opcion == "0":
                if hay_cambios:
                    conf = input(
                        "Hay cambios sin guardar. ¿Salir de todos modos? (S/N): "
                    ).strip().lower()
                    if conf not in ("s", "si", "sí"):
                        continue
                print("Hasta luego.")
                break

            else:
                print("Opción inválida. Elige un número del 0 al 11.")

        except (
            EstadoInvalidoError,
            IdDuplicadoError,
            NoHayPendientesError,
            SolicitudCerradaError,
            SolicitudNoExisteError,
            TransicionNoPermitidaError,
            ValueError,
            RuntimeError,
            OSError,
        ) as exc:
            print(f"No se pudo completar la operación: {exc}")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nSalida interrumpida por el usuario.")