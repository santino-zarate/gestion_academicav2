"""Panel Inicio: tarjetas resumen del sistema."""

import tkinter as tk
from tkinter import ttk
from ui.estilos import (
    COLOR_PRIMARIO, COLOR_FONDO_PANEL, COLOR_TEXTO, COLOR_TEXTO_SECUNDARIO,
    COLOR_EXITO, COLOR_BORDE, FUENTE_TITULO, FUENTE_SUBTITULO, FUENTE_DEFAULT
)
import academico.alumnos as mod_alumnos
import academico.materias as mod_materias
import academico.notas as mod_notas


class PanelInicio(ttk.Frame):
    """Panel de inicio con tarjetas de resumen."""

    def __init__(self, parent, on_actualizar_estado=None):
        super().__init__(parent, style="Panel.TFrame")
        self.on_actualizar_estado = on_actualizar_estado
        self._construir_ui()

    def _construir_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)

        # Título
        ttk.Label(self, text="Inicio", style="Titulo.TLabel").grid(
            row=0, column=0, sticky="w", pady=(0, 20)
        )

        # Grid de tarjetas (2x2)
        tarjetas_frame = ttk.Frame(self, style="Panel.TFrame")
        tarjetas_frame.grid(row=1, column=0, sticky="ew")
        for i in range(2):
            tarjetas_frame.grid_columnconfigure(i, weight=1)

        self.tarjetas = {}

        # Tarjeta 1: Alumnos
        self.tarjetas["alumnos"] = self._crear_tarjeta(
            tarjetas_frame, "👥  Alumnos", "0", COLOR_PRIMARIO, 0, 0
        )
        # Tarjeta 2: Materias
        self.tarjetas["materias"] = self._crear_tarjeta(
            tarjetas_frame, "📚  Materias", "0", "#2A6BA6", 0, 1
        )
        # Tarjeta 3: Notas
        self.tarjetas["notas"] = self._crear_tarjeta(
            tarjetas_frame, "📝  Notas cargadas", "0", "#0078D7", 1, 0
        )
        # Tarjeta 4: Promedio general
        self.tarjetas["promedio"] = self._crear_tarjeta(
            tarjetas_frame, "📊  Promedio general del sistema", "—", COLOR_EXITO, 1, 1
        )

    def _crear_tarjeta(self, parent, titulo, valor, color, fila, col):
        frame = ttk.Frame(parent, style="Panel.TFrame", relief="solid", borderwidth=1)
        frame.grid(row=fila, column=col, sticky="nsew", padx=8, pady=8, ipadx=16, ipady=16)
        frame.grid_columnconfigure(0, weight=1)

        # Línea de color arriba
        tk.Frame(frame, height=4, bg=color).grid(row=0, column=0, sticky="ew")

        ttk.Label(frame, text=titulo, style="Subtitulo.TLabel", foreground=COLOR_TEXTO_SECUNDARIO)\
            .grid(row=1, column=0, sticky="w", pady=(8, 4))
        lbl_valor = ttk.Label(frame, text=valor, style="Titulo.TLabel", foreground=color)
        lbl_valor.grid(row=2, column=0, sticky="w")

        return {"frame": frame, "valor": lbl_valor}

    def actualizar(self, datos: dict) -> None:
        """Actualiza los valores con los datos cargados."""
        # Contar alumnos
        n_alumnos = len(datos.get("alumnos", []))
        self.tarjetas["alumnos"]["valor"].configure(text=str(n_alumnos))

        # Contar materias
        n_materias = len(datos.get("materias", []))
        self.tarjetas["materias"]["valor"].configure(text=str(n_materias))

        # Contar notas
        n_notas = len(datos.get("notas", []))
        self.tarjetas["notas"]["valor"].configure(text=str(n_notas))

        # Promedio general del sistema
        valores = [n["valor"] for n in datos.get("notas", [])]
        if valores:
            prom = round(sum(valores) / len(valores), 2)
            self.tarjetas["promedio"]["valor"].configure(text=str(prom))
        else:
            self.tarjetas["promedio"]["valor"].configure(text="—")

        if self.on_actualizar_estado:
            self.on_actualizar_estado(f"Alumnos: {n_alumnos} | Materias: {n_materias} | Notas: {n_notas}")