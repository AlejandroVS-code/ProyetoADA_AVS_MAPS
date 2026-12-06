"""Modelo de datos compartido por todo el proyecto.

Responsable: Persona A.  CONTRATO FIJO: no modificar sin avisar al otro.
"""
from dataclasses import dataclass
from datetime import date
from enum import IntEnum


class Prioridad(IntEnum):
    BAJA = 1
    MEDIA = 2
    ALTA = 3


@dataclass
class Tarea:
    id: int
    descripcion: str
    prioridad: Prioridad
    vencimiento: date

    def clave_orden(self):
        """Menor clave = sale primero del heap.

        Mayor prioridad primero; si empatan, vence antes; si vuelve a
        empatar, el ID menor.
        """
        return (-self.prioridad, self.vencimiento, self.id)