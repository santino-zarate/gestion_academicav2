"""Ventana principal con menú lateral, migas de pan, paneles reales y barra de estado."""

import tkinter as tk
from tkinter import ttk
from ui.estilos import (
    aplicar_estilos, centrar_ventana, configurar_ventana_base,
    COLOR_PRIMARIO, COLOR_FONDO, COLOR_FONDO_PANEL, COLOR_BORDE
)
from ui.inicio import PanelInicio
from ui.alumnos import PanelAlumnos
from ui.materias import PanelMaterias
from ui.notas import PanelNotas
from ui.historia import PanelHistoria
from ui.dialogos import info
from academico.almacenamiento import cargar, guardar


class VentanaPrincipal(tk.Tk):
    """Ventana principal del sistema."""

    SECCIONES = [
        ("inicio", "Inicio", "🏠"),
        ("alumnos", "Alumnos", "👥"),
        ("materias", "Materias", "📚"),
        ("notas", "Notas", "📝"),
        ("historia", "Historia académica", "📋"),
    ]

    def __init__(self):
        super().__init__()
        configurar_ventana_base(self, "Sistema de Gestión Académica", 1000, 650)

        # Cargar datos
        res = cargar()
        self.datos = res["dato"]
        if res.get("aviso"):
            # Mostrar aviso después de que la ventana esté visible
            self.after(100, lambda: info(self, "Recuperación de datos", res["aviso"]))

        self._seccion_actual = "inicio"
        self._paneles = {}
        self._construir_ui()

    def _construir_ui(self) -> None:
        # Layout principal: 2 columnas (menú lateral + contenido)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # --- Franja superior ---
        self.barra_superior = ttk.Frame(self, style="BarraSuperior.TFrame", height=44)
        self.barra_superior.grid(row=0, column=0, columnspan=2, sticky="ew")
        self.barra_superior.grid_propagate(False)

        ttk.Label(
            self.barra_superior, text="SISTEMA DE GESTIÓN ACADÉMICA",
            style="TituloBarra.TLabel"
        ).pack(side="left", padx=20, pady=10)

        ttk.Label(
            self.barra_superior, text="Administración",
            style="UsuarioBarra.TLabel"
        ).pack(side="right", padx=20, pady=10)

        # --- Menú lateral ---
        self.menu_lateral = ttk.Frame(self, style="MenuLateral.TFrame", width=220)
        self.menu_lateral.grid(row=1, column=0, sticky="nsw")
        self.menu_lateral.grid_propagate(False)

        ttk.Label(
            self.menu_lateral, text="MENÚ PRINCIPAL",
            background=COLOR_FONDO_PANEL, foreground="#667085",
            font=("Segoe UI", 9, "bold")
        ).pack(fill="x", padx=16, pady=(16, 8))

        ttk.Separator(self.menu_lateral, orient="horizontal", style="App.TSeparator")\
            .pack(fill="x", padx=12, pady=(0, 8))

        self._botones_menu = {}
        for key, texto, icono in self.SECCIONES:
            btn = ttk.Button(
                self.menu_lateral,
                text=f"  {icono}  {texto}",
                style="Link.TButton",
                command=lambda k=key: self.cambiar_seccion(k)
            )
            btn.pack(fill="x", padx=12, pady=2)
            self._botones_menu[key] = btn

        ttk.Separator(self.menu_lateral, orient="horizontal", style="App.TSeparator")\
            .pack(fill="x", padx=12, pady=(8, 0))

        # --- Zona central ---
        self.zona_central = ttk.Frame(self, style="Panel.TFrame")
        self.zona_central.grid(row=1, column=1, sticky="nsew", padx=0, pady=0)
        self.zona_central.grid_columnconfigure(0, weight=1)
        self.zona_central.grid_rowconfigure(2, weight=1)

        # Migas de pan
        self.frame_migas = ttk.Frame(self.zona_central, style="Panel.TFrame")
        self.frame_migas.grid(row=0, column=0, sticky="ew", padx=24, pady=(16, 0))
        self.lbl_migas = ttk.Label(self.frame_migas, text="", style="Migajas.TLabel")
        self.lbl_migas.pack(side="left")

        ttk.Separator(self.zona_central, orient="horizontal", style="App.TSeparator")\
            .grid(row=1, column=0, sticky="ew", padx=24, pady=(8, 0))

        # Contenedor de contenido
        self.contenedor = ttk.Frame(self.zona_central, style="Panel.TFrame")
        self.contenedor.grid(row=2, column=0, sticky="nsew", padx=24, pady=16)
        self.contenedor.grid_columnconfigure(0, weight=1)
        self.contenedor.grid_rowconfigure(0, weight=1)

        # --- Barra de estado ---
        self.barra_estado = ttk.Frame(self, style="BarraEstado.TFrame", height=28)
        self.barra_estado.grid(row=2, column=0, columnspan=2, sticky="ew")
        self.barra_estado.grid_propagate(False)
        self.lbl_estado = ttk.Label(self.barra_estado, text="Listo.", style="Estado.TLabel")
        self.lbl_estado.pack(side="left", padx=16, pady=4)

        # Inicializar sección
        self.cambiar_seccion("inicio")

    def cambiar_seccion(self, clave: str) -> None:
        """Cambia a la sección indicada."""
        if clave not in [s[0] for s in self.SECCIONES]:
            return

        self._seccion_actual = clave

        # Actualizar botones del menú (marcar activo)
        for k, btn in self._botones_menu.items():
            if k == clave:
                btn.configure(style="Primario.TButton")
            else:
                btn.configure(style="Link.TButton")

        # Actualizar migas de pan
        nombre = next(s[1] for s in self.SECCIONES if s[0] == clave)
        if clave == "inicio":
            self.lbl_migas.configure(text="Inicio")
        else:
            self.lbl_migas.configure(text=f"Inicio › {nombre}")

        # Limpiar contenedor
        for w in self.contenedor.winfo_children():
            w.destroy()

        # Obtener o crear panel
        if clave not in self._paneles:
            self._paneles[clave] = self._crear_panel(clave)

        panel = self._paneles[clave]
        panel.grid(row=0, column=0, sticky="nsew")
        self.contenedor.grid_columnconfigure(0, weight=1)
        self.contenedor.grid_rowconfigure(0, weight=1)

        # Actualizar datos del panel
        if hasattr(panel, "actualizar_datos"):
            panel.actualizar_datos(self.datos)
        elif clave == "inicio" and hasattr(panel, "actualizar"):
            panel.actualizar(self.datos)

        # Actualizar barra de estado
        self.lbl_estado.configure(text=f"Sección: {nombre}")

    def _crear_panel(self, clave: str):
        """Crea el panel correspondiente a la sección."""
        if clave == "inicio":
            return PanelInicio(self.contenedor, on_actualizar_estado=self.establecer_estado)
        elif clave == "alumnos":
            return PanelAlumnos(self.contenedor, self.datos, on_actualizar_estado=self.establecer_estado)
        elif clave == "materias":
            return PanelMaterias(self.contenedor, self.datos, on_actualizar_estado=self.establecer_estado)
        elif clave == "notas":
            return PanelNotas(self.contenedor, self.datos, on_actualizar_estado=self.establecer_estado)
        elif clave == "historia":
            return PanelHistoria(self.contenedor, self.datos, on_actualizar_estado=self.establecer_estado)

    def actualizar_datos(self, nuevos_datos: dict):
        """Actualiza los datos en todos los paneles."""
        self.datos = nuevos_datos
        for panel in self._paneles.values():
            if hasattr(panel, "actualizar_datos"):
                panel.actualizar_datos(nuevos_datos)
            elif hasattr(panel, "actualizar"):
                panel.actualizar(nuevos_datos)

    def establecer_estado(self, mensaje: str) -> None:
        """Actualiza el mensaje en la barra de estado."""
        self.lbl_estado.configure(text=mensaje)

    def _guardar_datos(self) -> bool:
        """Guarda los datos actuales en disco."""
        res = guardar(self.datos)
        if not res["ok"]:
            from ui.dialogos import error
            error(self, "Error al guardar", res["error"])
            return False
        return True


def main():
    """Punto de entrada de la aplicación."""
    app = VentanaPrincipal()
    app.mainloop()


if __name__ == "__main__":
    main()