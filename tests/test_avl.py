"""Pruebas del árbol AVL."""
import gc
import math
import random
import time
import unittest
from datetime import date

from src.avl import ArbolAVL
from src.tarea import Prioridad, Tarea


def crear(id, prioridad=Prioridad.MEDIA, dia=15):
    return Tarea(id, f"tarea {id}", prioridad, date(2026, 12, dia))


def construir(ids):
    arbol = ArbolAVL()
    for i in ids:
        arbol.insertar(crear(i))
    return arbol


def ids_inorden(arbol):
    return [t.id for t in arbol.inorden()]


def altura_maxima_teorica(n):
    """Cota superior de la altura de un AVL con n nodos: 1.4405 * log2(n + 2)."""
    return 1.4405 * math.log2(n + 2)


class TestAVL(unittest.TestCase):
    def verificar(self, arbol, esperados):
        """Invariantes: balance AVL, orden BST (inorden ordenado) y tamaño."""
        self.assertTrue(arbol.esta_balanceado())
        self.assertEqual(ids_inorden(arbol), sorted(esperados))
        self.assertEqual(len(arbol), len(esperados))

    # ------------------------------------------------------------------
    # Árbol vacío y búsqueda (prueba de indexación)
    # ------------------------------------------------------------------
    def test_arbol_vacio(self):
        arbol = ArbolAVL()
        self.assertEqual(len(arbol), 0)
        self.assertIsNone(arbol.raiz)
        self.assertEqual(arbol.altura(), 0)
        self.assertEqual(arbol.inorden(), [])
        self.assertIsNone(arbol.buscar(1))
        self.assertTrue(arbol.esta_balanceado())
        with self.assertRaises(KeyError):
            arbol.eliminar(1)

    def test_buscar_ejemplo_del_enunciado(self):
        """Las tareas 101, 102 y 103 se encuentran por su ID."""
        arbol = construir([101, 102, 103])
        for id in (101, 102, 103):
            self.assertEqual(arbol.buscar(id).id, id)
        self.assertEqual(arbol.buscar(102).descripcion, "tarea 102")

    def test_buscar_inexistente(self):
        arbol = construir([10, 20, 30])
        self.assertIsNone(arbol.buscar(15))
        self.assertIsNone(arbol.buscar(0))
        self.assertIsNone(arbol.buscar(99))

    def test_indexacion_busquedas_aleatorias(self):
        """5000 tareas: toda búsqueda acierta y la altura es logarítmica."""
        rng = random.Random(7)
        ids = list(range(1, 5001))
        rng.shuffle(ids)
        arbol = construir(ids)
        self.verificar(arbol, ids)
        for _ in range(1000):
            i = rng.randint(1, 5000)
            self.assertEqual(arbol.buscar(i).id, i)
        self.assertIsNone(arbol.buscar(0))
        self.assertIsNone(arbol.buscar(5001))
        # Como cada paso de la búsqueda baja un nivel, buscar cuesta O(altura).
        self.assertLess(arbol.altura(), altura_maxima_teorica(5000))

    # ------------------------------------------------------------------
    # Indexación: tiempos de respuesta
    # ------------------------------------------------------------------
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

    # ------------------------------------------------------------------
    # Equilibrio: los 4 casos de rotación al insertar
    # ------------------------------------------------------------------
    def verificar_forma_perfecta(self, secuencia):
        arbol = construir(secuencia)
        self.assertEqual(arbol.raiz.tarea.id, 2)
        self.assertEqual(arbol.raiz.izq.tarea.id, 1)
        self.assertEqual(arbol.raiz.der.tarea.id, 3)
        self.assertEqual(arbol.altura(), 2)
        self.verificar(arbol, secuencia)

    def test_rotacion_izquierda_izquierda(self):
        """3, 2, 1 -> rotación simple a la derecha."""
        self.verificar_forma_perfecta([3, 2, 1])

    def test_rotacion_derecha_derecha(self):
        """1, 2, 3 -> rotación simple a la izquierda."""
        self.verificar_forma_perfecta([1, 2, 3])

    def test_rotacion_izquierda_derecha(self):
        """3, 1, 2 -> rotación doble: izquierda sobre el hijo, derecha sobre el nodo."""
        self.verificar_forma_perfecta([3, 1, 2])

    def test_rotacion_derecha_izquierda(self):
        """1, 3, 2 -> rotación doble: derecha sobre el hijo, izquierda sobre el nodo."""
        self.verificar_forma_perfecta([1, 3, 2])

    def test_secuencia_creciente_queda_equilibrada(self):
        """El peor caso de un BST simple (altura 1000) aquí queda logarítmico."""
        ids = list(range(1, 1001))
        arbol = construir(ids)
        self.verificar(arbol, ids)
        self.assertLess(arbol.altura(), altura_maxima_teorica(1000))

    def test_secuencia_decreciente_queda_equilibrada(self):
        ids = list(range(1000, 0, -1))
        arbol = construir(ids)
        self.verificar(arbol, ids)
        self.assertLess(arbol.altura(), altura_maxima_teorica(1000))

    def test_equilibrio_se_mantiene_en_cada_insercion(self):
        arbol = ArbolAVL()
        rng = random.Random(3)
        ids = list(range(200))
        rng.shuffle(ids)
        puestos = []
        for i in ids:
            arbol.insertar(crear(i))
            puestos.append(i)
            self.verificar(arbol, puestos)

    # ------------------------------------------------------------------
    # Inserción: duplicados
    # ------------------------------------------------------------------
    def test_insertar_duplicado(self):
        """Un ID repetido se rechaza y el árbol queda intacto."""
        arbol = construir([10, 20, 30])
        original = arbol.buscar(20)
        with self.assertRaises(ValueError):
            arbol.insertar(crear(20, Prioridad.ALTA))
        self.assertEqual(len(arbol), 3)
        self.assertIs(arbol.buscar(20), original)
        self.verificar(arbol, [10, 20, 30])

    # ------------------------------------------------------------------
    # Eliminación: casos del nodo
    # ------------------------------------------------------------------
    def test_eliminar_hoja(self):
        arbol = construir([20, 10, 30])
        arbol.eliminar(10)
        self.assertIsNone(arbol.buscar(10))
        self.verificar(arbol, [20, 30])

    def test_eliminar_nodo_con_un_hijo(self):
        """Su hijo ocupa su lugar."""
        arbol = construir([20, 10, 30, 5])
        arbol.eliminar(10)
        self.assertEqual(arbol.raiz.izq.tarea.id, 5)
        self.verificar(arbol, [20, 30, 5])

    def test_eliminar_nodo_con_dos_hijos(self):
        """Lo reemplaza su sucesor inorden (el mínimo del subárbol derecho)."""
        arbol = construir([20, 10, 30, 5, 15, 25, 35])
        arbol.eliminar(20)
        self.assertEqual(arbol.raiz.tarea.id, 25)
        self.assertIsNone(arbol.buscar(20))
        self.verificar(arbol, [10, 30, 5, 15, 25, 35])

    def test_eliminar_unico_nodo(self):
        arbol = construir([7])
        arbol.eliminar(7)
        self.assertIsNone(arbol.raiz)
        self.assertEqual(len(arbol), 0)
        self.assertEqual(arbol.altura(), 0)

    def test_eliminar_devuelve_la_tarea(self):
        arbol = construir([10, 20, 30])
        eliminada = arbol.eliminar(20)
        self.assertEqual(eliminada.id, 20)
        self.assertEqual(eliminada.descripcion, "tarea 20")
        self.assertIsNone(arbol.buscar(20))

    def test_eliminar_inexistente(self):
        arbol = construir([10, 20, 30])
        with self.assertRaises(KeyError):
            arbol.eliminar(99)
        self.assertEqual(len(arbol), 3)
        self.verificar(arbol, [10, 20, 30])

    # ------------------------------------------------------------------
    # Eliminación: rebalanceo
    # ------------------------------------------------------------------
    def test_eliminar_rotacion_simple_con_hijo_en_equilibrio_perfecto(self):
        """Caso sutil de la eliminación: el hijo pesado tiene factor 0.

        Al borrar 40 la raíz (20) queda con factor +2 y su hijo izquierdo (10)
        con factor 0. Ahí basta UNA rotación simple a la derecha; una doble
        dejaría el árbol desbalanceado.
        """
        arbol = construir([20, 10, 30, 5, 15, 40, 2, 7, 12, 17])
        self.assertEqual(arbol.raiz.tarea.id, 20)
        arbol.eliminar(40)
        self.assertEqual(arbol.raiz.tarea.id, 10)
        self.verificar(arbol, [20, 10, 30, 5, 15, 2, 7, 12, 17])

    def test_eliminar_rotacion_doble(self):
        """Borrar 30 deja la raíz con factor +2 e hijo con factor -1: izq-der."""
        arbol = construir([20, 10, 30, 15])
        arbol.eliminar(30)
        self.assertEqual(arbol.raiz.tarea.id, 15)
        self.assertEqual(arbol.raiz.izq.tarea.id, 10)
        self.assertEqual(arbol.raiz.der.tarea.id, 20)
        self.verificar(arbol, [20, 10, 15])

    def test_eliminar_todo_en_orden_aleatorio(self):
        rng = random.Random(11)
        ids = list(range(1, 101))
        rng.shuffle(ids)
        arbol = construir(ids)
        restantes = set(ids)
        rng.shuffle(ids)
        for i in ids:
            arbol.eliminar(i)
            restantes.remove(i)
            self.verificar(arbol, restantes)
        self.assertIsNone(arbol.raiz)
        self.assertEqual(arbol.altura(), 0)

    # ------------------------------------------------------------------
    # Robustez: operaciones mezcladas contra un conjunto de referencia
    # ------------------------------------------------------------------
    def test_operaciones_aleatorias_contra_referencia(self):
        rng = random.Random(2026)
        for _ in range(30):
            arbol = ArbolAVL()
            ref = set()
            for _ in range(600):
                i = rng.randint(0, 200)
                if rng.random() < 0.55:
                    if i in ref:
                        with self.assertRaises(ValueError):
                            arbol.insertar(crear(i))
                    else:
                        arbol.insertar(crear(i))
                        ref.add(i)
                else:
                    if i in ref:
                        self.assertEqual(arbol.eliminar(i).id, i)
                        ref.remove(i)
                    else:
                        with self.assertRaises(KeyError):
                            arbol.eliminar(i)
                self.verificar(arbol, ref)


if __name__ == "__main__":
    unittest.main()