"""Jerarquía única de errores del dominio."""


class SolicitudError(Exception):
    """Base común para errores de dominio del sistema."""


# --- Errores de estados y de una Solicitud ---
class EstadoInvalidoError(SolicitudError):
    """El estado indicado no existe (ej. 'TERMINADA')."""


class TransicionNoPermitidaError(SolicitudError):
    """El cambio de estado no está permitido por las reglas."""


class SolicitudCerradaError(SolicitudError):
    """La solicitud ya está resuelta o cancelada y no admite cambios."""


# --- Errores del Gestor ---
class IdDuplicadoError(SolicitudError):
    """Ya existe una solicitud con ese ID."""


class SolicitudNoExisteError(SolicitudError):
    """No existe una solicitud con el ID dado."""


class NoHayPendientesError(SolicitudError):
    """No hay solicitudes en estado PENDIENTE para atender."""