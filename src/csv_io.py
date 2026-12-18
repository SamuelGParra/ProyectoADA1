"""Lectura y escritura de archivos CSV. Responsable: Juan.

Formato obligatorio (documentado en README.md):
id,fecha_hora,solicitante,tipo,descripcion,estado
"""
import csv
from datetime import datetime

from .errores import EstadoInvalidoError, IdDuplicadoError
from .estado import Estado
from .solicitud import Solicitud, a_estado

ENCABEZADO = ["id", "fecha_hora", "solicitante", "tipo", "descripcion", "estado"]


def _parsear_fila(fila, num_linea):
    """Valida una fila del CSV y devuelve (Solicitud | None, mensaje_error | None)."""
    if len(fila) != len(ENCABEZADO):
        return None, (
            f"Línea {num_linea}: se esperaban {len(ENCABEZADO)} columnas, "
            f"se encontraron {len(fila)}."
        )

    id_txt, fecha_txt, solicitante, tipo, descripcion, estado_txt = [
        campo.strip() for campo in fila
    ]

    try:
        id_num = int(id_txt)
        if id_num <= 0:
            return None, (
                f"Línea {num_linea}: el id debe ser un entero positivo ('{id_txt}')."
            )
    except ValueError:
        return None, f"Línea {num_linea}: id no numérico ('{id_txt}')."

    try:
        fecha_registro = datetime.fromisoformat(fecha_txt)
    except ValueError:
        return None, (
            f"Línea {num_linea}: fecha_hora inválida ('{fecha_txt}'). "
            "Usa YYYY-MM-DDTHH:MM:SS."
        )

    if not solicitante:
        return None, f"Línea {num_linea}: solicitante vacío."
    if not tipo:
        return None, f"Línea {num_linea}: tipo vacío."
    if not descripcion:
        return None, f"Línea {num_linea}: descripción vacía."

    try:
        estado = a_estado(estado_txt)
    except EstadoInvalidoError:
        valores = ", ".join(e.value for e in Estado)
        return None, (
            f"Línea {num_linea}: estado inválido ('{estado_txt}'). "
            f"Valores permitidos: {valores}."
        )

    try:
        solicitud = Solicitud(
            id=id_num,
            solicitante=solicitante,
            tipo=tipo,
            descripcion=descripcion,
            fecha_registro=fecha_registro,
            estado=estado,
        )
    except (EstadoInvalidoError, ValueError) as exc:
        return None, f"Línea {num_linea}: datos inválidos ({exc})."

    return solicitud, None


def cargar_csv(ruta, gestor):
    """Lee un CSV e intenta registrar cada fila en gestor.

    Devuelve (cargadas, errores), donde errores es una lista de mensajes por línea.
    """
    cargadas = 0
    errores = []

    try:
        with open(ruta, mode="r", encoding="utf-8-sig", newline="") as archivo:
            lector = csv.reader(archivo, delimiter=",")
            encabezado = next(lector, None)

            if encabezado is None:
                return 0, ["El archivo CSV está vacío (falta el encabezado)."]

            encabezado_limpio = [col.strip().lower() for col in encabezado]
            if encabezado_limpio != ENCABEZADO:
                return 0, [
                    f"Encabezado inválido: {encabezado_limpio}. "
                    f"Se esperaba: {ENCABEZADO}."
                ]

            for num_linea, fila in enumerate(lector, start=2):
                if not fila or all(campo.strip() == "" for campo in fila):
                    continue

                solicitud, error = _parsear_fila(fila, num_linea)
                if error is not None:
                    errores.append(error)
                    continue

                try:
                    gestor.registrar(solicitud)
                    cargadas += 1
                except IdDuplicadoError:
                    errores.append(
                        f"Línea {num_linea}: id duplicado ({solicitud.id})."
                    )
    except FileNotFoundError:
        return 0, [f"No se encontró el archivo: {ruta}"]
    except UnicodeDecodeError:
        return 0, [f"El archivo '{ruta}' no está codificado en UTF-8."]
    except OSError as exc:
        return 0, [f"Error al leer el archivo '{ruta}': {exc}"]
    except csv.Error as exc:
        return cargadas, errores + [f"Error de formato CSV: {exc}"]

    return cargadas, errores


def guardar_csv(ruta, gestor):
    """Guarda en CSV las solicitudes del gestor ordenadas por ID.

    Devuelve la cantidad de filas escritas.
    """
    solicitudes = gestor.listar_por_id()

    with open(ruta, mode="w", encoding="utf-8", newline="") as archivo:
        escritor = csv.writer(archivo, delimiter=",")
        escritor.writerow(ENCABEZADO)

        for sol in solicitudes:
            fecha_str = (
                sol.fecha_registro.isoformat(timespec="seconds")
                if isinstance(sol.fecha_registro, datetime)
                else str(sol.fecha_registro)
            )
            estado_str = (
                sol.estado.value if isinstance(sol.estado, Estado) else str(sol.estado)
            )
            escritor.writerow([
                sol.id,
                fecha_str,
                sol.solicitante,
                sol.tipo,
                sol.descripcion,
                estado_str,
            ])

    return len(solicitudes)