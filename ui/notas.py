"""Panel Notas: barra de filtros, tabla, formulario modal con SelectorFecha."""

import tkinter as tk
from tkinter import ttk
from typing import Optional
from ui.estilos import FUENTE_DEFAULT
from ui.tabla import TablaOrdenable
from ui.dialogos import confirmar, error
from ui.selector_fecha import SelectorFecha
from academico.busqueda import buscar_notas
import academico.notas as mod_notas
import academico.alumnos as mod_alumnos
import academico.materias as mod_materias


class PanelNotas(ttk.Frame):
    """Panel de gestión de notas."""

    COLUMNAS = [
        {"id": "fecha", "texto": "Fecha", "ancho": 90, "ancla": "center"},
        {"id": "alumno", "texto": "Alumno", "ancho": 200, "ancla": "w"},
        {"id": "dni", "texto": "DNI", "ancho": 110, "ancla": "center"},
        {"id": "materia", "texto": "Materia", "ancho": 160, "ancla": "w"},
        {"id": "valor", "texto": "Nota", "ancho": 60, "ancla": "center"},
        {"id": "tipo", "texto": "Tipo", "ancho": 130, "ancla": "center"},
    ]

    TIPOS_NOTA = ["Parcial", "Recuperatorio", "Trabajo práctico", "Final"]
    DEBOUNCE_MS = 300

    def __init__(self, parent, datos: dict, on_actualizar_estado=None):
        super().__init__(parent, style="Panel.TFrame")
        self.datos = datos
        self.on_actualizar_estado = on_actualizar_estado
        self._after_id: Optional[str] = None
        self._construir_ui()
        self._limpiar_filtros()  # Arranca con filtros vacíos
        self._cargar_tabla()

    def _construir_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Título
        ttk.Label(self, text="Notas", style="Titulo.TLabel").grid(
            row=0, column=0, sticky="w", pady=(0, 8)
        )

        # --- Barra de filtros ---
        filtros_frame = ttk.Frame(self, style="Panel.TFrame")
        filtros_frame.grid(row=1, column=0, sticky="ew", pady=(0, 8))

        # Fila 1: Texto, Año, Materia
        fila1 = ttk.Frame(filtros_frame, style="Panel.TFrame")
        fila1.pack(fill="x", pady=2)

        ttk.Label(fila1, text="Texto:", style="App.TLabel").pack(side="left", padx=(0, 4))
        self.entry_texto = ttk.Entry(fila1, style="App.TEntry", width=18)
        self.entry_texto.pack(side="left", padx=(0, 12))
        self.entry_texto.bind("<KeyRelease>", self._on_filtro_debounce)

        ttk.Label(fila1, text="Año:", style="App.TLabel").pack(side="left", padx=(0, 4))
        self.combo_anio = ttk.Combobox(fila1, style="App.TCombobox", width=8,
                                        values=["Todos"], state="readonly")
        self.combo_anio.current(0)
        self.combo_anio.pack(side="left", padx=(0, 12))
        self.combo_anio.bind("<<ComboboxSelected>>", self._on_filtro_inmediato)

        ttk.Label(fila1, text="Materia:", style="App.TLabel").pack(side="left", padx=(0, 4))
        self.combo_materia = ttk.Combobox(fila1, style="App.TCombobox", width=20,
                                           values=["Todas"], state="readonly")
        self.combo_materia.current(0)
        self.combo_materia.pack(side="left", padx=(0, 12))
        self.combo_materia.bind("<<ComboboxSelected>>", self._on_filtro_inmediato)

        # Fila 2: Tipo, Nota min/max, Fecha desde/hasta
        fila2 = ttk.Frame(filtros_frame, style="Panel.TFrame")
        fila2.pack(fill="x", pady=2)

        ttk.Label(fila2, text="Tipo:", style="App.TLabel").pack(side="left", padx=(0, 4))
        self.combo_tipo = ttk.Combobox(fila2, style="App.TCombobox", width=14,
                                        values=["Todos"] + self.TIPOS_NOTA, state="readonly")
        self.combo_tipo.current(0)
        self.combo_tipo.pack(side="left", padx=(0, 12))
        self.combo_tipo.bind("<<ComboboxSelected>>", self._on_filtro_inmediato)

        ttk.Label(fila2, text="Nota:", style="App.TLabel").pack(side="left", padx=(0, 4))
        self.entry_nota_min = ttk.Entry(fila2, style="App.TEntry", width=6)
        self.entry_nota_min.pack(side="left", padx=(0, 2))
        self.entry_nota_min.bind("<KeyRelease>", self._on_filtro_debounce)
        ttk.Label(fila2, text="a", style="App.TLabel").pack(side="left", padx=2)
        self.entry_nota_max = ttk.Entry(fila2, style="App.TEntry", width=6)
        self.entry_nota_max.pack(side="left", padx=(0, 12))
        self.entry_nota_max.bind("<KeyRelease>", self._on_filtro_debounce)

        ttk.Label(fila2, text="Fecha:", style="App.TLabel").pack(side="left", padx=(0, 4))
        self.selector_desde = SelectorFecha(fila2, maximo_hoy=True, permitir_vacio=True)
        self.selector_desde.pack(side="left", padx=(0, 4))
        self.selector_desde.entry.bind("<KeyRelease>", self._on_filtro_debounce)
        ttk.Label(fila2, text="a", style="App.TLabel").pack(side="left", padx=2)
        self.selector_hasta = SelectorFecha(fila2, maximo_hoy=True, permitir_vacio=True)
        self.selector_hasta.pack(side="left", padx=(0, 12))
        self.selector_hasta.entry.bind("<KeyRelease>", self._on_filtro_debounce)

        # Fila 3: Botones
        fila3 = ttk.Frame(filtros_frame, style="Panel.TFrame")
        fila3.pack(fill="x", pady=(4, 0))

        ttk.Button(fila3, text="Limpiar filtros", style="Secundario.TButton",
                   command=self._limpiar_filtros).pack(side="left")

        self.lbl_resultados = ttk.Label(fila3, text="", style="App.TLabel", foreground="#667085")
        self.lbl_resultados.pack(side="right")

        # --- Tabla ---
        self.tabla = TablaOrdenable(
            self,
            self.COLUMNAS,
            on_seleccion=self._on_seleccion_tabla
        )
        self.tabla.grid(row=2, column=0, sticky="nsew")

        # --- Botones ---
        btn_frame = ttk.Frame(self, style="Panel.TFrame")
        btn_frame.grid(row=3, column=0, sticky="ew", pady=(12, 0))

        ttk.Button(btn_frame, text="➕  Nueva nota", style="Primario.TButton",
                   command=self._nueva_nota).pack(side="left", padx=(0, 8))

        self.btn_editar = ttk.Button(btn_frame, text="✏️  Editar", style="Secundario.TButton",
                                     command=self._editar_nota, state="disabled")
        self.btn_editar.pack(side="left", padx=(0, 8))

        self.btn_eliminar = ttk.Button(btn_frame, text="🗑️  Eliminar", style="Peligro.TButton",
                                        command=self._eliminar_nota, state="disabled")
        self.btn_eliminar.pack(side="left")

        self.bind_all("<Delete>", self._on_delete_key)
        self.bind_all("<F2>", lambda e: self._editar_nota() if self.btn_editar["state"] == "normal" else None)

        # Cargar combos
        self._actualizar_combos()

    def _actualizar_combos(self):
        # Años disponibles
        from academico.busqueda import anios_disponibles
        anios = anios_disponibles(self.datos)
        self.combo_anio["values"] = ["Todos"] + anios
        self.combo_anio.current(0)

        # Materias
        materias = [(m["id"], f"{m['codigo']} - {m['nombre']}") for m in self.datos["materias"]]
        self.combo_materia["values"] = ["Todas"] + [m[1] for m in materias]
        self.combo_materia.current(0)
        self._materias_map = {m[1]: m[0] for m in materias}

    def _on_filtro_inmediato(self, event=None):
        """Combo, fecha (popup) → consulta inmediata."""
        self._cargar_tabla()

    def _on_filtro_debounce(self, event=None):
        """Entry (texto, nota min/max, fecha entry) → debounce 300ms."""
        if self._after_id:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
        self._after_id = self.after(self.DEBOUNCE_MS, self._cargar_tabla)

    def _limpiar_filtros(self):
        self.entry_texto.delete(0, tk.END)
        self.combo_anio.current(0)
        self.combo_materia.current(0)
        self.combo_tipo.current(0)
        self.entry_nota_min.delete(0, tk.END)
        self.entry_nota_max.delete(0, tk.END)
        self.selector_desde.establecer("")
        self.selector_hasta.establecer("")
        self._cargar_tabla()

    def _get_filtros(self) -> dict:
        filtros = {}

        texto = self.entry_texto.get().strip()
        if texto:
            filtros["texto"] = texto

        anio = self.combo_anio.get()
        if anio != "Todos":
            filtros["anio"] = int(anio)

        materia = self.combo_materia.get()
        if materia != "Todas":
            filtros["id_materia"] = self._materias_map[materia]

        tipo = self.combo_tipo.get()
        if tipo != "Todos":
            filtros["tipo"] = tipo

        try:
            nota_min = float(self.entry_nota_min.get())
            filtros["nota_min"] = nota_min
        except ValueError:
            pass

        try:
            nota_max = float(self.entry_nota_max.get())
            filtros["nota_max"] = nota_max
        except ValueError:
            pass

        f_desde = self.selector_desde.obtener()
        if f_desde:
            filtros["fecha_desde"] = f_desde

        f_hasta = self.selector_hasta.obtener()
        if f_hasta:
            filtros["fecha_hasta"] = f_hasta

        return filtros

    def _cargar_tabla(self) -> None:
        # Validar rango de fechas
        f_desde = self.selector_desde.obtener()
        f_hasta = self.selector_hasta.obtener()
        if f_desde and f_hasta and f_desde > f_hasta:
            if self.on_actualizar_estado:
                self.on_actualizar_estado("Fecha 'desde' no puede ser posterior a 'hasta'")
            self.tabla.cargar_datos([])
            self.lbl_resultados.configure(text="0 resultado(s) (rango inválido)")
            return

        filtros = self._get_filtros()
        resultados = buscar_notas(self.datos, filtros)

        filas = []
        for n in resultados:
            filas.append({
                "fecha": n["fecha"],
                "alumno": f"{n['alumno']['apellido']}, {n['alumno']['nombre']}",
                "dni": n["alumno"]["dni"],
                "materia": n["materia"]["nombre"],
                "valor": f"{n['valor']:.2f}",
                "tipo": n["tipo"],
                "_id": n["id"],
            })

        self.tabla.cargar_datos(filas)
        self.lbl_resultados.configure(text=f"{len(filas)} resultado(s)")
        if self.on_actualizar_estado:
            self.on_actualizar_estado(f"{len(filas)} nota(s) encontrada(s)")

    def _on_seleccion_tabla(self, fila: dict) -> None:
        self._nota_seleccionada = fila["_id"]
        self.btn_editar.configure(state="normal")
        self.btn_eliminar.configure(state="normal")

    def _nueva_nota(self) -> None:
        FormularioNota(self, self.datos, callback=self._cargar_tabla).mostrar()

    def _editar_nota(self) -> None:
        if not hasattr(self, "_nota_seleccionada"):
            return
        FormularioNota(self, self.datos, nota_id=self._nota_seleccionada,
                       callback=self._cargar_tabla).mostrar()

    def _eliminar_nota(self) -> None:
        if not hasattr(self, "_nota_seleccionada"):
            return

        nota_id = self._nota_seleccionada
        nota = next((n for n in self.datos["notas"] if n["id"] == nota_id), None)
        if not nota:
            return

        alumno = next((a for a in self.datos["alumnos"] if a["id"] == nota["id_alumno"]), None)
        materia = next((m for m in self.datos["materias"] if m["id"] == nota["id_materia"]), None)
        if alumno and materia:
            msg = (f"Eliminar nota {nota['valor']} ({nota['tipo']}) de "
                   f"{alumno['apellido']}, {alumno['nombre']} en {materia['nombre']}?")
        else:
            msg = "¿Eliminar esta nota?"

        if confirmar(self, "Confirmar eliminación", msg, btn_si="Sí, borrar", peligro=True):
            res = mod_notas.eliminar_nota(nota_id)
            if not res["ok"]:
                error(self, "Error", res["error"])
            else:
                self._cargar_tabla()
                if self.on_actualizar_estado:
                    self.on_actualizar_estado("Nota eliminada")

    def _on_delete_key(self, event=None):
        if self.btn_eliminar["state"] == "normal":
            self._eliminar_nota()

    def actualizar_datos(self, datos: dict):
        self.datos = datos
        self._actualizar_combos()
        self._cargar_tabla()

    def destroy(self) -> None:
        """Cancela after pendiente al destruir el panel."""
        if self._after_id:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
        super().destroy()


class FormularioNota(tk.Toplevel):
    """Modal para crear/editar nota."""

    def __init__(self, parent, datos: dict, nota_id: int = None, callback=None):
        super().__init__(parent)
        self.datos = datos
        self.nota_id = nota_id
        self.callback = callback
        self.title("Nueva nota" if nota_id is None else "Editar nota")
        self.resizable(False, False)
        self.configure(bg="#F4F6F8")
        self.transient(parent)
        self.grab_set()

        self._construir_ui()
        self._centrar()

        if nota_id:
            self._cargar_datos(nota_id)
        else:
            # Por defecto: alumno 1, materia 1, hoy
            if self.datos["alumnos"]:
                self.combo_alumno.current(0)
            if self.datos["materias"]:
                self.combo_materia.current(0)
            # El selector de fecha del formulario NO usa permitir_vacio: arranca con hoy

        self.combo_alumno.focus_set()

    def _centrar(self):
        self.update_idletasks()
        x = self.winfo_toplevel().winfo_rootx() + (self.winfo_toplevel().winfo_width() // 2) - (self.winfo_width() // 2)
        y = self.winfo_toplevel().winfo_rooty() + (self.winfo_toplevel().winfo_height() // 2) - (self.winfo_height() // 2)
        self.geometry(f"+{x}+{y}")

    def _construir_ui(self):
        main = ttk.Frame(self, style="Panel.TFrame", padding=20)
        main.pack(fill="both", expand=True)
        main.grid_columnconfigure(1, weight=1)

        # Alumno
        ttk.Label(main, text="Alumno *", style="App.TLabel").grid(row=0, column=0, sticky="w", pady=6)
        alumnos = [f"{a['apellido']}, {a['nombre']} ({a['dni']})" for a in self.datos["alumnos"]]
        self.combo_alumno = ttk.Combobox(main, style="App.TCombobox",
                                          values=alumnos, state="readonly", width=40)
        self.combo_alumno.grid(row=0, column=1, sticky="ew", pady=6)

        # Materia
        ttk.Label(main, text="Materia *", style="App.TLabel").grid(row=1, column=0, sticky="w", pady=6)
        materias = [f"{m['codigo']} - {m['nombre']}" for m in self.datos["materias"]]
        self.combo_materia = ttk.Combobox(main, style="App.TCombobox",
                                           values=materias, state="readonly", width=40)
        self.combo_materia.grid(row=1, column=1, sticky="ew", pady=6)

        # Valor
        ttk.Label(main, text="Nota * (1-10)", style="App.TLabel").grid(row=2, column=0, sticky="w", pady=6)
        self.entry_valor = ttk.Entry(main, style="App.TEntry", width=10)
        self.entry_valor.grid(row=2, column=1, sticky="w", pady=6)

        # Tipo
        ttk.Label(main, text="Tipo *", style="App.TLabel").grid(row=3, column=0, sticky="w", pady=6)
        self.combo_tipo = ttk.Combobox(main, style="App.TCombobox", width=20,
                                        values=["Parcial", "Recuperatorio", "Trabajo práctico", "Final"],
                                        state="readonly")
        self.combo_tipo.current(0)
        self.combo_tipo.grid(row=3, column=1, sticky="w", pady=6)

        # Fecha (SIN permitir_vacio: arranca con hoy)
        ttk.Label(main, text="Fecha *", style="App.TLabel").grid(row=4, column=0, sticky="w", pady=6)
        self.selector_fecha = SelectorFecha(main, maximo_hoy=True)
        self.selector_fecha.grid(row=4, column=1, sticky="w", pady=6)

        # Botones
        btn_frame = ttk.Frame(main, style="Panel.TFrame")
        btn_frame.grid(row=5, column=0, columnspan=2, pady=(20, 0))

        ttk.Button(btn_frame, text="Cancelar", style="Secundario.TButton",
                   command=self.destroy).pack(side="right", padx=8)
        ttk.Button(btn_frame, text="Guardar", style="Primario.TButton",
                   command=self._guardar).pack(side="right")

        self.bind("<Return>", lambda e: self._guardar())
        self.bind("<Escape>", lambda e: self.destroy())

    def _cargar_datos(self, nota_id):
        res = mod_notas.obtener_nota(nota_id)
        if not res["ok"]:
            return
        n = res["dato"]

        # Alumno
        idx_alu = next((i for i, a in enumerate(self.datos["alumnos"]) if a["id"] == n["id_alumno"]), 0)
        self.combo_alumno.current(idx_alu)

        # Materia
        idx_mat = next((i for i, m in enumerate(self.datos["materias"]) if m["id"] == n["id_materia"]), 0)
        self.combo_materia.current(idx_mat)

        self.entry_valor.insert(0, str(n["valor"]))
        tipo_idx = ["Parcial", "Recuperatorio", "Trabajo práctico", "Final"].index(n["tipo"])
        self.combo_tipo.current(tipo_idx)
        self.selector_fecha.establecer(n["fecha"])

    def _guardar(self):
        # Obtener IDs seleccionados
        idx_alu = self.combo_alumno.current()
        idx_mat = self.combo_materia.current()
        if idx_alu < 0 or idx_mat < 0:
            error(self, "Error", "Seleccioná alumno y materia")
            return

        alumno_id = self.datos["alumnos"][idx_alu]["id"]
        materia_id = self.datos["materias"][idx_mat]["id"]

        datos = {
            "id_alumno": alumno_id,
            "id_materia": materia_id,
            "valor": self.entry_valor.get().strip(),
            "tipo": self.combo_tipo.get(),
            "fecha": self.selector_fecha.obtener() or "",
        }

        if self.nota_id:
            res = mod_notas.editar_nota(self.nota_id, datos)
        else:
            res = mod_notas.cargar_nota(datos)

        if not res["ok"]:
            error(self, "Error", res["error"])
            return

        self.destroy()
        if self.callback:
            self.callback()

    def mostrar(self):
        self.wait_window()