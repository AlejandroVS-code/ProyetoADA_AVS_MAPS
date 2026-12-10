
"""Punto de entrada: gestor de tareas con montículo (cola de prioridad) y árbol AVL.

Ejecutar desde la raíz del repositorio:
    py main.py        (Windows)
    python3 main.py   (Linux / macOS)
"""
from src.avl import ArbolAVL
from src.gestor import GestorTareas
from src.gui.app import AplicacionTareas
from src.heap import MonticuloPrioridad


def main():
    # El gestor es el único que modifica las estructuras; la interfaz solo lo llama.
    gestor = GestorTareas(MonticuloPrioridad(), ArbolAVL())
    ventana = AplicacionTareas(gestor)
    ventana.mainloop()


if __name__ == "__main__":
    main()