"""Ventana principal de la aplicación (Tkinter).

La interfaz solo llama a GestorTareas para modificar datos y a
gui/dibujo.py para dibujar las estructuras. Del heap y del AVL solo LEE
(ver_max, a_lista) para mostrar información; nunca los modifica.
"""
import tkinter as tk
from datetime import date, timedelta
from tkinter import ttk

from src.gui.dibujo import dibujar_arbol, dibujar_heap
from src.gui.tema import (BORDE, COLORES_PRIORIDAD, ERROR, FILA_ALTERNA, OK,
                          TARJETA, TEXTO_SUAVE, aplicar_tema, fuente)
from src.tarea import Prioridad, Tarea

ETIQUETAS = {"Baja": Prioridad.BAJA, "Media": Prioridad.MEDIA, "Alta": Prioridad.ALTA}
NOMBRES = {p: nombre for nombre, p in ETIQUETAS.items()}

COLOR_OK = OK
COLOR_ERROR = ERROR
SEGUNDOS_MENSAJE = 7


def _punto(color: str, diametro: int = 10) -> tk.PhotoImage:
    """Pequeño círculo de color para marcar la prioridad en la tabla."""
    img = tk.PhotoImage(width=diametro, height=diametro)
    r = diametro / 2
    for x in range(diametro):
        for y in range(diametro):
            if (x + 0.5 - r) ** 2 + (y + 0.5 - r) ** 2 <= r * r:
                img.put(color, (x, y))
    return img


class AplicacionTareas(tk.Tk):
    def __init__(self, gestor):
        super().__init__()
        aplicar_tema(self)
        self.title("Gestor de tareas")
        self.gestor = gestor
        self._id_mensaje = None
        self._puntos = {p: _punto(c) for p, c in COLORES_PRIORIDAD.items()}
        self._crear_widgets()
        self._refrescar()
        self.ent_id.focus_set()

    # ------------------------------------------------------------------
    # Construcción de la interfaz
    # ------------------------------------------------------------------
    @staticmethod
    def _tarjeta(padre, **opciones):
        """Panel blanco con borde fino. Devuelve (contenedor, interior)."""
        borde = tk.Frame(padre, background=TARJETA, highlightthickness=1,
                         highlightbackground=BORDE, highlightcolor=BORDE)
        interior = ttk.Frame(borde, style="Tarjeta.TFrame", **opciones)
        interior.pack(fill="both", expand=True)
        return borde, interior

    def _crear_widgets(self):
        self.geometry("1120x680")
        self.minsize(960, 600)

        self.var_id = tk.StringVar()
        self.var_desc = tk.StringVar()
        self.var_prioridad = tk.StringVar(value="Media")
        self.var_venc = tk.StringVar(value=self._fecha_por_defecto())
        self.var_mensaje = tk.StringVar()
        self.var_urgente_titulo = tk.StringVar()
        self.var_urgente_detalle = tk.StringVar()

        principal = ttk.Frame(self, padding=(26, 22, 26, 14))
        principal.pack(fill="both", expand=True)

        # --- encabezado ---
        ttk.Label(principal, text="Gestor de tareas",
                  style="Titulo.TLabel").pack(anchor="w")
        ttk.Label(principal, text="Montículo para la prioridad, árbol AVL para buscar por ID",
                  style="Subtitulo.TLabel").pack(anchor="w", pady=(0, 16))

        # --- mensajes (barra inferior; se empaqueta antes para que no se corte) ---
        self.lbl_mensaje = tk.Label(principal, textvariable=self.var_mensaje,
                                    anchor="w", justify="left", background=self["background"],
                                    font=fuente(10))
        self.lbl_mensaje.pack(side="bottom", fill="x", pady=(10, 0))

        cuerpo = ttk.Frame(principal)
        cuerpo.pack(fill="both", expand=True)
        cuerpo.columnconfigure(1, weight=1)
        cuerpo.rowconfigure(0, weight=1)

        self._crear_formulario(cuerpo)

        derecha = ttk.Frame(cuerpo)
        derecha.grid(row=0, column=1, sticky="nsew", padx=(18, 0))
        self._crear_tarjeta_urgente(derecha)
        self._crear_pestanas(derecha)

    def _crear_formulario(self, padre):
        borde, form = self._tarjeta(padre, padding=20)
        borde.grid(row=0, column=0, sticky="ns")
        form.columnconfigure(0, weight=1)

        def etiqueta(texto, fila, pista=None):
            marco = ttk.Frame(form, style="Tarjeta.TFrame")
            marco.grid(row=fila, column=0, sticky="ew",
                       pady=(0 if fila == 0 else 14, 4))
            ttk.Label(marco, text=texto, style="Campo.TLabel").pack(side="left")
            if pista:
                ttk.Label(marco, text=pista, style="Campo.TLabel").pack(side="right")

        # ID + botón buscar
        etiqueta("ID", 0)
        fila_id = ttk.Frame(form, style="Tarjeta.TFrame")
        fila_id.grid(row=1, column=0, sticky="ew")
        fila_id.columnconfigure(0, weight=1)
        self.ent_id = ttk.Entry(fila_id, textvariable=self.var_id, width=12)
        self.ent_id.grid(row=0, column=0, sticky="ew")
        ttk.Button(fila_id, text="Buscar", command=self._buscar).grid(
            row=0, column=1, padx=(8, 0))

        # Descripción
        etiqueta("Descripción", 2)
        self.ent_desc = ttk.Entry(form, textvariable=self.var_desc, width=30)
        self.ent_desc.grid(row=3, column=0, sticky="ew")

        # Prioridad (tres opciones a la vista, sin desplegable)
        etiqueta("Prioridad", 4)
        fila_prio = ttk.Frame(form, style="Tarjeta.TFrame")
        fila_prio.grid(row=5, column=0, sticky="ew")
        for col, nombre in enumerate(("Baja", "Media", "Alta")):
            fila_prio.columnconfigure(col, weight=1, uniform="prio")
            ttk.Radiobutton(fila_prio, text=nombre, value=nombre,
                            variable=self.var_prioridad,
                            style=f"{nombre}.Toolbutton").grid(
                row=0, column=col, sticky="ew", padx=(0 if col == 0 else 4, 0))

        # Vencimiento
        etiqueta("Vence", 6, pista="AAAA-MM-DD")
        self.ent_venc = ttk.Entry(form, textvariable=self.var_venc, width=14)
        self.ent_venc.grid(row=7, column=0, sticky="ew")

        # Acciones
        ttk.Button(form, text="Agregar tarea", style="Acento.TButton",
                   command=self._agregar).grid(row=8, column=0, sticky="ew",
                                               pady=(22, 8))
        fila_botones = ttk.Frame(form, style="Tarjeta.TFrame")
        fila_botones.grid(row=9, column=0, sticky="ew")
        fila_botones.columnconfigure((0, 1), weight=1, uniform="acc")
        ttk.Button(fila_botones, text="Actualizar",
                   command=self._actualizar).grid(row=0, column=0, sticky="ew",
                                                  padx=(0, 4))
        ttk.Button(fila_botones, text="Eliminar", style="Peligro.TButton",
                   command=self._eliminar).grid(row=0, column=1, sticky="ew",
                                                padx=(4, 0))
        ttk.Button(form, text="Limpiar formulario", style="Discreto.TButton",
                   command=self._limpiar).grid(row=10, column=0, pady=(10, 0))

        # Atajos de teclado
        self.ent_id.bind("<Return>", lambda e: self._buscar())
        self.ent_desc.bind("<Return>", lambda e: self._agregar())
        self.ent_venc.bind("<Return>", lambda e: self._agregar())
        self.bind("<Escape>", lambda e: self._limpiar())

    def _crear_tarjeta_urgente(self, padre):
        borde, tarjeta = self._tarjeta(padre, padding=(20, 16))
        borde.pack(fill="x", pady=(0, 14))
        tarjeta.columnconfigure(0, weight=1)

        ttk.Label(tarjeta, text="SIGUIENTE TAREA", style="Mini.TLabel").grid(
            row=0, column=0, sticky="w")
        ttk.Label(tarjeta, textvariable=self.var_urgente_titulo,
                  style="Destacado.TLabel").grid(row=1, column=0, sticky="w",
                                                 pady=(4, 2))
        detalle = ttk.Frame(tarjeta, style="Tarjeta.TFrame")
        detalle.grid(row=2, column=0, sticky="w")
        self.lbl_punto = tk.Label(detalle, text="\u25cf", background=TARJETA,
                                  font=fuente(10))
        self.lbl_detalle = ttk.Label(detalle, textvariable=self.var_urgente_detalle,
                                     style="Detalle.TLabel")
        self.lbl_detalle.pack(side="left")
        self.lbl_punto.pack(side="left", padx=(0, 6), before=self.lbl_detalle)

        self.btn_completar = ttk.Button(tarjeta, text="Marcar como completada",
                                        command=self._completar)
        self.btn_completar.grid(row=0, column=1, rowspan=3, sticky="e")

    def _crear_pestanas(self, padre):
        pestanas = ttk.Notebook(padre)
        pestanas.pack(fill="both", expand=True)

        # Pestaña 1: tabla de tareas
        marco_tabla = ttk.Frame(pestanas, style="Tarjeta.TFrame", padding=(6, 4))
        columnas = ("id", "descripcion", "prioridad", "vencimiento")
        self.tabla = ttk.Treeview(marco_tabla, columns=columnas,
                                  show="tree headings", selectmode="browse")
        self.tabla.heading("#0", text="")
        self.tabla.column("#0", width=34, stretch=False, anchor="center")
        for col, titulo, ancho, estirar in (("id", "ID", 60, False),
                                            ("descripcion", "Descripción", 280, True),
                                            ("prioridad", "Prioridad", 100, False),
                                            ("vencimiento", "Vence", 110, False)):
            self.tabla.heading(col, text=titulo, anchor="w")
            self.tabla.column(col, width=ancho, anchor="w", stretch=estirar)
        self.tabla.tag_configure("alterna", background=FILA_ALTERNA)
        barra = ttk.Scrollbar(marco_tabla, orient="vertical",
                              command=self.tabla.yview)
        marco_tabla.columnconfigure(0, weight=1)
        marco_tabla.rowconfigure(0, weight=1)

        def al_desplazar(inicio, fin):
            barra.set(inicio, fin)
            if float(inicio) <= 0 and float(fin) >= 1:
                barra.grid_remove()      # todo cabe: no hace falta barra
            else:
                barra.grid()

        self.tabla.configure(yscrollcommand=al_desplazar)
        self.tabla.grid(row=0, column=0, sticky="nsew")
        barra.grid(row=0, column=1, sticky="ns")
        self.tabla.bind("<<TreeviewSelect>>", self._al_seleccionar)
        self.lbl_vacio = ttk.Label(
            marco_tabla, style="Vacio.TLabel", justify="center",
            text="Aún no hay tareas.\nCrea la primera con el formulario de la izquierda.")
        pestanas.add(marco_tabla, text="Tareas")

        # Pestañas 2 y 3: dibujos de las estructuras
        self.canvas_avl = tk.Canvas(pestanas, background=TARJETA,
                                    highlightthickness=0)
        self.canvas_heap = tk.Canvas(pestanas, background=TARJETA,
                                     highlightthickness=0)
        pestanas.add(self.canvas_avl, text="Árbol AVL")
        pestanas.add(self.canvas_heap, text="Montículo")
        self.canvas_avl.bind("<Configure>", lambda e: self._redibujar())
        self.canvas_heap.bind("<Configure>", lambda e: self._redibujar())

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
        """Muestra un aviso breve abajo; se borra solo tras unos segundos."""
        if self._id_mensaje is not None:
            self.after_cancel(self._id_mensaje)
        simbolo = "\u2715" if error else "\u2713"
        self.lbl_mensaje.configure(fg=COLOR_ERROR if error else COLOR_OK)
        self.var_mensaje.set(f"{simbolo}  {texto}")
        self._id_mensaje = self.after(SEGUNDOS_MENSAJE * 1000, self._borrar_mensaje)

    def _borrar_mensaje(self) -> None:
        self._id_mensaje = None
        self.var_mensaje.set("")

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
            self._borrar_mensaje()
        self.ent_id.focus_set()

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
        tareas = self.gestor.listar()
        for i, t in enumerate(tareas):
            self.tabla.insert(
                "", "end", iid=str(t.id), image=self._puntos[t.prioridad],
                tags=("alterna",) if i % 2 else (),
                values=(t.id, t.descripcion, NOMBRES[t.prioridad],
                        t.vencimiento.isoformat()))
        if tareas:
            self.lbl_vacio.place_forget()
        else:
            self.lbl_vacio.place(relx=0.5, rely=0.45, anchor="center")

        try:
            u = self.gestor.heap.ver_max()
            self.var_urgente_titulo.set(f"#{u.id}  \u00b7  {u.descripcion}")
            self.var_urgente_detalle.set(
                f"Prioridad {NOMBRES[u.prioridad].lower()}  \u00b7  "
                f"vence {u.vencimiento.isoformat()}")
            self.lbl_punto.configure(fg=COLORES_PRIORIDAD[u.prioridad])
            self.lbl_punto.pack(side="left", padx=(0, 6), before=self.lbl_detalle)
            self.btn_completar.state(["!disabled"])
        except IndexError:
            self.var_urgente_titulo.set("Todo al día")
            self.var_urgente_detalle.set("No hay tareas pendientes")
            self.lbl_punto.pack_forget()
            self.btn_completar.state(["disabled"])
        self._redibujar()

    def _redibujar(self):
        dibujar_arbol(self.canvas_avl, self.gestor.avl)
        dibujar_heap(self.canvas_heap, self.gestor.heap.a_lista())