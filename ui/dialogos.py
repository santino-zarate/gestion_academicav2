"""Diálogos reutilizables: confirmación, error, información."""

import tkinter as tk
from tkinter import ttk
from ui.estilos import (
    COLOR_PRIMARIO, COLOR_PRIMARIO_HOVER, COLOR_PELIGRO, COLOR_PELIGRO_HOVER,
    COLOR_FONDO_PANEL, COLOR_TEXTO, COLOR_ERROR_BG, COLOR_ERROR_BORDE, COLOR_ERROR_TEXTO,
    FUENTE_DEFAULT, FUENTE_TITULO, centrar_ventana
)


class DialogoBase(tk.Toplevel):
    """Base para diálogos modales."""

    def __init__(self, parent: tk.Widget, titulo: str, ancho: int = 400):
        super().__init__(parent)
        self.title(titulo)
        self.resizable(False, False)
        self.configure(bg=COLOR_FONDO_PANEL)
        self.transient(parent)
        self.grab_set()
        self._resultado = None
        self.protocol("WM_DELETE_WINDOW", self._on_cancelar)
        centrar_ventana(self, ancho, 180)

        # Contenedor principal
        self.frame = ttk.Frame(self, style="Panel.TFrame", padding=20)
        self.frame.pack(fill="both", expand=True)
        self.frame.grid_columnconfigure(0, weight=1)

    def _on_cancelar(self) -> None:
        self._resultado = False
        self.destroy()

    def mostrar(self) -> any:
        """Bloquea hasta que se cierra y devuelve el resultado."""
        self.wait_window()
        return self._resultado


class ConfirmarDialogo(DialogoBase):
    """Diálogo de confirmación con mensaje y botones Sí/No."""

    def __init__(
        self,
        parent: tk.Widget,
        titulo: str,
        mensaje: str,
        btn_si: str = "Sí, borrar",
        btn_no: str = "Cancelar",
        peligro: bool = True
    ):
        super().__init__(parent, titulo, 420)

        ttk.Label(
            self.frame, text=mensaje, style="App.TLabel",
            wraplength=360, justify="center"
        ).grid(row=0, column=0, pady=(0, 20))

        btn_frame = ttk.Frame(self.frame, style="Panel.TFrame")
        btn_frame.grid(row=1, column=0)

        estilo_si = "Peligro.TButton" if peligro else "Primario.TButton"
        ttk.Button(
            btn_frame, text=btn_si, style=estilo_si,
            command=self._on_si
        ).pack(side="left", padx=8)

        ttk.Button(
            btn_frame, text=btn_no, style="Secundario.TButton",
            command=self._on_cancelar
        ).pack(side="left", padx=8)

        self.bind("<Return>", lambda e: self._on_si())
        self.bind("<Escape>", lambda e: self._on_cancelar())

    def _on_si(self) -> None:
        self._resultado = True
        self.destroy()


class ErrorDialogo(DialogoBase):
    """Diálogo de error con mensaje y botón Aceptar."""

    def __init__(self, parent: tk.Widget, titulo: str, mensaje: str):
        super().__init__(parent, titulo, 400)
        self.configure(bg=COLOR_ERROR_BG)
        self.frame.configure(style="Panel.TFrame")

        # Marco con borde rojo
        marco = ttk.Frame(self.frame, style="Panel.TFrame", padding=16)
        marco.grid(row=0, column=0, sticky="ew", pady=(0, 16))
        marco.grid_columnconfigure(0, weight=1)

        # Configurar borde visual (simulado con frame interno)
        marco.configure(relief="solid", borderwidth=1)

        ttk.Label(
            marco, text="⚠  " + mensaje, style="App.TLabel",
            wraplength=340, justify="left", foreground=COLOR_ERROR_TEXTO
        ).grid(row=0, column=0, sticky="w")

        ttk.Button(
            self.frame, text="Aceptar", style="Primario.TButton",
            command=self._on_cancelar
        ).grid(row=1, column=0)

        self.bind("<Return>", lambda e: self._on_cancelar())
        self.bind("<Escape>", lambda e: self._on_cancelar())


class InfoDialogo(DialogoBase):
    """Diálogo informativo simple."""

    def __init__(self, parent: tk.Widget, titulo: str, mensaje: str):
        super().__init__(parent, titulo, 380)

        ttk.Label(
            self.frame, text=mensaje, style="App.TLabel",
            wraplength=340, justify="center"
        ).grid(row=0, column=0, pady=(0, 20))

        ttk.Button(
            self.frame, text="Aceptar", style="Primario.TButton",
            command=self._on_cancelar
        ).grid(row=1, column=0)

        self.bind("<Return>", lambda e: self._on_cancelar())
        self.bind("<Escape>", lambda e: self._on_cancelar())


# Funciones de conveniencia

def confirmar(parent, titulo, mensaje, btn_si="Sí, borrar", btn_no="Cancelar", peligro=True) -> bool:
    return ConfirmarDialogo(parent, titulo, mensaje, btn_si, btn_no, peligro).mostrar()


def error(parent, titulo, mensaje) -> None:
    ErrorDialogo(parent, titulo, mensaje).mostrar()


def info(parent, titulo, mensaje) -> None:
    InfoDialogo(parent, titulo, mensaje).mostrar()