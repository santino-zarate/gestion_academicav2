"""Panel Alumnos: tabla, buscador, formulario modal (nuevo/editar/eliminar)."""

import tkinter as tk
from tkinter import ttk
from ui.estilos import FUENTE_DEFAULT
from ui.tabla import TablaOrdenable
from ui.dialogos import confirmar, error, info
from ui.selector_fecha import SelectorFecha
import academico.alumnos as mod_alumnos
import academico.notas as mod_notas


class PanelAlumnos(ttk.Frame):
    """Panel de gestión de alumnos."""

    COLUMNAS = [
        {"id": "dni", "texto": "DNI", "ancho": 110, "ancla": "center"},
        {"id": "apellido", "texto": "Apellido", "ancho": 160, "ancla": "w"},
        {"id": "nombre", "texto": "Nombre", "ancho": 160, "ancla": "w"},
        {"id": "anio_ingreso", "texto": "Año ingreso", "ancho": 100, "ancla": "center"},
        {"id": "promedio", "texto": "Promedio general", "ancho": 130, "ancla": "center"},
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
        ttk.Label(self, text="Alumnos", style="Titulo.TLabel").grid(
            row=0, column=0, sticky="w", pady=(0, 12)
        )

        # --- Buscador ---
        buscador_frame = ttk.Frame(self, style="Panel.TFrame")
        buscador_frame.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        buscador_frame.grid_columnconfigure(1, weight=1)

        ttk.Label(buscador_frame, text="Buscar:", style="App.TLabel").grid(
            row=0, column=0, padx=(0, 8)
        )
        self.entry_buscar = ttk.Entry(buscador_frame, style="App.TEntry")
        self.entry_buscar.grid(row=0, column=1, sticky="ew", padx=(0, 8))
        self.entry_buscar.bind("<KeyRelease>", self._on_buscar)
        self.entry_buscar.bind("<Return>", lambda e: self._cargar_tabla())

        ttk.Button(
            buscador_frame, text="Limpiar", style="Secundario.TButton",
            command=self._limpiar_buscar
        ).grid(row=0, column=2)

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
            btn_frame, text="➕  Nuevo", style="Primario.TButton",
            command=self._nuevo_alumno
        ).pack(side="left", padx=(0, 8))

        self.btn_editar = ttk.Button(
            btn_frame, text="✏️  Editar", style="Secundario.TButton",
            command=self._editar_alumno, state="disabled"
        )
        self.btn_editar.pack(side="left", padx=(0, 8))

        self.btn_eliminar = ttk.Button(
            btn_frame, text="🗑️  Eliminar", style="Peligro.TButton",
            command=self._eliminar_alumno, state="disabled"
        )
        self.btn_eliminar.pack(side="left")

        # Bind teclas
        self.bind_all("<Delete>", self._on_delete_key)
        self.bind_all("<F2>", lambda e: self._editar_alumno() if self.btn_editar["state"] == "normal" else None)

    def _on_buscar(self, event=None):
        self._cargar_tabla()

    def _limpiar_buscar(self):
        self.entry_buscar.delete(0, tk.END)
        self._cargar_tabla()

    def _get_filtro_texto(self) -> str:
        return self.entry_buscar.get().strip()

    def _cargar_tabla(self) -> None:
        """Carga la tabla con datos filtrados."""
        from academico.busqueda import buscar_alumnos

        texto = self._get_filtro_texto()
        resultados = buscar_alumnos(self.datos, texto=texto if texto else None)

        filas = []
        for a in resultados:
            # Calcular promedio general
            res_prom = mod_notas.promedio_general_alumno(a["id"])
            promedio = res_prom["dato"] if res_prom["ok"] else None

            filas.append({
                "dni": a["dni"],
                "apellido": a["apellido"],
                "nombre": a["nombre"],
                "anio_ingreso": a.get("anio_ingreso") or "—",
                "promedio": f"{promedio:.2f}" if promedio is not None else "—",
                "_id": a["id"],  # campo interno
            })

        self.tabla.cargar_datos(filas)
        if self.on_actualizar_estado:
            self.on_actualizar_estado(f"{len(filas)} alumno(s) encontrado(s)")

    def _on_seleccion_tabla(self, fila: dict) -> None:
        self._alumno_seleccionado = fila["_id"]
        self.btn_editar.configure(state="normal")
        self.btn_eliminar.configure(state="normal")

    def _nuevo_alumno(self) -> None:
        FormularioAlumno(self, self.datos, callback=self._cargar_tabla).mostrar()

    def _editar_alumno(self) -> None:
        if not hasattr(self, "_alumno_seleccionado"):
            return
        FormularioAlumno(self, self.datos, alumno_id=self._alumno_seleccionado,
                         callback=self._cargar_tabla).mostrar()

    def _eliminar_alumno(self) -> None:
        if not hasattr(self, "_alumno_seleccionado"):
            return

        alumno_id = self._alumno_seleccionado
        alumno = next((a for a in self.datos["alumnos"] if a["id"] == alumno_id), None)
        if not alumno:
            return

        # Contar notas asociadas
        cant_notas = sum(1 for n in self.datos["notas"] if n["id_alumno"] == alumno_id)
        if cant_notas > 0:
            msg = (f"El alumno {alumno['apellido']}, {alumno['nombre']} "
                   f"tiene {cant_notas} nota(s) asociada(s).\n"
                   f"Si confirmás, se borrarán el alumno y todas sus notas.")
            if not confirmar(self, "Confirmar eliminación", msg, btn_si="Sí, borrar todo", peligro=True):
                return
            res = mod_alumnos.eliminar(alumno_id, confirmar=True)
        else:
            msg = f"¿Eliminar a {alumno['apellido']}, {alumno['nombre']}?"
            if not confirmar(self, "Confirmar eliminación", msg, btn_si="Sí, borrar", peligro=True):
                return
            res = mod_alumnos.eliminar(alumno_id, confirmar=False)

        if not res["ok"]:
            error(self, "Error", res["error"])
        else:
            self._cargar_tabla()
            if self.on_actualizar_estado:
                self.on_actualizar_estado("Alumno eliminado")

    def _on_delete_key(self, event=None):
        if self.btn_eliminar["state"] == "normal":
            self._eliminar_alumno()

    def actualizar_datos(self, datos: dict):
        """Actualiza la referencia a datos y recarga."""
        self.datos = datos
        self._cargar_tabla()


class FormularioAlumno(tk.Toplevel):
    """Modal para crear/editar alumno."""

    def __init__(self, parent, datos: dict, alumno_id: int = None, callback=None):
        super().__init__(parent)
        self.datos = datos
        self.alumno_id = alumno_id
        self.callback = callback
        self.title("Nuevo alumno" if alumno_id is None else "Editar alumno")
        self.resizable(False, False)
        self.configure(bg="#F4F6F8")
        self.transient(parent)
        self.grab_set()

        self._construir_ui()
        self._centrar()

        if alumno_id:
            self._cargar_datos(alumno_id)

        # Foco inicial
        self.entry_dni.focus_set()

    def _centrar(self):
        self.update_idletasks()
        x = self.winfo_toplevel().winfo_rootx() + (self.winfo_toplevel().winfo_width() // 2) - (self.winfo_width() // 2)
        y = self.winfo_toplevel().winfo_rooty() + (self.winfo_toplevel().winfo_height() // 2) - (self.winfo_height() // 2)
        self.geometry(f"+{x}+{y}")

    def _construir_ui(self):
        main = ttk.Frame(self, style="Panel.TFrame", padding=20)
        main.pack(fill="both", expand=True)
        main.grid_columnconfigure(1, weight=1)

        # DNI
        ttk.Label(main, text="DNI *", style="App.TLabel").grid(row=0, column=0, sticky="w", pady=6)
        self.entry_dni = ttk.Entry(main, style="App.TEntry", width=20)
        self.entry_dni.grid(row=0, column=1, sticky="ew", pady=6)

        # Nombre
        ttk.Label(main, text="Nombre *", style="App.TLabel").grid(row=1, column=0, sticky="w", pady=6)
        self.entry_nombre = ttk.Entry(main, style="App.TEntry")
        self.entry_nombre.grid(row=1, column=1, sticky="ew", pady=6)

        # Apellido
        ttk.Label(main, text="Apellido *", style="App.TLabel").grid(row=2, column=0, sticky="w", pady=6)
        self.entry_apellido = ttk.Entry(main, style="App.TEntry")
        self.entry_apellido.grid(row=2, column=1, sticky="ew", pady=6)

        # Email
        ttk.Label(main, text="Email", style="App.TLabel").grid(row=3, column=0, sticky="w", pady=6)
        self.entry_email = ttk.Entry(main, style="App.TEntry")
        self.entry_email.grid(row=3, column=1, sticky="ew", pady=6)

        # Año ingreso
        ttk.Label(main, text="Año de ingreso", style="App.TLabel").grid(row=4, column=0, sticky="w", pady=6)
        self.entry_anio = ttk.Entry(main, style="App.TEntry", width=10)
        self.entry_anio.grid(row=4, column=1, sticky="w", pady=6)

        # Botones
        btn_frame = ttk.Frame(main, style="Panel.TFrame")
        btn_frame.grid(row=5, column=0, columnspan=2, pady=(20, 0))

        ttk.Button(btn_frame, text="Cancelar", style="Secundario.TButton",
                   command=self.destroy).pack(side="right", padx=8)
        ttk.Button(btn_frame, text="Guardar", style="Primario.TButton",
                   command=self._guardar).pack(side="right")

        self.bind("<Return>", lambda e: self._guardar())
        self.bind("<Escape>", lambda e: self.destroy())

    def _cargar_datos(self, alumno_id):
        res = mod_alumnos.obtener(alumno_id)
        if res["ok"]:
            a = res["dato"]
            self.entry_dni.insert(0, a["dni"])
            self.entry_nombre.insert(0, a["nombre"])
            self.entry_apellido.insert(0, a["apellido"])
            if a.get("email"):
                self.entry_email.insert(0, a["email"])
            if a.get("anio_ingreso"):
                self.entry_anio.insert(0, str(a["anio_ingreso"]))

    def _guardar(self):
        datos = {
            "dni": self.entry_dni.get().strip(),
            "nombre": self.entry_nombre.get().strip(),
            "apellido": self.entry_apellido.get().strip(),
            "email": self.entry_email.get().strip(),
            "anio_ingreso": self.entry_anio.get().strip() or None,
        }

        if self.alumno_id:
            res = mod_alumnos.editar(self.alumno_id, datos)
        else:
            res = mod_alumnos.crear(datos)

        if not res["ok"]:
            error(self, "Error", res["error"])
            return

        self.destroy()
        if self.callback:
            self.callback()

    def mostrar(self):
        self.wait_window()