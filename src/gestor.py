"""Coordina el montículo y el árbol AVL manteniéndolos sincronizados.

Responsable: Alejandro Valencia.

Es la ÚNICA clase que modifica las dos estructuras. La GUI solo llama
a este gestor. Recibe las estructuras por parámetro para poder probarlo
con versiones falsas mientras la otra persona termina su parte.

Contrato usado de cada estructura:
  heap: insertar, extraer_max, eliminar, actualizar
  avl:  insertar, buscar, eliminar, inorden
"""
from src.tarea import Tarea


class GestorTareas:
    def __init__(self, heap, avl):
        self.heap = heap
        self.avl = avl

    def agregar(self, tarea: Tarea) -> None:
        """Inserta en el AVL y en el heap.

        Lanza ValueError si el ID ya existe, sin modificar ninguna estructura.
        """
        if self.avl.buscar(tarea.id) is not None:
            raise ValueError(f"Ya existe una tarea con ID {tarea.id}")
        self.avl.insertar(tarea)
        try:
            self.heap.insertar(tarea)
        except Exception:
            # si el heap falla, se deshace lo hecho en el AVL
            self.avl.eliminar(tarea.id)
            raise

    def buscar(self, id: int):
        """Consulta el AVL. Devuelve la Tarea o None."""
        return self.avl.buscar(id)

    def completar_mas_prioritaria(self) -> Tarea:
        """Extrae la raíz del heap y elimina esa tarea del AVL.

        Lanza IndexError si no hay tareas pendientes.
        """
        tarea = self.heap.extraer_max()
        self.avl.eliminar(tarea.id)
        return tarea

    def eliminar(self, id: int) -> Tarea:
        """Elimina por ID de ambas estructuras. KeyError si no existe."""
        if self.avl.buscar(id) is None:
            raise KeyError(id)
        self.heap.eliminar(id)
        return self.avl.eliminar(id)

    def actualizar(self, tarea: Tarea) -> None:
        """Actualiza la tarea (mismo ID) en ambas estructuras.

        El AVL no tiene operación de actualizar: se elimina y se vuelve a
        insertar la tarea nueva, lo que sigue siendo O(log n).
        KeyError si el ID no existe.
        """
        if self.avl.buscar(tarea.id) is None:
            raise KeyError(tarea.id)
        self.heap.actualizar(tarea)
        self.avl.eliminar(tarea.id)
        self.avl.insertar(tarea)

    def listar(self) -> list:
        """Todas las tareas ordenadas por ID (recorrido inorden del AVL)."""
        return self.avl.inorden()