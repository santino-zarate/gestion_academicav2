"""Panel Historia académica: selector de alumno, tabla por materia, promedio general."""

import tkinter as tk
from tkinter import ttk
from ui.estilos import FUENTE_DEFAULT
from ui.tabla import TablaOrdenable
from ui.dialogos import error
from academico.busqueda import buscar_alumnos
import academico.notas as mod_notas
import academico.alumnos as mod_alumnos
import academico.materias as mod_materias


class PanelHistoria(ttk.Frame):
    """Panel de historia académica de un alumno."""

    COLUMNAS = [
        {"id": "materia", "texto": "Materia", "ancho": 220, "ancla": "w"},
        {"id": "anio", "texto": "Año", "ancho": 60, "ancla": "center"},
        {"id": "cuatrimestre", "texto": "Cuat.", "ancho": 60, "ancla": "center"},
        {"id": "cant_notas", "texto": "Notas", "ancho": 60, "ancla": "center"},
        {"id": "promedio", "texto": "Promedio", "ancho": 80, "ancla": "center"},
        {"id": "estado", "texto": "Estado", "ancho": 100, "ancla": "center"},
    ]

    def __init__(self, parent, datos: dict, on_actualizar_estado=None):
        super().__init__(parent, style="Panel.TFrame")
        self.datos = datos
        self.on_actualizar_estado = on_actualizar_estado
        self._alumno_seleccionado = None
        self._construir_ui()

    def _construir_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        # Título
        ttk.Label(self, text="Historia académica", style="Titulo.TLabel").grid(
            row=0, column=0, sticky="w", pady=(0, 16)
        )

        # --- Selector de alumno ---
        selector_frame = ttk.Frame(self, style="Panel.TFrame")
        selector_frame.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        selector_frame.grid_columnconfigure(1, weight=1)

        ttk.Label(selector_frame, text="Alumno:", style="App.TLabel").grid(
            row=0, column=0, padx=(0, 8)
        )
        self.entry_buscar = ttk.Entry(selector_frame, style="App.TEntry", width=40)
        self.entry_buscar.grid(row=0, column=1, sticky="ew", padx=(0, 8))
        self.entry_buscar.bind("<KeyRelease>", self._on_buscar_alumno)

        ttk.Label(selector_frame, text="Año:", style="App.TLabel").grid(
            row=0, column=2, padx=(16, 8)
        )
        self.combo_anio = ttk.Combobox(selector_frame, style="App.TCombobox", width=8,
                                        values=["Todos"], state="readonly")
        self.combo_anio.current(0)
        self.combo_anio.grid(row=0, column=3, padx=(0, 8))
        self.combo_anio.bind("<<ComboboxSelected>>", self._on_cambio_anio)

        ttk.Button(selector_frame, text="Limpiar", style="Secundario.TButton",
                   command=self._limpiar_seleccion).grid(row=0, column=4)

        # --- Info del alumno seleccionado ---
        self.frame_info = ttk.Frame(self, style="Panel.TFrame")
        self.frame_info.grid(row=2, column=0, sticky="ew", pady=(0, 8))

        self.lbl_alumno = ttk.Label(self.frame_info, text="Seleccioná un alumno", style="Subtitulo.TLabel")
        self.lbl_alumno.pack(side="left")

        self.lbl_promedio_general = ttk.Label(self.frame_info, text="", style="Titulo.TLabel", foreground="#107C10")
        self.lbl_promedio_general.pack(side="right")

        # --- Tabla ---
        self.tabla = TablaOrdenable(self, self.COLUMNAS, on_seleccion=None)
        self.tabla.grid(row=3, column=0, sticky="nsew")

    def _on_buscar_alumno(self, event=None):
        texto = self.entry_buscar.get().strip()
        resultados = buscar_alumnos(self.datos, texto=texto if texto else None)

        if len(resultados) == 1:
            self._seleccionar_alumno(resultados[0])
        elif len(resultados) > 1:
            # Mostrar lista para elegir
            self._mostrar_lista_alumnos(resultados)

    def _mostrar_lista_alumnos(self, alumnos):
        """Ventana emergente para elegir entre varios alumnos."""
        from tkinter import Toplevel, Listbox, Scrollbar, END

        top = Toplevel(self)
        top.title("Elegí alumno")
        top.resizable(False, False)
        top.configure(bg="#F4F6F8")
        top.transient(self)
        top.grab_set()

        lb = Listbox(top, font=("Segoe UI", 10), width=50, height=min(10, len(alumnos)))
        sb = Scrollbar(top, command=lb.yview)
        lb.configure(yscrollcommand=sb.set)
        lb.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        sb.pack(side="right", fill="y", pady=10, padx=(0, 10))

        for a in alumnos:
            lb.insert(END, f"{a['apellido']}, {a['nombre']}  (DNI: {a['dni']})")

        def on_doble_click(event):
            sel = lb.curselection()
            if sel:
                self._seleccionar_alumno(alumnos[sel[0]])
                top.destroy()

        lb.bind("<Double-Button-1>", on_doble_click)
        lb.bind("<Return>", on_doble_click)
        top.bind("<Escape>", lambda e: top.destroy())

        # Centrar
        top.update_idletasks()
        x = self.winfo_toplevel().winfo_rootx() + (self.winfo_toplevel().winfo_width() // 2) - (top.winfo_width() // 2)
        y = self.winfo_toplevel().winfo_rooty() + (self.winfo_toplevel().winfo_height() // 2) - (top.winfo_height() // 2)
        top.geometry(f"+{x}+{y}")

    def _seleccionar_alumno(self, alumno: dict):
        self._alumno_seleccionado = alumno
        self.entry_buscar.delete(0, tk.END)
        self.entry_buscar.insert(0, f"{alumno['apellido']}, {alumno['nombre']} ({alumno['dni']})")
        self.lbl_alumno.configure(text=f"{alumno['apellido']}, {alumno['nombre']}  •  DNI: {alumno['dni']}")
        self._cargar_historia()

    def _limpiar_seleccion(self):
        self._alumno_seleccionado = None
        self.entry_buscar.delete(0, tk.END)
        self.lbl_alumno.configure(text="Seleccioná un alumno")
        self.lbl_promedio_general.configure(text="")
        self.tabla.cargar_datos([])

    def _on_cambio_anio(self, event=None):
        if self._alumno_seleccionado:
            self._cargar_historia()

    def _cargar_historia(self):
        if not self._alumno_seleccionado:
            return

        alumno_id = self._alumno_seleccionado["id"]
        anio_filtro = self.combo_anio.get()
        anio = int(anio_filtro) if anio_filtro != "Todos" else None

        # Actualizar combo de años disponibles para este alumno
        self._actualizar_combo_anios(alumno_id)

        # Obtener materias con notas del alumno
        materias_con_notas = {}
        for n in self.datos["notas"]:
            if n["id_alumno"] != alumno_id:
                continue
            if anio and int(n["fecha"][:4]) != anio:
                continue
            mid = n["id_materia"]
            if mid not in materias_con_notas:
                materias_con_notas[mid] = []
            materias_con_notas[mid].append(n["valor"])

        # Armar filas
        filas = []
        for mid, valores in materias_con_notas.items():
            materia = next((m for m in self.datos["materias"] if m["id"] == mid), None)
            if not materia:
                continue

            prom = round(sum(valores) / len(valores), 2)
            res_estado = mod_notas.estado_materia_alumno(alumno_id, mid)
            estado = res_estado["dato"] if res_estado["ok"] else "Sin notas"

            cuat = materia["cuatrimestre"]
            if cuat == "anual":
                cuat_str = "Anual"
            else:
                cuat_str = f"{cuat}°"

            filas.append({
                "materia": materia["nombre"],
                "anio": str(materia["anio_carrera"]),
                "cuatrimestre": cuat_str,
                "cant_notas": str(len(valores)),
                "promedio": f"{prom:.2f}",
                "estado": estado,
            })

        # Ordenar por año, luego nombre
        filas.sort(key=lambda x: (int(x["anio"]), x["materia"]))

        self.tabla.cargar_datos(filas)

        # Promedio general
        todas_notas = [n["valor"] for n in self.datos["notas"] if n["id_alumno"] == alumno_id]
        if anio:
            todas_notas = [n["valor"] for n in self.datos["notas"]
                          if n["id_alumno"] == alumno_id and int(n["fecha"][:4]) == anio]

        if todas_notas:
            prom_gen = round(sum(todas_notas) / len(todas_notas), 2)
            sufijo = f" ({anio_filtro})" if anio else ""
            self.lbl_promedio_general.configure(text=f"Promedio general{sufijo}: {prom_gen:.2f}")
        else:
            self.lbl_promedio_general.configure(text="")

        if self.on_actualizar_estado:
            self.on_actualizar_estado(f"{len(filas)} materia(s) con notas")

    def _actualizar_combo_anios(self, alumno_id):
        anios = set()
        for n in self.datos["notas"]:
            if n["id_alumno"] == alumno_id:
                anios.add(int(n["fecha"][:4]))
        anios_ordenados = sorted(anios, reverse=True)
        self.combo_anio["values"] = ["Todos"] + anios_ordenados
        self.combo_anio.current(0)

    def actualizar_datos(self, datos: dict):
        self.datos = datos
        if self._alumno_seleccionado:
            # Re-seleccionar si sigue existiendo
            existe = any(a["id"] == self._alumno_seleccionado["id"] for a in datos["alumnos"])
            if existe:
                self._seleccionar_alumno(self._alumno_seleccionado)
            else:
                self._limpiar_seleccion()