"""Orquesta árbol + 4 listas + contadores + pila. Responsable: Scarllys (con Samuel y Valentina)."""
from datetime import datetime

from .arbol_rn import ArbolRN
from .lista_doble import ListaDoble
from .pila import Pila
from .estado import Estado
from .solicitud import a_estado
from .errores import (
    IdDuplicadoError,
    SolicitudNoExisteError,
    NoHayPendientesError,
)


class GestorSolicitudes:
    def __init__(self):
        """Inicializa árbol, una lista por estado, contadores e historial."""
        self._arbol = ArbolRN()
        self._listas = {
            Estado.PENDIENTE:   ListaDoble(),
            Estado.EN_ATENCION: ListaDoble(),
            Estado.RESUELTA:    ListaDoble(),
            Estado.CANCELADA:   ListaDoble(),
        }
        self._contadores = {e: 0 for e in Estado}
        self._historial = Pila()

    @staticmethod
    def _normalizar_id(id):
        """Mismo criterio que Solicitud: texto sin espacios en los bordes."""
        return str(id).strip()

    # ---------- Registro y consulta ----------

    def registrar(self, solicitud) -> bool:
        """Registra una solicitud. Falla si el ID está duplicado. O(log n)."""
        id_norm = self._normalizar_id(solicitud.id)
        # insertar(clave, valor) devuelve False si la clave ya existe.
        insertado = self._arbol.insertar(id_norm, solicitud)
        if not insertado:
            raise IdDuplicadoError(
                f"Ya existe una solicitud con id {id_norm}.")

        # Guardamos el NodoLista dentro de la propia solicitud para poder
        # moverla entre listas en O(1) después.
        nodo_lista = self._listas[solicitud.estado].agregar_final(solicitud)
        solicitud.nodo_lista = nodo_lista

        self._contadores[solicitud.estado] += 1
        return True

    def consultar(self, id):
        """Devuelve la solicitud con ese ID o lanza error. O(log n)."""
        id_norm = self._normalizar_id(id)
        s = self._arbol.buscar(id_norm)
        if s is None:
            raise SolicitudNoExisteError(f"No existe la solicitud {id_norm}.")
        return s

    # ---------- Cambio de estado y cancelación ----------

    def cambiar_estado(self, id, nuevo_estado) -> None:
        """Valida transición, mueve el nodo entre listas, ajusta contadores, apila historial."""
        id_norm = self._normalizar_id(id)
        s = self._arbol.buscar(id_norm)
        if s is None:
            raise SolicitudNoExisteError(f"No existe la solicitud {id_norm}.")

        # Primero se valida; si falla, no se toca nada más.
        anterior, nuevo = s.cambiar_estado(a_estado(nuevo_estado))
        self._mover_entre_listas(s, anterior, nuevo)
        self._actualizar_contadores(anterior, nuevo)
        self._apilar_cambio(s.id, anterior, nuevo)

    def cancelar(self, id) -> None:
        """Cancela si no está cerrada. Las reglas viven en Solicitud."""
        # cambiar_estado ya lanza SolicitudNoExisteError si no existe y
        # SolicitudCerradaError si está cerrada.
        self.cambiar_estado(id, Estado.CANCELADA)

    # ---------- Siguiente pendiente (FIFO) ----------

    def siguiente_pendiente(self):
        """Política: orden de llegada (cabeza de la lista PENDIENTE). O(1)."""
        lista_pend = self._listas[Estado.PENDIENTE]
        s = lista_pend.quitar_primero()
        if s is None:
            raise NoHayPendientesError("No hay solicitudes pendientes.")

        # quitar_primero ya sacó el nodo de PENDIENTE; cambiamos estado y lo
        # reinsertamos al final de EN_ATENCION.
        anterior, nuevo = s.cambiar_estado(Estado.EN_ATENCION)
        nuevo_nodo = self._listas[nuevo].agregar_final(s)
        s.nodo_lista = nuevo_nodo

        self._actualizar_contadores(anterior, nuevo)
        self._apilar_cambio(s.id, anterior, nuevo)
        return s

    # ---------- Listados ----------

    def listar_por_estado(self, estado):
        """Devuelve las solicitudes de un estado, en orden de entrada. O(k)."""
        estado = a_estado(estado)
        return list(self._listas[estado].recorrer())

    def listar_por_id(self):
        """Devuelve todas las solicitudes ordenadas por ID (inorden). O(n)."""
        return self._arbol.inorden()

    # ---------- Resumen ----------

    def resumen(self) -> dict:
        """Total y cantidad por estado leyendo los contadores. O(1)."""
        return {
            "total": sum(self._contadores.values()),
            "por_estado": dict(self._contadores),
        }

    # ---------- Deshacer ----------

    def deshacer(self) -> bool:
        """Revierte el último cambio de estado. Devuelve True si deshizo algo. O(log n)."""
        if self._historial.esta_vacia():
            return False
        ev = self._historial.desapilar()
        s = self._arbol.buscar(ev["id"])
        estado_actual = s.estado
        estado_previo = ev["estado_anterior"]
        s.restaurar_estado(estado_previo)
        self._mover_entre_listas(s, estado_actual, estado_previo)
        self._actualizar_contadores(estado_actual, estado_previo)
        return True

    # ---------- Auxiliares internos ----------

    def _mover_entre_listas(self, solicitud, estado_viejo, estado_nuevo):
        """Mueve el nodo de la lista vieja a la nueva en O(1)."""
        nodo_lista = solicitud.nodo_lista
        self._listas[estado_viejo].quitar_nodo(nodo_lista)
        nuevo_nodo = self._listas[estado_nuevo].agregar_final(solicitud)
        solicitud.nodo_lista = nuevo_nodo

    def _actualizar_contadores(self, estado_viejo, estado_nuevo):
        """Decrementa el contador viejo e incrementa el nuevo. O(1)."""
        self._contadores[estado_viejo] -= 1
        self._contadores[estado_nuevo] += 1

    def _apilar_cambio(self, id, anterior, nuevo):
        """Registra un cambio de estado en la pila de historial. O(1)."""
        self._historial.apilar({
            "tipo": "CAMBIO_ESTADO",
            "id": id,
            "estado_anterior": anterior,
            "estado_nuevo": nuevo,
            "fecha": datetime.now(),
        })

    def __len__(self):
        """Cantidad de solicitudes registradas. O(1)."""
        return self._arbol.tamano()