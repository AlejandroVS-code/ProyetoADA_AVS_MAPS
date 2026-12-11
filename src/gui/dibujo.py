"""Dibujo de las estructuras de datos en el Canvas de Tkinter.

Este módulo SOLO LEE las estructuras (nunca las modifica) y es idempotente:
cada llamada borra el canvas y lo dibuja completo otra vez. Por eso se puede
llamar tras cada cambio de datos y cada vez que el canvas cambia de tamaño.

Contrato con gui/app.py:
    dibujar_arbol(canvas, arbol)         # arbol: ArbolAVL (usa .raiz, .tarea, .izq, .der, .altura)
    dibujar_heap(canvas, lista_tareas)   # arreglo del heap: hijos de i en 2*i+1 y 2*i+2
"""
from src.gui.tema import (ACENTO, COLORES_PRIORIDAD, TARJETA, TEXTO,
                          TEXTO_SUAVE, fuente)
from src.tarea import Prioridad

COLORES = COLORES_PRIORIDAD
COLOR_DEFECTO = "#DDDDDD"
COLOR_LINEA = "#CFCBC2"          # líneas suaves entre nodos
COLOR_TEXTO_VACIO = TEXTO_SUAVE

ANCHO_INICIAL = 600       # tamaño supuesto si Tkinter aún no dibujó el canvas (devuelve 1)
ALTO_INICIAL = 400
TAMANO_MINIMO = 100       # nunca se dibuja en un área menor a esto
MARGEN = 24
MARGEN_SUPERIOR = 44      # espacio reservado para la leyenda de colores
RADIO_MAX = 22
RADIO_MIN = 3
RADIO_CON_TEXTO = 9       # con un nodo más pequeño que esto no cabe el ID


# ----------------------------------------------------------------------
# Utilidades comunes
# ----------------------------------------------------------------------
def _tamano(canvas):
    """Tamaño real del canvas; si aún no se ha dibujado, uno razonable."""
    ancho = canvas.winfo_width()
    alto = canvas.winfo_height()
    if ancho <= 1:
        ancho = ANCHO_INICIAL
    if alto <= 1:
        alto = ALTO_INICIAL
    return max(ancho, TAMANO_MINIMO), max(alto, TAMANO_MINIMO)


def _color(tarea):
    return COLORES.get(tarea.prioridad, COLOR_DEFECTO)


def _mensaje_vacio(canvas, ancho, alto, texto):
    canvas.create_text(ancho / 2, alto / 2 - 10, text=texto,
                       fill=TEXTO, font=fuente(12, "bold"))
    canvas.create_text(ancho / 2, alto / 2 + 14,
                       text="Agrega una tarea para verla aquí.",
                       fill=COLOR_TEXTO_VACIO, font=fuente(10))


def _leyenda(canvas, ancho, nota=None):
    """Puntos de color por prioridad y, a la derecha, una nota explicativa."""
    x = MARGEN
    for texto, prioridad in (("Alta", Prioridad.ALTA),
                             ("Media", Prioridad.MEDIA),
                             ("Baja", Prioridad.BAJA)):
        canvas.create_oval(x, 16, x + 10, 26, fill=COLORES[prioridad], outline="")
        canvas.create_text(x + 16, 21, text=texto, anchor="w",
                           fill=COLOR_TEXTO_VACIO, font=fuente(9))
        x += 66
    if nota and ancho >= x + 200:
        canvas.create_text(ancho - MARGEN, 21, text=nota, anchor="e",
                           fill=COLOR_TEXTO_VACIO, font=fuente(9))


def _dibujar_nodo(canvas, x, y, r, tarea, resaltar=False, altura=None):
    if resaltar:   # aro de acento alrededor de la tarea más urgente
        canvas.create_oval(x - r - 4, y - r - 4, x + r + 4, y + r + 4,
                           outline=ACENTO, width=2)
    canvas.create_oval(x - r, y - r, x + r, y + r,
                       fill=_color(tarea), outline="")
    if r >= RADIO_CON_TEXTO:
        canvas.create_text(x, y, text=str(tarea.id), fill=TEXTO,
                           font=fuente(max(7, int(r * 0.65)), "bold"))
    if altura is not None and r >= 12:
        canvas.create_text(x + r, y - r, text=f"h={altura}", anchor="sw",
                           font=fuente(7), fill=COLOR_TEXTO_VACIO)


# ----------------------------------------------------------------------
# Árbol AVL
# ----------------------------------------------------------------------
def _asignar_posiciones(nodo, profundidad, estado, posiciones):
    """Recorrido inorden: la columna de cada nodo es su lugar en el orden.

    Así dos nodos nunca comparten columna y los hijos izquierdos quedan a la
    izquierda de su padre y los derechos a su derecha (el dibujo no se cruza).
    """
    if nodo is None:
        return
    _asignar_posiciones(nodo.izq, profundidad + 1, estado, posiciones)
    posiciones[id(nodo)] = (estado["columna"], profundidad)
    estado["columna"] += 1
    estado["profundidad_max"] = max(estado["profundidad_max"], profundidad)
    _asignar_posiciones(nodo.der, profundidad + 1, estado, posiciones)


def dibujar_arbol(canvas, arbol):
    """Dibuja el AVL: cada nodo con su ID, color por prioridad y su altura."""
    canvas.delete("all")
    ancho, alto = _tamano(canvas)
    if arbol.raiz is None:
        _mensaje_vacio(canvas, ancho, alto, "El árbol está vacío")
        return
    _leyenda(canvas, ancho, "h = altura del nodo")

    posiciones = {}
    estado = {"columna": 0, "profundidad_max": 0}
    _asignar_posiciones(arbol.raiz, 0, estado, posiciones)
    n = estado["columna"]
    niveles = estado["profundidad_max"] + 1

    dx = (ancho - 2 * MARGEN) / n
    dy = (alto - MARGEN_SUPERIOR - MARGEN) / niveles
    r = max(RADIO_MIN, min(RADIO_MAX, dx * 0.45, dy * 0.4))

    def centro(nodo):
        columna, profundidad = posiciones[id(nodo)]
        return (MARGEN + (columna + 0.5) * dx,
                MARGEN_SUPERIOR + (profundidad + 0.5) * dy)

    # Primero las líneas y después los nodos, para que el círculo tape la línea.
    nodos = []
    pila = [arbol.raiz]
    while pila:
        nodo = pila.pop()
        nodos.append(nodo)
        x, y = centro(nodo)
        for hijo in (nodo.izq, nodo.der):
            if hijo is not None:
                hx, hy = centro(hijo)
                canvas.create_line(x, y, hx, hy, fill=COLOR_LINEA, width=1.5)
                pila.append(hijo)

    for nodo in nodos:
        x, y = centro(nodo)
        _dibujar_nodo(canvas, x, y, r, nodo.tarea, altura=nodo.altura)


# ----------------------------------------------------------------------
# Montículo
# ----------------------------------------------------------------------
def dibujar_heap(canvas, lista_tareas):
    """Dibuja el heap como árbol binario completo a partir de su arreglo.

    Hijo izquierdo de i en 2*i+1 y derecho en 2*i+2. El nodo 0 (la tarea más
    urgente) se resalta con un aro de acento.
    """
    canvas.delete("all")
    ancho, alto = _tamano(canvas)
    n = len(lista_tareas)
    if n == 0:
        _mensaje_vacio(canvas, ancho, alto, "El montículo está vacío")
        return
    _leyenda(canvas, ancho, "El aro marca la tarea más urgente")

    niveles = n.bit_length()                     # niveles de un árbol completo de n nodos
    ancho_util = ancho - 2 * MARGEN
    dy = (alto - MARGEN_SUPERIOR - MARGEN) / niveles
    ranura_ultimo_nivel = ancho_util / (2 ** (niveles - 1))
    r = max(RADIO_MIN, min(RADIO_MAX, ranura_ultimo_nivel * 0.45, dy * 0.4))

    def centro(i):
        nivel = (i + 1).bit_length() - 1         # nivel de la posición i del arreglo
        posicion = i - (2 ** nivel - 1)          # lugar dentro de su nivel
        ranura = ancho_util / (2 ** nivel)       # cada nivel se reparte todo el ancho
        return (MARGEN + (posicion + 0.5) * ranura,
                MARGEN_SUPERIOR + (nivel + 0.5) * dy)

    for i in range(1, n):
        x, y = centro(i)
        px, py = centro((i - 1) // 2)
        canvas.create_line(px, py, x, y, fill=COLOR_LINEA, width=1.5)

    for i, tarea in enumerate(lista_tareas):
        x, y = centro(i)
        _dibujar_nodo(canvas, x, y, r, tarea, resaltar=(i == 0))


# ----------------------------------------------------------------------
# Prueba visual: py -m src.gui.dibujo   (desde la raíz del repositorio)
# ----------------------------------------------------------------------
if __name__ == "__main__":
    import random
    import tkinter as tk
    from datetime import date

    from src.avl import ArbolAVL
    from src.heap import MonticuloPrioridad
    from src.tarea import Tarea

    from src.gui.tema import aplicar_tema

    ventana = tk.Tk()
    aplicar_tema(ventana)
    ventana.title("Prueba de dibujo.py")
    ventana.geometry("1000x420")
    canvas_avl = tk.Canvas(ventana, background=TARJETA, highlightthickness=0)
    canvas_heap = tk.Canvas(ventana, background=TARJETA, highlightthickness=0)
    canvas_avl.pack(side="left", fill="both", expand=True)
    canvas_heap.pack(side="left", fill="both", expand=True)

    avl = ArbolAVL()
    heap = MonticuloPrioridad()
    azar = random.Random(1)
    for i in range(1, 16):
        t = Tarea(i, f"tarea {i}", azar.choice(list(Prioridad)), date(2026, 12, 15))
        avl.insertar(t)
        heap.insertar(t)

    def redibujar(_evento=None):
        dibujar_arbol(canvas_avl, avl)
        dibujar_heap(canvas_heap, heap.a_lista())

    canvas_avl.bind("<Configure>", redibujar)
    canvas_heap.bind("<Configure>", redibujar)
    ventana.mainloop()