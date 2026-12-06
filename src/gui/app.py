"""Ventana principal de la aplicación (Tkinter).

Responsable: Persona A.

La interfaz solo llama a GestorTareas para modificar datos y a
gui/dibujo.py para dibujar las estructuras. Del heap y del AVL solo LEE
(ver_max, a_lista) para mostrar información; nunca los modifica.
"""
import tkinter as tk
from datetime import date, timedelta
from tkinter import ttk

from src.gui.dibujo import dibujar_arbol, dibujar_heap
from src.tarea import Prioridad, Tarea

ETIQUETAS = {"Baja": Prioridad.BAJA, "Media": Prioridad.MEDIA, "Alta": Prioridad.ALTA}
NOMBRES = {p: nombre for nombre, p in ETIQUETAS.items()}

COLOR_OK = "#1b5e20"
COLOR_ERROR = "#b71c1c"


class AplicacionTareas(tk.Tk):
    def __init__(self, gestor):
        super().__init__()
        self.title("Gestor de tareas - Heap + AVL")
        self.gestor = gestor
        self._crear_widgets()
        self._refrescar()

    # ------------------------------------------------------------------
    # Construcción de la interfaz
    # ------------------------------------------------------------------
    def _crear_widgets(self):
        self.geometry("1100x650")
        self.minsize(900, 550)

        self.var_id = tk.StringVar()
        self.var_desc = tk.StringVar()
        self.var_prioridad = tk.StringVar(value="Media")
        self.var_venc = tk.StringVar(value=self._fecha_por_defecto())
        self.var_urgente = tk.StringVar()
        self.var_mensaje = tk.StringVar()

        # --- formulario ---
        form = ttk.LabelFrame(self, text="Tarea", padding=8)
        form.pack(fill="x", padx=10, pady=(10, 4))

        ttk.Label(form, text="ID").grid(row=0, column=0, sticky="w")
        ttk.Entry(form, textvariable=self.var_id, width=10).grid(
            row=0, column=1, padx=(4, 14))

        ttk.Label(form, text="Descripción").grid(row=0, column=2, sticky="w")
        ttk.Entry(form, textvariable=self.var_desc, width=36).grid(
            row=0, column=3, padx=(4, 14))

        ttk.Label(form, text="Prioridad").grid(row=0, column=4, sticky="w")
        ttk.Combobox(form, textvariable=self.var_prioridad, state="readonly",
                     values=list(ETIQUETAS), width=8).grid(
            row=0, column=5, padx=(4, 14))

        ttk.Label(form, text="Vence (AAAA-MM-DD)").grid(row=0, column=6, sticky="w")
        ttk.Entry(form, textvariable=self.var_venc, width=12).grid(
            row=0, column=7, padx=(4, 0))

        # --- botones ---
        botones = ttk.Frame(self)
        botones.pack(fill="x", padx=10, pady=4)
        for texto, comando in (
            ("Agregar", self._agregar),
            ("Actualizar", self._actualizar),
            ("Buscar por ID", self._buscar),
            ("Eliminar por ID", self._eliminar),
            ("Completar la más prioritaria", self._completar),
            ("Limpiar formulario", self._limpiar),
        ):
            ttk.Button(botones, text=texto, command=comando).pack(
                side="left", padx=(0, 6))

        # --- tarea más urgente ---
        ttk.Label(self, textvariable=self.var_urgente,
                  font=("TkDefaultFont", 10, "bold")).pack(
            fill="x", padx=10, pady=(6, 2))

        # --- zona central: tabla + dibujos ---
        centro = ttk.PanedWindow(self, orient="horizontal")
        centro.pack(fill="both", expand=True, padx=10, pady=4)

        marco_tabla = ttk.Frame(centro)
        columnas = ("id", "descripcion", "prioridad", "vencimiento")
        self.tabla = ttk.Treeview(marco_tabla, columns=columnas,
                                  show="headings", selectmode="browse")
        for col, titulo, ancho in (("id", "ID", 60),
                                   ("descripcion", "Descripción", 220),
                                   ("prioridad", "Prioridad", 80),
                                   ("vencimiento", "Vencimiento", 100)):
            self.tabla.heading(col, text=titulo)
            self.tabla.column(col, width=ancho, anchor="w")
        barra = ttk.Scrollbar(marco_tabla, orient="vertical",
                              command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=barra.set)
        self.tabla.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        self.tabla.bind("<<TreeviewSelect>>", self._al_seleccionar)
        centro.add(marco_tabla, weight=1)

        pestanas = ttk.Notebook(centro)
        self.canvas_avl = tk.Canvas(pestanas, background="white")
        self.canvas_heap = tk.Canvas(pestanas, background="white")
        pestanas.add(self.canvas_avl, text="Árbol AVL (índice por ID)")
        pestanas.add(self.canvas_heap, text="Montículo (cola de prioridad)")
        centro.add(pestanas, weight=2)
        self.canvas_avl.bind("<Configure>", lambda e: self._redibujar())
        self.canvas_heap.bind("<Configure>", lambda e: self._redibujar())

        # --- mensajes ---
        self.lbl_mensaje = tk.Label(self, textvariable=self.var_mensaje,
                                    anchor="w", justify="left")
        self.lbl_mensaje.pack(fill="x", padx=10, pady=(2, 8))

    @staticmethod
    def _fecha_por_defecto() -> str:
        return (date.today() + timedelta(days=7)).isoformat()

    # ------------------------------------------------------------------
    # Lectura y validación del formulario
    # ------------------------------------------------------------------
    def _leer_id(self) -> int:
        texto = self.var_id.get().strip()
        if not texto.isdigit() or int(texto) <= 0:
            raise ValueError("El ID debe ser un número entero positivo.")
        return int(texto)

    def _leer_formulario(self) -> Tarea:
        id_ = self._leer_id()
        descripcion = self.var_desc.get().strip()
        if not descripcion:
            raise ValueError("La descripción no puede estar vacía.")
        try:
            vencimiento = date.fromisoformat(self.var_venc.get().strip())
        except ValueError:
            raise ValueError(
                "La fecha debe tener formato AAAA-MM-DD (ej. 2026-12-31).")
        return Tarea(id_, descripcion, ETIQUETAS[self.var_prioridad.get()],
                     vencimiento)

    def _poner_en_formulario(self, tarea: Tarea) -> None:
        self.var_id.set(str(tarea.id))
        self.var_desc.set(tarea.descripcion)
        self.var_prioridad.set(NOMBRES[tarea.prioridad])
        self.var_venc.set(tarea.vencimiento.isoformat())

    def _mensaje(self, texto: str, error: bool = False) -> None:
        self.lbl_mensaje.configure(fg=COLOR_ERROR if error else COLOR_OK)
        self.var_mensaje.set(texto)

    # ------------------------------------------------------------------
    # Acciones de los botones (todas pasan por el gestor)
    # ------------------------------------------------------------------
    def _agregar(self):
        try:
            tarea = self._leer_formulario()
            self.gestor.agregar(tarea)
        except ValueError as e:
            self._mensaje(str(e), error=True)
            return
        self._refrescar()
        self._mensaje(f"Tarea {tarea.id} agregada.")
        self._limpiar(mantener_mensaje=True)

    def _actualizar(self):
        try:
            tarea = self._leer_formulario()
            self.gestor.actualizar(tarea)
        except ValueError as e:
            self._mensaje(str(e), error=True)
            return
        except KeyError:
            self._mensaje(f"No existe una tarea con ID {self.var_id.get().strip()}.",
                          error=True)
            return
        self._refrescar()
        self._mensaje(f"Tarea {tarea.id} actualizada.")

    def _buscar(self):
        try:
            id_ = self._leer_id()
        except ValueError as e:
            self._mensaje(str(e), error=True)
            return
        tarea = self.gestor.buscar(id_)
        if tarea is None:
            self._mensaje(f"No existe una tarea con ID {id_}.", error=True)
            return
        self._poner_en_formulario(tarea)
        if self.tabla.exists(str(id_)):
            self.tabla.selection_set(str(id_))
            self.tabla.see(str(id_))
        self._mensaje(f"Tarea {id_} encontrada en el árbol AVL.")

    def _eliminar(self):
        try:
            id_ = self._leer_id()
            self.gestor.eliminar(id_)
        except ValueError as e:
            self._mensaje(str(e), error=True)
            return
        except KeyError:
            self._mensaje(f"No existe una tarea con ID {self.var_id.get().strip()}.",
                          error=True)
            return
        self._refrescar()
        self._mensaje(f"Tarea {id_} eliminada del heap y del AVL.")
        self._limpiar(mantener_mensaje=True)

    def _completar(self):
        try:
            tarea = self.gestor.completar_mas_prioritaria()
        except IndexError:
            self._mensaje("No hay tareas pendientes.", error=True)
            return
        self._refrescar()
        self._mensaje(f"Completada: [{tarea.id}] {tarea.descripcion} "
                      f"(prioridad {NOMBRES[tarea.prioridad]}).")

    def _limpiar(self, mantener_mensaje: bool = False):
        self.var_id.set("")
        self.var_desc.set("")
        self.var_prioridad.set("Media")
        self.var_venc.set(self._fecha_por_defecto())
        if self.tabla.selection():
            self.tabla.selection_remove(self.tabla.selection())
        if not mantener_mensaje:
            self.var_mensaje.set("")

    def _al_seleccionar(self, _evento=None):
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        tarea = self.gestor.buscar(int(seleccion[0]))
        if tarea is not None:
            self._poner_en_formulario(tarea)

    # ------------------------------------------------------------------
    # Refresco de pantalla
    # ------------------------------------------------------------------
    def _refrescar(self):
        """Actualiza la tabla, la tarea más urgente y los dibujos."""
        self.tabla.delete(*self.tabla.get_children())
        for t in self.gestor.listar():
            self.tabla.insert("", "end", iid=str(t.id), values=(
                t.id, t.descripcion, NOMBRES[t.prioridad],
                t.vencimiento.isoformat()))
        try:
            u = self.gestor.heap.ver_max()
            self.var_urgente.set(
                f"Tarea más urgente: [{u.id}] {u.descripcion} - "
                f"{NOMBRES[u.prioridad]} - vence {u.vencimiento.isoformat()}")
        except IndexError:
            self.var_urgente.set("Tarea más urgente: (no hay tareas pendientes)")
        self._redibujar()

    def _redibujar(self):
        dibujar_arbol(self.canvas_avl, self.gestor.avl)
        dibujar_heap(self.canvas_heap, self.gestor.heap.a_lista())