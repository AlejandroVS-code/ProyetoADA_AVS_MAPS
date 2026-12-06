"""Montículo binario para la cola de prioridad.

Responsable: Alejandro Valencia Sandoval.

Es un min-heap sobre Tarea.clave_orden(), por lo que la raíz es siempre la
tarea más urgente. Se mantiene un diccionario id -> posición para poder
eliminar y actualizar por ID en O(log n). Cada intercambio de elementos
actualiza ese diccionario.
"""
from src.tarea import Tarea


class MonticuloPrioridad:
    def __init__(self):
        self._datos = []   # list[Tarea]
        self._pos = {}     # dict[int, int]: id -> índice en _datos

    def __len__(self):
        return len(self._datos)

    def insertar(self, tarea: Tarea) -> None:
        """Inserta la tarea y restaura la propiedad del heap. O(log n).

        Lanza ValueError si ya hay una tarea con ese ID (evita dejar
        corrupto el diccionario de posiciones).
        """
        if tarea.id in self._pos:
            raise ValueError(f"Ya existe una tarea con ID {tarea.id}")
        self._datos.append(tarea)
        i = len(self._datos) - 1
        self._pos[tarea.id] = i
        self._subir(i)

    def extraer_max(self) -> Tarea:
        """Quita y devuelve la tarea más prioritaria. O(log n).

        Lanza IndexError si el heap está vacío.
        """
        if not self._datos:
            raise IndexError("El montículo está vacío")
        return self._quitar_en(0)

    def ver_max(self) -> Tarea:
        """Devuelve (sin quitar) la tarea más prioritaria. O(1)."""
        if not self._datos:
            raise IndexError("El montículo está vacío")
        return self._datos[0]

    def eliminar(self, id: int) -> Tarea:
        """Elimina la tarea con ese ID y la devuelve. O(log n).

        Lanza KeyError si no existe.
        """
        if id not in self._pos:
            raise KeyError(id)
        return self._quitar_en(self._pos[id])

    def actualizar(self, tarea: Tarea) -> None:
        """Reemplaza la tarea con el mismo ID y reacomoda. O(log n).

        Lanza KeyError si no existe.
        """
        if tarea.id not in self._pos:
            raise KeyError(tarea.id)
        i = self._pos[tarea.id]
        self._datos[i] = tarea
        self._subir(i)
        self._bajar(self._pos[tarea.id])

    def a_lista(self) -> list:
        """Copia del arreglo interno (orden de heap), para dibujarlo."""
        return list(self._datos)

    # --- auxiliares privados ---
    def _quitar_en(self, i: int) -> Tarea:
        """Quita el elemento de la posición i y repara el heap."""
        ultimo = len(self._datos) - 1
        self._intercambiar(i, ultimo)
        tarea = self._datos.pop()
        del self._pos[tarea.id]
        if i < len(self._datos):
            movida = self._datos[i]
            self._subir(i)
            self._bajar(self._pos[movida.id])
        return tarea

    def _subir(self, i: int) -> None:
        while i > 0:
            padre = (i - 1) // 2
            if self._datos[i].clave_orden() < self._datos[padre].clave_orden():
                self._intercambiar(i, padre)
                i = padre
            else:
                break

    def _bajar(self, i: int) -> None:
        n = len(self._datos)
        while True:
            izq, der = 2 * i + 1, 2 * i + 2
            menor = i
            if izq < n and self._datos[izq].clave_orden() < self._datos[menor].clave_orden():
                menor = izq
            if der < n and self._datos[der].clave_orden() < self._datos[menor].clave_orden():
                menor = der
            if menor == i:
                break
            self._intercambiar(i, menor)
            i = menor

    def _intercambiar(self, i: int, j: int) -> None:
        """Intercambia posiciones y actualiza self._pos."""
        if i == j:
            return
        d = self._datos
        d[i], d[j] = d[j], d[i]
        self._pos[d[i].id] = i
        self._pos[d[j].id] = j