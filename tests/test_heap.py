"""Pruebas del montículo. Responsable: Persona A."""
import random
import unittest
from datetime import date

from src.heap import MonticuloPrioridad
from src.tarea import Prioridad, Tarea


def crear(id, prioridad=Prioridad.MEDIA, dia=15):
    return Tarea(id, f"tarea {id}", prioridad, date(2026, 12, dia))


class TestHeap(unittest.TestCase):
    def verificar_heap(self, heap):
        """La propiedad del heap se cumple y _pos es consistente."""
        d = heap._datos
        for i in range(1, len(d)):
            padre = (i - 1) // 2
            self.assertLessEqual(d[padre].clave_orden(), d[i].clave_orden())
        self.assertEqual(len(heap._pos), len(d))
        for i, t in enumerate(d):
            self.assertEqual(heap._pos[t.id], i)

    def test_insercion_orden_de_extraccion(self):
        """Insertar tareas con distintas prioridades y verificar el orden."""
        h = MonticuloPrioridad()
        h.insertar(crear(103, Prioridad.BAJA))
        h.insertar(crear(101, Prioridad.ALTA))
        h.insertar(crear(102, Prioridad.MEDIA))
        orden = [h.extraer_max().id for _ in range(3)]
        self.assertEqual(orden, [101, 102, 103])

    def test_desempate_por_vencimiento_y_id(self):
        h = MonticuloPrioridad()
        h.insertar(crear(5, Prioridad.ALTA, dia=20))
        h.insertar(crear(4, Prioridad.ALTA, dia=10))   # vence antes
        h.insertar(crear(3, Prioridad.ALTA, dia=10))   # igual fecha, ID menor
        orden = [h.extraer_max().id for _ in range(3)]
        self.assertEqual(orden, [3, 4, 5])

    def test_eliminacion_mantiene_propiedad_de_heap(self):
        """Tras cada extraer_max la estructura sigue siendo un heap válido."""
        rnd = random.Random(1)
        h = MonticuloPrioridad()
        for i in range(200):
            h.insertar(crear(i, rnd.choice(list(Prioridad)), rnd.randint(1, 28)))
            self.verificar_heap(h)
        while len(h):
            h.extraer_max()
            self.verificar_heap(h)

    def test_orden_coincide_con_sorted(self):
        rnd = random.Random(7)
        tareas = [crear(i, rnd.choice(list(Prioridad)), rnd.randint(1, 28))
                  for i in range(300)]
        h = MonticuloPrioridad()
        for t in tareas:
            h.insertar(t)
        extraidas = [h.extraer_max() for _ in range(len(tareas))]
        self.assertEqual(extraidas, sorted(tareas, key=lambda t: t.clave_orden()))

    def test_eliminar_por_id(self):
        h = MonticuloPrioridad()
        for i in range(1, 21):
            h.insertar(crear(i, Prioridad((i % 3) + 1), (i % 28) + 1))
        quitada = h.eliminar(7)
        self.assertEqual(quitada.id, 7)
        self.assertEqual(len(h), 19)
        self.assertNotIn(7, [t.id for t in h.a_lista()])
        self.verificar_heap(h)
        with self.assertRaises(KeyError):
            h.eliminar(7)

    def test_extraer_de_heap_vacio(self):
        h = MonticuloPrioridad()
        with self.assertRaises(IndexError):
            h.extraer_max()
        with self.assertRaises(IndexError):
            h.ver_max()

    def test_ver_max_no_quita(self):
        h = MonticuloPrioridad()
        h.insertar(crear(1, Prioridad.BAJA))
        h.insertar(crear(2, Prioridad.ALTA))
        self.assertEqual(h.ver_max().id, 2)
        self.assertEqual(len(h), 2)

    def test_id_duplicado(self):
        h = MonticuloPrioridad()
        h.insertar(crear(1))
        with self.assertRaises(ValueError):
            h.insertar(crear(1))
        self.assertEqual(len(h), 1)
        self.verificar_heap(h)

    def test_actualizar_cambia_posicion(self):
        h = MonticuloPrioridad()
        h.insertar(crear(1, Prioridad.ALTA))
        h.insertar(crear(2, Prioridad.BAJA))
        h.insertar(crear(3, Prioridad.MEDIA))
        h.actualizar(crear(2, Prioridad.ALTA, dia=1))   # sube y pasa a ser la primera
        self.assertEqual(h.ver_max().id, 2)
        h.actualizar(crear(2, Prioridad.BAJA))          # baja otra vez
        self.assertEqual(h.ver_max().id, 1)
        self.verificar_heap(h)
        with self.assertRaises(KeyError):
            h.actualizar(crear(99))


if __name__ == "__main__":
    unittest.main()