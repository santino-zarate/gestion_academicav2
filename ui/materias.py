"""Panel Materias: tabla, buscador, filtro por año, formulario modal."""

import tkinter as tk
from tkinter import ttk
from ui.estilos import FUENTE_DEFAULT
from ui.tabla import TablaOrdenable
from ui.dialogos import confirmar, error
import academico.materias as mod_materias
import academico.notas as mod_notas
from academico.busqueda import buscar_materias


class PanelMaterias(ttk.Frame):
    """Panel de gestión de materias."""

    COLUMNAS = [
        {"id": "codigo", "texto": "Código", "ancho": 100, "ancla": "center"},
        {"id": "nombre", "texto": "Nombre", "ancho": 220, "ancla": "w"},
        {"id": "anio_carrera", "texto": "Año carrera", "ancho": 100, "ancla": "center"},
        {"id": "cuatrimestre", "texto": "Cuatrimestre", "ancho": 110, "ancla": "center"},
        {"id": "cant_notas", "texto": "Notas cargadas", "ancho": 110, "ancla": "center"},
        {"id": "promedio", "texto": "Promedio", "ancho": 100, "ancla": "center"},
    ]

    def __init__(self, parent, datos: dict, on_actualizar_estado=None):
        super().__init__(parent, style="Panel.TFrame")
        self.datos = datos
        self.on_actualizar_estado = on_actualizar_estado
        self._construir_ui()
        self._cargar_tabla()

    def _construir_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Título
        ttk.Label(self, text="Materias", style="Titulo.TLabel").grid(
            row=0, column=0, sticky="w", pady=(0, 12)
        )

        # --- Filtros ---
        filtros_frame = ttk.Frame(self, style="Panel.TFrame")
        filtros_frame.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        filtros_frame.grid_columnconfigure(1, weight=1)

        ttk.Label(filtros_frame, text="Buscar:", style="App.TLabel").grid(
            row=0, column=0, padx=(0, 8)
        )
        self.entry_buscar = ttk.Entry(filtros_frame, style="App.TEntry")
        self.entry_buscar.grid(row=0, column=1, sticky="ew", padx=(0, 8))
        self.entry_buscar.bind("<KeyRelease>", self._on_buscar)

        ttk.Label(filtros_frame, text="Año carrera:", style="App.TLabel").grid(
            row=0, column=2, padx=(16, 8)
        )
        self.combo_anio = ttk.Combobox(
            filtros_frame, style="App.TCombobox", width=10,
            values=["Todos", 1, 2, 3, 4, 5, 6], state="readonly"
        )
        self.combo_anio.current(0)
        self.combo_anio.grid(row=0, column=3, padx=(0, 8))
        self.combo_anio.bind("<<ComboboxSelected>>", self._on_buscar)

        ttk.Button(
            filtros_frame, text="Limpiar", style="Secundario.TButton",
            command=self._limpiar_filtros
        ).grid(row=0, column=4)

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

        ttk.Button(
            btn_frame, text="➕  Nueva", style="Primario.TButton",
            command=self._nueva_materia
        ).pack(side="left", padx=(0, 8))

        self.btn_editar = ttk.Button(
            btn_frame, text="✏️  Editar", style="Secundario.TButton",
            command=self._editar_materia, state="disabled"
        )
        self.btn_editar.pack(side="left", padx=(0, 8))

        self.btn_eliminar = ttk.Button(
            btn_frame, text="🗑️  Eliminar", style="Peligro.TButton",
            command=self._eliminar_materia, state="disabled"
        )
        self.btn_eliminar.pack(side="left")

        self.bind_all("<Delete>", self._on_delete_key)
        self.bind_all("<F2>", lambda e: self._editar_materia() if self.btn_editar["state"] == "normal" else None)

    def _on_buscar(self, event=None):
        self._cargar_tabla()

    def _limpiar_filtros(self):
        self.entry_buscar.delete(0, tk.END)
        self.combo_anio.current(0)
        self._cargar_tabla()

    def _get_filtros(self) -> dict:
        filtros = {}
        texto = self.entry_buscar.get().strip()
        if texto:
            filtros["texto"] = texto
        anio = self.combo_anio.get()
        if anio != "Todos":
            filtros["anio_carrera"] = int(anio)
        return filtros

    def _cargar_tabla(self) -> None:
        filtros = self._get_filtros()
        resultados = buscar_materias(self.datos, **filtros)

        filas = []
        for m in resultados:
            # Contar notas y promedio de la materia
            res_prom = mod_notas.promedio_materia(m["id"])
            promedio = res_prom["dato"] if res_prom["ok"] else None
            cant_notas = len([n for n in self.datos["notas"] if n["id_materia"] == m["id"]])

            cuat = m["cuatrimestre"]
            if cuat == "anual":
                cuat_str = "Anual"
            else:
                cuat_str = f"{cuat}°"

            filas.append({
                "codigo": m["codigo"],
                "nombre": m["nombre"],
                "anio_carrera": str(m["anio_carrera"]),
                "cuatrimestre": cuat_str,
                "cant_notas": str(cant_notas),
                "promedio": f"{promedio:.2f}" if promedio is not None else "—",
                "_id": m["id"],
            })

        self.tabla.cargar_datos(filas)
        if self.on_actualizar_estado:
            self.on_actualizar_estado(f"{len(filas)} materia(s) encontrada(s)")

    def _on_seleccion_tabla(self, fila: dict) -> None:
        self._materia_seleccionada = fila["_id"]
        self.btn_editar.configure(state="normal")
        self.btn_eliminar.configure(state="normal")

    def _nueva_materia(self) -> None:
        FormularioMateria(self, self.datos, callback=self._cargar_tabla).mostrar()

    def _editar_materia(self) -> None:
        if not hasattr(self, "_materia_seleccionada"):
            return
        FormularioMateria(self, self.datos, materia_id=self._materia_seleccionada,
                          callback=self._cargar_tabla).mostrar()

    def _eliminar_materia(self) -> None:
        if not hasattr(self, "_materia_seleccionada"):
            return

        materia_id = self._materia_seleccionada
        materia = next((m for m in self.datos["materias"] if m["id"] == materia_id), None)
        if not materia:
            return

        cant_notas = sum(1 for n in self.datos["notas"] if n["id_materia"] == materia_id)
        if cant_notas > 0:
            msg = (f"La materia {materia['codigo']} - {materia['nombre']} "
                   f"tiene {cant_notas} nota(s) asociada(s).\n"
                   f"Si confirmás, se borrarán la materia y todas sus notas.")
            if not confirmar(self, "Confirmar eliminación", msg, btn_si="Sí, borrar todo", peligro=True):
                return
            res = mod_materias.eliminar(materia_id, confirmar=True)
        else:
            msg = f"¿Eliminar la materia {materia['codigo']} - {materia['nombre']}?"
            if not confirmar(self, "Confirmar eliminación", msg, btn_si="Sí, borrar", peligro=True):
                return
            res = mod_materias.eliminar(materia_id, confirmar=False)

        if not res["ok"]:
            error(self, "Error", res["error"])
        else:
            self._cargar_tabla()
            if self.on_actualizar_estado:
                self.on_actualizar_estado("Materia eliminada")

    def _on_delete_key(self, event=None):
        if self.btn_eliminar["state"] == "normal":
            self._eliminar_materia()

    def actualizar_datos(self, datos: dict):
        self.datos = datos
        self._cargar_tabla()


class FormularioMateria(tk.Toplevel):
    """Modal para crear/editar materia."""

    def __init__(self, parent, datos: dict, materia_id: int = None, callback=None):
        super().__init__(parent)
        self.datos = datos
        self.materia_id = materia_id
        self.callback = callback
        self.title("Nueva materia" if materia_id is None else "Editar materia")
        self.resizable(False, False)
        self.configure(bg="#F4F6F8")
        self.transient(parent)
        self.grab_set()

        self._construir_ui()
        self._centrar()

        if materia_id:
            self._cargar_datos(materia_id)

        self.entry_codigo.focus_set()

    def _centrar(self):
        self.update_idletasks()
        x = self.winfo_toplevel().winfo_rootx() + (self.winfo_toplevel().winfo_width() // 2) - (self.winfo_width() // 2)
        y = self.winfo_toplevel().winfo_rooty() + (self.winfo_toplevel().winfo_height() // 2) - (self.winfo_height() // 2)
        self.geometry(f"+{x}+{y}")

    def _construir_ui(self):
        main = ttk.Frame(self, style="Panel.TFrame", padding=20)
        main.pack(fill="both", expand=True)
        main.grid_columnconfigure(1, weight=1)

        # Código
        ttk.Label(main, text="Código *", style="App.TLabel").grid(row=0, column=0, sticky="w", pady=6)
        self.entry_codigo = ttk.Entry(main, style="App.TEntry", width=15)
        self.entry_codigo.grid(row=0, column=1, sticky="w", pady=6)

        # Nombre
        ttk.Label(main, text="Nombre *", style="App.TLabel").grid(row=1, column=0, sticky="w", pady=6)
        self.entry_nombre = ttk.Entry(main, style="App.TEntry")
        self.entry_nombre.grid(row=1, column=1, sticky="ew", pady=6)

        # Año carrera
        ttk.Label(main, text="Año de carrera *", style="App.TLabel").grid(row=2, column=0, sticky="w", pady=6)
        self.combo_anio = ttk.Combobox(main, style="App.TCombobox", width=5,
                                        values=[1, 2, 3, 4, 5, 6], state="readonly")
        self.combo_anio.current(0)
        self.combo_anio.grid(row=2, column=1, sticky="w", pady=6)

        # Cuatrimestre
        ttk.Label(main, text="Cuatrimestre *", style="App.TLabel").grid(row=3, column=0, sticky="w", pady=6)
        self.combo_cuat = ttk.Combobox(main, style="App.TCombobox", width=10,
                                        values=["1", "2", "Anual"], state="readonly")
        self.combo_cuat.current(0)
        self.combo_cuat.grid(row=3, column=1, sticky="w", pady=6)

        # Botones
        btn_frame = ttk.Frame(main, style="Panel.TFrame")
        btn_frame.grid(row=4, column=0, columnspan=2, pady=(20, 0))

        ttk.Button(btn_frame, text="Cancelar", style="Secundario.TButton",
                   command=self.destroy).pack(side="right", padx=8)
        ttk.Button(btn_frame, text="Guardar", style="Primario.TButton",
                   command=self._guardar).pack(side="right")

        self.bind("<Return>", lambda e: self._guardar())
        self.bind("<Escape>", lambda e: self.destroy())

    def _cargar_datos(self, materia_id):
        res = mod_materias.obtener(materia_id)
        if res["ok"]:
            m = res["dato"]
            self.entry_codigo.insert(0, m["codigo"])
            self.entry_nombre.insert(0, m["nombre"])
            self.combo_anio.current(m["anio_carrera"] - 1)
            cuat = m["cuatrimestre"]
            if cuat == "anual":
                self.combo_cuat.current(2)
            else:
                self.combo_cuat.current(cuat - 1)

    def _guardar(self):
        datos = {
            "codigo": self.entry_codigo.get().strip(),
            "nombre": self.entry_nombre.get().strip(),
            "anio_carrera": int(self.combo_anio.get()),
            "cuatrimestre": self.combo_cuat.get().lower() if self.combo_cuat.get() != "Anual" else "anual",
        }

        if self.materia_id:
            res = mod_materias.editar(self.materia_id, datos)
        else:
            res = mod_materias.crear(datos)

        if not res["ok"]:
            error(self, "Error", res["error"])
            return

        self.destroy()
        if self.callback:
            self.callback()

    def mostrar(self):
        self.wait_window()