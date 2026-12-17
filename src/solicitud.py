"""Modelo Solicitud y reglas de transición del sistema de soporte técnico."""
from datetime import datetime

from .estado import Estado
from .errores import (
    EstadoInvalidoError,
    TransicionNoPermitidaError,
    SolicitudCerradaError,
)


def a_estado(valor):
    """Convierte a Estado. Acepta un Estado o un texto (ej. leído de un CSV).
    Se centraliza aquí para que un valor inválido siempre lance el mismo
    error propio y no el ValueError genérico del Enum."""
    if isinstance(valor, Estado):
        return valor
    try:
        return Estado(str(valor).strip().upper())
    except ValueError:
        raise EstadoInvalidoError(f"Estado desconocido: {valor!r}")


class Solicitud:
    # Las reglas del flujo son DATOS (diccionario), no una cadena de if/else:
    # cambiar una regla es editar una línea y consultarla cuesta O(1).
    # RESUELTA y CANCELADA tienen conjunto vacío: son estados finales.
    TRANSICIONES = {
        Estado.PENDIENTE:   {Estado.EN_ATENCION, Estado.CANCELADA},
        Estado.EN_ATENCION: {Estado.RESUELTA, Estado.CANCELADA},
        Estado.RESUELTA:    set(),
        Estado.CANCELADA:   set(),
    }

    def __init__(self, id, solicitante, tipo, descripcion,
                 fecha_registro=None, estado=Estado.PENDIENTE):
        # Validamos en el constructor para que NUNCA exista una solicitud
        # con datos inválidos (un id vacío rompería búsquedas y duplicados).
        if not id or not str(id).strip():
            raise ValueError("El identificador no puede estar vacío.")
        # strip() para que " 12 " y "12" sean el mismo identificador.
        self.id = str(id).strip()
        # Si no se da fecha se usa la actual; el parámetro permite cargar
        # solicitudes desde un CSV conservando su fecha original.
        self.fecha_registro = fecha_registro if fecha_registro else datetime.now()
        self.solicitante = solicitante
        self.tipo = tipo
        self.descripcion = descripcion
        self.estado = a_estado(estado)
        # Referencia al nodo de la lista por estado; la asigna el gestor.
        # Permite mover la solicitud entre listas en O(1).
        self.nodo_lista = None


    # --- Reglas de transición ---------------------------------------------
    def puede_transicionar_a(self, nuevo_estado):
        """Consulta sin modificar nada ni lanzar errores: True/False. O(1)."""
        try:
            nuevo_estado = a_estado(nuevo_estado)
        except EstadoInvalidoError:
            return False
        return nuevo_estado in self.TRANSICIONES[self.estado]

    def cambiar_estado(self, nuevo_estado):
        """Cambia el estado si la transición es válida.
        Devuelve (anterior, nuevo) para que el gestor actualice los
        contadores y guarde el cambio en la pila de historial."""
        nuevo_estado = a_estado(nuevo_estado)
        # Primero se revisa si está cerrada para dar el error más específico.
        if self.esta_cerrada():
            raise SolicitudCerradaError(
                f"La solicitud {self.id} ya está {self.estado.value} "
                f"y no admite cambios.")
        if not self.puede_transicionar_a(nuevo_estado):
            raise TransicionNoPermitidaError(
                f"Transición no permitida: {self.estado.value} -> "
                f"{nuevo_estado.value} (solicitud {self.id})")
        anterior = self.estado
        self.estado = nuevo_estado
        return anterior, nuevo_estado

    def cancelar(self):
        """Cancela la solicitud si no está resuelta."""
        if self.estado == Estado.RESUELTA:
            raise SolicitudCerradaError(
                f"No se puede cancelar la solicitud {self.id}: ya fue resuelta.")
        return self.cambiar_estado(Estado.CANCELADA)

    def esta_cerrada(self):
        """Devuelve True si la solicitud está en un estado terminal
        (resuelta o cancelada)."""
        return self.estado in (Estado.RESUELTA, Estado.CANCELADA)

    def restaurar_estado(self, estado_anterior):
        """USO EXCLUSIVO DEL GESTOR al deshacer. Se salta las reglas a
        propósito: EN_ATENCION -> PENDIENTE no es una transición válida del
        flujo normal, pero sí es legítima como reversión."""
        self.estado = a_estado(estado_anterior)

    @staticmethod
    def contar_por_estado(solicitudes):
        """Recorre un iterable de solicitudes. El gestor usa contadores
        incrementales (O(1)); esta función sirve para verificar en las
        pruebas que son correctos."""
        conteo = {e: 0 for e in Estado}
        for s in solicitudes:
            conteo[s.estado] += 1
        return conteo

    def __repr__(self):
        return f"Solicitud(id={self.id!r}, estado={self.estado.name})"