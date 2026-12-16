"""Menú de consola. Responsable: Juan. Ejecutar: python -m src.main"""
from .gestor import GestorSolicitudes


def main():
    gestor = GestorSolicitudes()
    # TODO: ciclo de menú con validación de entradas (opción inválida, ID no numérico, etc.)
    raise NotImplementedError


if __name__ == "__main__":
    main()
