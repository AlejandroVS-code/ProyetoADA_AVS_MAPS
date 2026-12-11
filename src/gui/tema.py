
"""Tema visual de la aplicación: colores, tipografía y estilos de ttk.

Todo el aspecto de la interfaz vive aquí. Para cambiar la paleta basta con
editar las constantes de este archivo; ni app.py ni dibujo.py llevan colores
propios (salvo los que importan de aquí).
"""
import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk

from src.tarea import Prioridad

# --- Paleta -----------------------------------------------------------
FONDO = "#F5F4F0"          # fondo de la ventana (blanco cálido)
TARJETA = "#FFFFFF"        # paneles y tablas
TEXTO = "#2E3440"
TEXTO_SUAVE = "#7B8190"
BORDE = "#E3E1DB"
ACENTO = "#3E5C76"         # único color de énfasis (azul pizarra)
ACENTO_OSCURO = "#2F4A62"
SELECCION = "#E6ECF2"
FILA_ALTERNA = "#FAF9F6"
OK = "#3F7D58"
ERROR = "#B5483A"

# Un solo juego de colores para prioridades: tabla, leyenda y dibujos.
COLORES_PRIORIDAD = {
    Prioridad.ALTA: "#E58E7E",
    Prioridad.MEDIA: "#EBC46B",
    Prioridad.BAJA: "#8CC3A0",
}

_FAMILIAS_PREFERIDAS = ("Segoe UI", "Inter", "SF Pro Text", "Helvetica Neue",
                        "Noto Sans", "DejaVu Sans")


# --- Tipografía -------------------------------------------------------
def _familia() -> str:
    disponibles = set(tkfont.families())
    for nombre in _FAMILIAS_PREFERIDAS:
        if nombre in disponibles:
            return nombre
    return tkfont.nametofont("TkDefaultFont").actual("family")


def fuente(tamano: int, estilo: str = ""):
    """Tupla de fuente con la misma familia que usa toda la aplicación."""
    familia = tkfont.nametofont("TkDefaultFont").actual("family")
    return (familia, tamano, estilo) if estilo else (familia, tamano)


# --- Estilos ----------------------------------------------------------
def _boton(estilo, fondo, texto, activo, presionado=None):
    s = ttk.Style()
    s.configure(estilo, background=fondo, foreground=texto, borderwidth=0,
                relief="flat", padding=(14, 8), focusthickness=0,
                focuscolor=fondo, bordercolor=fondo, lightcolor=fondo,
                darkcolor=fondo)
    s.map(estilo,
          background=[("disabled", fondo), ("pressed", presionado or activo),
                      ("active", activo)],
          foreground=[("disabled", TEXTO_SUAVE)],
          bordercolor=[("pressed", presionado or activo), ("active", activo)],
          lightcolor=[("pressed", presionado or activo), ("active", activo)],
          darkcolor=[("pressed", presionado or activo), ("active", activo)])


def aplicar_tema(raiz: tk.Tk) -> None:
    """Configura fuentes y estilos de ttk para toda la aplicación."""
    familia = _familia()
    for nombre in ("TkDefaultFont", "TkTextFont", "TkMenuFont",
                   "TkHeadingFont", "TkCaptionFont"):
        tkfont.nametofont(nombre).configure(family=familia, size=10)

    raiz.configure(background=FONDO)
    raiz.option_add("*TCombobox*Listbox.background", TARJETA)
    raiz.option_add("*TCombobox*Listbox.foreground", TEXTO)

    s = ttk.Style(raiz)
    s.theme_use("clam")
    s.configure(".", background=FONDO, foreground=TEXTO, bordercolor=BORDE,
                focuscolor=FONDO, troughcolor=FONDO)

    # Marcos y etiquetas
    s.configure("TFrame", background=FONDO)
    s.configure("Tarjeta.TFrame", background=TARJETA)
    s.configure("TLabel", background=FONDO, foreground=TEXTO)
    s.configure("Tarjeta.TLabel", background=TARJETA, foreground=TEXTO)
    s.configure("Titulo.TLabel", font=fuente(19, "bold"))
    s.configure("Subtitulo.TLabel", foreground=TEXTO_SUAVE)
    s.configure("Campo.TLabel", background=TARJETA, foreground=TEXTO_SUAVE,
                font=fuente(9))
    s.configure("Mini.TLabel", background=TARJETA, foreground=TEXTO_SUAVE,
                font=fuente(8, "bold"))
    s.configure("Destacado.TLabel", background=TARJETA, font=fuente(12, "bold"))
    s.configure("Detalle.TLabel", background=TARJETA, foreground=TEXTO_SUAVE)
    s.configure("Vacio.TLabel", background=TARJETA, foreground=TEXTO_SUAVE)

    # Campos de texto
    s.configure("TEntry", fieldbackground="#FFFFFF", foreground=TEXTO,
                insertcolor=TEXTO, padding=7, bordercolor=BORDE,
                lightcolor=BORDE, darkcolor=BORDE)
    s.map("TEntry",
          bordercolor=[("focus", ACENTO)],
          lightcolor=[("focus", ACENTO)],
          darkcolor=[("focus", ACENTO)])

    # Botones
    _boton("TButton", "#ECEAE4", TEXTO, "#E0DDD5", "#D6D3CA")
    _boton("Acento.TButton", ACENTO, "#FFFFFF", ACENTO_OSCURO)
    s.map("Acento.TButton", foreground=[("disabled", "#FFFFFF")])
    _boton("Peligro.TButton", "#F5E7E4", ERROR, "#EDD3CE")
    _boton("Discreto.TButton", TARJETA, TEXTO_SUAVE, TARJETA)
    s.map("Discreto.TButton", foreground=[("active", TEXTO)])

    # Selector de prioridad (tres botones tipo "píldora")
    for prioridad, color in COLORES_PRIORIDAD.items():
        estilo = f"{prioridad.name.capitalize()}.Toolbutton"
        s.configure(estilo, background="#F0EEE9", foreground=TEXTO_SUAVE,
                    borderwidth=0, relief="flat", padding=(0, 7),
                    anchor="center", focusthickness=0, focuscolor="#F0EEE9",
                    bordercolor="#F0EEE9", lightcolor="#F0EEE9",
                    darkcolor="#F0EEE9")
        s.map(estilo,
              background=[("selected", color), ("active", "#E6E3DC")],
              foreground=[("selected", TEXTO)],
              bordercolor=[("selected", color)],
              lightcolor=[("selected", color)],
              darkcolor=[("selected", color)])

    # Tabla
    s.configure("Treeview", background=TARJETA, fieldbackground=TARJETA,
                foreground=TEXTO, rowheight=34, borderwidth=0, relief="flat")
    s.map("Treeview",
          background=[("selected", SELECCION)],
          foreground=[("selected", TEXTO)])
    s.configure("Treeview.Heading", background=TARJETA, foreground=TEXTO_SUAVE,
                relief="flat", borderwidth=0, padding=(8, 10),
                font=fuente(9, "bold"))
    s.map("Treeview.Heading", background=[("active", TARJETA)])
    s.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])

    # Barra de desplazamiento fina y sin flechas
    s.layout("Vertical.TScrollbar", [
        ("Vertical.Scrollbar.trough", {"sticky": "ns", "children": [
            ("Vertical.Scrollbar.thumb", {"expand": "1", "sticky": "nswe"})]})])
    s.configure("Vertical.TScrollbar", background="#D9D6CE", troughcolor=TARJETA,
                bordercolor=TARJETA, lightcolor="#D9D6CE", darkcolor="#D9D6CE",
                width=8, relief="flat")
    s.map("Vertical.TScrollbar", background=[("active", "#C4C0B6")])

    # Pestañas
    s.configure("TNotebook", background=FONDO, borderwidth=0,
                tabmargins=(0, 0, 0, 0), bordercolor=BORDE, lightcolor=BORDE,
                darkcolor=BORDE)
    s.configure("TNotebook.Tab", background=FONDO, foreground=TEXTO_SUAVE,
                padding=(18, 9), borderwidth=0, bordercolor=FONDO,
                lightcolor=FONDO, darkcolor=FONDO, focuscolor=FONDO)
    s.map("TNotebook.Tab",
          background=[("selected", TARJETA), ("active", "#EDEBE5")],
          foreground=[("selected", TEXTO)],
          bordercolor=[("selected", BORDE)],
          lightcolor=[("selected", TARJETA)],
          darkcolor=[("selected", BORDE)])