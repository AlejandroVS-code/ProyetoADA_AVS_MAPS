"""Árbol AVL indexado por el ID único de cada tarea.

Invariante AVL: en todo nodo, |altura(izq) - altura(der)| <= 1.
La clave de ordenamiento es tarea.id (no clave_orden()).
"""
from typing import List, Optional

from src.tarea import Tarea


class Nodo:
    def __init__(self, tarea: Tarea):
        self.tarea = tarea
        self.izq: Optional["Nodo"] = None
        self.der: Optional["Nodo"] = None
        self.altura = 1  # una hoja tiene altura 1; un subárbol vacío, 0


class ArbolAVL:
    def __init__(self):
        self.raiz: Optional[Nodo] = None
        self._tamano = 0

    def __len__(self) -> int:
        return self._tamano

    # ------------------------------------------------------------------
    # Altura y factor de balance
    # ------------------------------------------------------------------
    def _altura(self, nodo: Optional[Nodo]) -> int:
        return nodo.altura if nodo is not None else 0

    def _actualizar_altura(self, nodo: Nodo) -> None:
        nodo.altura = 1 + max(self._altura(nodo.izq), self._altura(nodo.der))

    def _factor_balance(self, nodo: Optional[Nodo]) -> int:
        if nodo is None:
            return 0
        return self._altura(nodo.izq) - self._altura(nodo.der)

    def altura(self) -> int:
        return self._altura(self.raiz)

    # ------------------------------------------------------------------
    # Rotaciones (devuelven la nueva raíz del subárbol)
    # ------------------------------------------------------------------
    def _rot_der(self, y: Nodo) -> Nodo:
        x = y.izq
        t2 = x.der
        x.der = y
        y.izq = t2
        self._actualizar_altura(y)  # y quedó abajo: primero él
        self._actualizar_altura(x)
        return x

    def _rot_izq(self, x: Nodo) -> Nodo:
        y = x.der
        t2 = y.izq
        y.izq = x
        x.der = t2
        self._actualizar_altura(x)  # x quedó abajo: primero él
        self._actualizar_altura(y)
        return y

    def _rebalancear(self, nodo: Nodo) -> Nodo:
        self._actualizar_altura(nodo)
        fb = self._factor_balance(nodo)

        if fb > 1:  # pesado a la izquierda
            if self._factor_balance(nodo.izq) < 0:   # caso izq-der
                nodo.izq = self._rot_izq(nodo.izq)
            return self._rot_der(nodo)               # caso izq-izq (o tras el giro previo)

        if fb < -1:  # pesado a la derecha
            if self._factor_balance(nodo.der) > 0:   # caso der-izq
                nodo.der = self._rot_der(nodo.der)
            return self._rot_izq(nodo)               # caso der-der (o tras el giro previo)

        return nodo

    # ------------------------------------------------------------------
    # Búsqueda
    # ------------------------------------------------------------------
    def buscar(self, id: int) -> Optional[Tarea]:
        actual = self.raiz
        while actual is not None:
            if id == actual.tarea.id:
                return actual.tarea
            actual = actual.izq if id < actual.tarea.id else actual.der
        return None

    # ------------------------------------------------------------------
    # Inserción
    # ------------------------------------------------------------------
    def insertar(self, tarea: Tarea) -> None:
        # Se valida antes de tocar el árbol: si falla, no queda modificado.
        if self.buscar(tarea.id) is not None:
            raise ValueError(f"Ya existe una tarea con ID {tarea.id}")
        self.raiz = self._insertar(self.raiz, tarea)
        self._tamano += 1

    def _insertar(self, nodo: Optional[Nodo], tarea: Tarea) -> Nodo:
        if nodo is None:
            return Nodo(tarea)
        if tarea.id < nodo.tarea.id:
            nodo.izq = self._insertar(nodo.izq, tarea)
        else:
            nodo.der = self._insertar(nodo.der, tarea)
        return self._rebalancear(nodo)

    # ------------------------------------------------------------------
    # Eliminación
    # ------------------------------------------------------------------
    def eliminar(self, id: int) -> Tarea:
        eliminada = self.buscar(id)
        if eliminada is None:
            raise KeyError(id)
        self.raiz = self._eliminar(self.raiz, id)
        self._tamano -= 1
        return eliminada

    def _minimo(self, nodo: Nodo) -> Nodo:
        while nodo.izq is not None:
            nodo = nodo.izq
        return nodo

    def _eliminar(self, nodo: Nodo, id: int) -> Optional[Nodo]:
        if id < nodo.tarea.id:
            nodo.izq = self._eliminar(nodo.izq, id)
        elif id > nodo.tarea.id:
            nodo.der = self._eliminar(nodo.der, id)
        else:
            if nodo.izq is None:      # 0 hijos o solo hijo derecho
                return nodo.der
            if nodo.der is None:      # solo hijo izquierdo
                return nodo.izq
            # 2 hijos: se reemplaza por el sucesor inorden
            sucesor = self._minimo(nodo.der)
            nodo.tarea = sucesor.tarea
            nodo.der = self._eliminar(nodo.der, sucesor.tarea.id)
        return self._rebalancear(nodo)

    # ------------------------------------------------------------------
    # Recorrido y verificación
    # ------------------------------------------------------------------
    def inorden(self) -> List[Tarea]:
        resultado: List[Tarea] = []
        self._inorden(self.raiz, resultado)
        return resultado

    def _inorden(self, nodo: Optional[Nodo], acumulado: List[Tarea]) -> None:
        if nodo is None:
            return
        self._inorden(nodo.izq, acumulado)
        acumulado.append(nodo.tarea)
        self._inorden(nodo.der, acumulado)

    def esta_balanceado(self) -> bool:
        """True si todo factor está en {-1, 0, 1} y las alturas guardadas son correctas."""
        def revisar(nodo: Optional[Nodo]) -> int:
            if nodo is None:
                return 0
            hi = revisar(nodo.izq)
            if hi == -1:
                return -1
            hd = revisar(nodo.der)
            if hd == -1:
                return -1
            if abs(hi - hd) > 1:
                return -1
            real = 1 + max(hi, hd)
            if nodo.altura != real:
                return -1
            return real

        return revisar(self.raiz) != -1