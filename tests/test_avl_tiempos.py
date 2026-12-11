
"""Prueba de tiempos de búsqueda del AVL (indexación). Responsable: Persona B."""
import gc
import math
import random
import time
import unittest
from datetime import date

from src.avl import ArbolAVL
from src.tarea import Prioridad, Tarea


def crear(id):
    return Tarea(id, f"tarea {id}", Prioridad.MEDIA, date(2026, 12, 15))


def construir(ids):
    arbol = ArbolAVL()
    for i in ids:
        arbol.insertar(crear(i))
    return arbol


class TestTiemposAVL(unittest.TestCase):
    def tiempo_promedio_busqueda(self, arbol, n, busquedas=20000, repeticiones=5):
        """Segundos promedio por búsqueda.

        Se toma la MEJOR de varias repeticiones y se desactiva el recolector de
        basura mientras se mide: así el ruido del computador (otros programas,
        pausas) casi no afecta el resultado.
        """
        azar = random.Random(42)
        objetivos = [azar.randint(1, n) for _ in range(busquedas)]
        for i in objetivos[:200]:                      # correctitud, fuera de la medición
            self.assertEqual(arbol.buscar(i).id, i)
        mejor = float("inf")
        gc.disable()
        try:
            for _ in range(repeticiones):
                inicio = time.perf_counter()
                for i in objetivos:
                    arbol.buscar(i)
                mejor = min(mejor, time.perf_counter() - inicio)
        finally:
            gc.enable()
        return mejor / busquedas

    def test_tiempo_de_busqueda_crece_muy_poco(self):
        """Pasar de 1 000 a 100 000 tareas (100 veces más) casi no encarece buscar.

        Si la búsqueda fuera lineal, el tiempo promedio sería ~100 veces mayor.
        En un AVL crece con log2(n): ~ 17 / 10 = 1.7 veces (algo más en la
        práctica por la memoria caché). Se exige que la razón sea menor que 10.
        """
        azar = random.Random(1)
        tiempos = {}
        for n in (1000, 100000):
            ids = list(range(1, n + 1))
            azar.shuffle(ids)
            tiempos[n] = self.tiempo_promedio_busqueda(construir(ids), n)

        razon = tiempos[100000] / tiempos[1000]
        esperada = math.log2(100000) / math.log2(1000)
        print("\nTiempo promedio de búsqueda en el AVL (mejor de 5 repeticiones):")
        for n, t in tiempos.items():
            print(f"  {n:>7} tareas: {t * 1e6:7.2f} µs por búsqueda")
        print(f"  Razón 100000 / 1000 = {razon:.2f}   "
              f"(logarítmica ~{esperada:.2f}; lineal sería ~100)")

        self.assertLess(razon, 10)


if __name__ == "__main__":
    unittest.main()