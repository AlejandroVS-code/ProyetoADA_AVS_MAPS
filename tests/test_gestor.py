"""Pruebas del gestor con un AVL falso. Responsable: Persona A.

El AVL falso (un diccionario) cumple el mismo contrato que ArbolAVL, así el
gestor se prueba sin depender de que el AVL real esté terminado.
"""
import unittest
from datetime import date

from src.gestor import GestorTareas
from src.heap import MonticuloPrioridad
from src.tarea import Prioridad, Tarea


class AVLFalso:
    """Mismo contrato que ArbolAVL, implementado con un diccionario."""

    def __init__(self):
        self.datos = {}

    def insertar(self, tarea):
        if tarea.id in self.datos:
            raise ValueError(tarea.id)
        self.datos[tarea.id] = tarea

    def buscar(self, id):
        return self.datos.get(id)

    def eliminar(self, id):
        if id not in self.datos:
            raise KeyError(id)
        return self.datos.pop(id)

    def inorden(self):
        return [self.datos[k] for k in sorted(self.datos)]


def crear(id, prioridad=Prioridad.MEDIA, dia=15):
    return Tarea(id, f"tarea {id}", prioridad, date(2026, 12, dia))


class TestGestor(unittest.TestCase):
    def setUp(self):
        self.heap = MonticuloPrioridad()
        self.avl = AVLFalso()
        self.g = GestorTareas(self.heap, self.avl)

    def ids_heap(self):
        return sorted(t.id for t in self.heap.a_lista())

    def test_agregar_inserta_en_ambas_estructuras(self):
        self.g.agregar(crear(1))
        self.assertEqual(self.ids_heap(), [1])
        self.assertIsNotNone(self.avl.buscar(1))

    def test_id_duplicado_no_modifica_nada(self):
        self.g.agregar(crear(1, Prioridad.ALTA))
        with self.assertRaises(ValueError):
            self.g.agregar(crear(1, Prioridad.BAJA))
        self.assertEqual(len(self.heap), 1)
        self.assertEqual(len(self.avl.datos), 1)
        self.assertEqual(self.avl.buscar(1).prioridad, Prioridad.ALTA)

    def test_completar_mas_prioritaria_elimina_de_ambas(self):
        self.g.agregar(crear(103, Prioridad.BAJA))
        self.g.agregar(crear(101, Prioridad.ALTA))
        self.g.agregar(crear(102, Prioridad.MEDIA))
        hecha = self.g.completar_mas_prioritaria()
        self.assertEqual(hecha.id, 101)
        self.assertIsNone(self.g.buscar(101))
        self.assertEqual(self.ids_heap(), [102, 103])

    def test_completar_sin_tareas(self):
        with self.assertRaises(IndexError):
            self.g.completar_mas_prioritaria()

    def test_eliminar_por_id_elimina_de_ambas(self):
        for i in (1, 2, 3):
            self.g.agregar(crear(i))
        quitada = self.g.eliminar(2)
        self.assertEqual(quitada.id, 2)
        self.assertEqual(self.ids_heap(), [1, 3])
        self.assertIsNone(self.g.buscar(2))

    def test_eliminar_inexistente_no_modifica_nada(self):
        self.g.agregar(crear(1))
        with self.assertRaises(KeyError):
            self.g.eliminar(99)
        self.assertEqual(self.ids_heap(), [1])
        self.assertEqual(len(self.avl.datos), 1)

    def test_actualizar_se_refleja_en_ambas(self):
        self.g.agregar(crear(1, Prioridad.ALTA))
        self.g.agregar(crear(2, Prioridad.BAJA))
        self.g.actualizar(crear(2, Prioridad.ALTA, dia=1))
        self.assertEqual(self.g.buscar(2).prioridad, Prioridad.ALTA)
        self.assertEqual(self.heap.ver_max().id, 2)
        with self.assertRaises(KeyError):
            self.g.actualizar(crear(99))

    def test_listar_ordenado_por_id(self):
        for i in (30, 10, 20):
            self.g.agregar(crear(i))
        self.assertEqual([t.id for t in self.g.listar()], [10, 20, 30])

    def test_ejemplo_del_enunciado(self):
        self.g.agregar(crear(101, Prioridad.ALTA))
        self.g.agregar(crear(102, Prioridad.MEDIA))
        self.g.agregar(crear(103, Prioridad.BAJA))
        self.assertEqual(self.heap.ver_max().id, 101)
        self.assertEqual(self.g.buscar(102).id, 102)
        self.g.completar_mas_prioritaria()
        self.assertEqual(self.heap.ver_max().id, 102)
        self.assertEqual([t.id for t in self.g.listar()], [102, 103])


if __name__ == "__main__":
    unittest.main()