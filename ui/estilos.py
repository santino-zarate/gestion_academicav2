"""Estilos centrales: colores, fuentes y estilos ttk para toda la UI.

Usa tema 'clam' como base para consistencia cross-platform.
"""

import tkinter as tk
from tkinter import ttk


# Paleta institucional
COLOR_PRIMARIO = "#1F4E79"      # azul institucional
COLOR_PRIMARIO_HOVER = "#2A6BA6"
COLOR_FONDO = "#F4F6F8"         # gris muy claro
COLOR_FONDO_PANEL = "#FFFFFF"   # blanco para paneles
COLOR_BORDE = "#D0D5DD"
COLOR_TEXTO = "#1D2939"
COLOR_TEXTO_SECUNDARIO = "#667085"
COLOR_EXITO = "#107C10"         # verde guardar
COLOR_EXITO_HOVER = "#1A9C1A"
COLOR_PELIGRO = "#D13438"       # rojo eliminar
COLOR_PELIGRO_HOVER = "#E84A4E"
COLOR_DESHABILITADO = "#F3F4F6"
COLOR_TEXTO_DESHABILITADO = "#9AA4B2"
COLOR_SELECCION = "#0078D7"
COLOR_SELECCION_TEXTO = "#FFFFFF"
COLOR_FILA_ALT = "#F8FAFC"      # fila alterna
COLOR_HOVER_FILA = "#EBF5FF"
COLOR_MIGAS = "#1F4E79"
COLOR_MIGAS_HOVER = "#2A6BA6"
COLOR_BARRA_ESTADO = "#E4E7EC"
COLOR_ERROR_BG = "#FEF3F3"
COLOR_ERROR_BORDE = "#F5B7B7"
COLOR_ERROR_TEXTO = "#B42318"


# Fuentes
FUENTE_DEFAULT = ("Segoe UI", 10)
FUENTE_TITULO = ("Segoe UI", 14, "bold")
FUENTE_SUBTITULO = ("Segoe UI", 11, "bold")
FUENTE_MIGAS = ("Segoe UI", 9)
FUENTE_BOTON = ("Segoe UI", 10)
FUENTE_TABLA_HEAD = ("Segoe UI", 10, "bold")
FUENTE_TABLA_CELL = ("Segoe UI", 10)


def aplicar_estilos(root: tk.Tk) -> None:
    """Configura el tema 'clam' y define todos los estilos ttk."""
    style = ttk.Style(root)
    style.theme_use("clam")

    # Configuración general
    root.option_add("*Font", FUENTE_DEFAULT)
    root.configure(bg=COLOR_FONDO)

    # --- Frames ---
    style.configure("App.TFrame", background=COLOR_FONDO)
    style.configure("Panel.TFrame", background=COLOR_FONDO_PANEL)
    style.configure("BarraSuperior.TFrame", background=COLOR_PRIMARIO)
    style.configure("MenuLateral.TFrame", background=COLOR_FONDO_PANEL)
    style.configure("BarraEstado.TFrame", background=COLOR_BARRA_ESTADO)

    # --- Labels ---
    style.configure("App.TLabel", background=COLOR_FONDO, foreground=COLOR_TEXTO, font=FUENTE_DEFAULT)
    style.configure("Titulo.TLabel", background=COLOR_FONDO_PANEL, foreground=COLOR_TEXTO, font=FUENTE_TITULO)
    style.configure("Subtitulo.TLabel", background=COLOR_FONDO_PANEL, foreground=COLOR_TEXTO, font=FUENTE_SUBTITULO)
    style.configure("TituloBarra.TLabel", background=COLOR_PRIMARIO, foreground="white", font=("Segoe UI", 12, "bold"))
    style.configure("UsuarioBarra.TLabel", background=COLOR_PRIMARIO, foreground="white", font=FUENTE_DEFAULT)
    style.configure("Migajas.TLabel", background=COLOR_FONDO_PANEL, foreground=COLOR_MIGAS, font=FUENTE_MIGAS)
    style.configure("Estado.TLabel", background=COLOR_BARRA_ESTADO, foreground=COLOR_TEXTO_SECUNDARIO, font=FUENTE_DEFAULT)
    style.configure("Error.TLabel", background=COLOR_ERROR_BG, foreground=COLOR_ERROR_TEXTO, font=FUENTE_DEFAULT)

    # Migajas hover (se maneja con bind en el widget)
    style.map("Migajas.TLabel", foreground=[("active", COLOR_MIGAS_HOVER)])

    # --- Botones ---
    style.configure("Primario.TButton",
                    font=FUENTE_BOTON, padding=(12, 6),
                    background=COLOR_PRIMARIO, foreground="white",
                    borderwidth=0, focusthickness=0)
    style.map("Primario.TButton",
              background=[("active", COLOR_PRIMARIO_HOVER), ("disabled", COLOR_DESHABILITADO)],
              foreground=[("disabled", COLOR_TEXTO_DESHABILITADO)])

    style.configure("Secundario.TButton",
                    font=FUENTE_BOTON, padding=(12, 6),
                    background=COLOR_FONDO_PANEL, foreground=COLOR_TEXTO,
                    borderwidth=1, relief="solid")
    style.map("Secundario.TButton",
              background=[("active", COLOR_FONDO), ("disabled", COLOR_DESHABILITADO)],
              foreground=[("disabled", COLOR_TEXTO_DESHABILITADO)],
              bordercolor=[("active", COLOR_BORDE)])

    style.configure("Peligro.TButton",
                    font=FUENTE_BOTON, padding=(12, 6),
                    background=COLOR_PELIGRO, foreground="white",
                    borderwidth=0, focusthickness=0)
    style.map("Peligro.TButton",
              background=[("active", COLOR_PELIGRO_HOVER), ("disabled", COLOR_DESHABILITADO)],
              foreground=[("disabled", COLOR_TEXTO_DESHABILITADO)])

    style.configure("Link.TButton",
                    font=FUENTE_MIGAS, padding=(0, 0),
                    background=COLOR_FONDO_PANEL, foreground=COLOR_MIGAS,
                    borderwidth=0)
    style.map("Link.TButton",
              foreground=[("active", COLOR_MIGAS_HOVER), ("disabled", COLOR_TEXTO_DESHABILITADO)])

    # --- Entry ---
    style.configure("App.TEntry", font=FUENTE_DEFAULT, padding=4, fieldbackground="white")
    style.map("App.TEntry", fieldbackground=[("disabled", COLOR_DESHABILITADO)])

    # --- Combobox ---
    style.configure("App.TCombobox", font=FUENTE_DEFAULT, padding=4)
    style.map("App.TCombobox", fieldbackground=[("readonly", "white"), ("disabled", COLOR_DESHABILITADO)])

    # --- Notebook (pestañas) ---
    style.configure("App.TNotebook", background=COLOR_FONDO, borderwidth=0)
    style.configure("App.TNotebook.Tab", font=FUENTE_DEFAULT, padding=(16, 8),
                    background=COLOR_FONDO_PANEL, foreground=COLOR_TEXTO)
    style.map("App.TNotebook.Tab",
              background=[("selected", COLOR_FONDO), ("active", COLOR_FONDO)],
              foreground=[("selected", COLOR_PRIMARIO)])

    # --- Treeview (tablas) ---
    style.configure("App.Treeview",
                    font=FUENTE_TABLA_CELL, rowheight=28,
                    background=COLOR_FONDO_PANEL, fieldbackground=COLOR_FONDO_PANEL,
                    foreground=COLOR_TEXTO, borderwidth=0)
    style.configure("App.Treeview.Heading",
                    font=FUENTE_TABLA_HEAD, padding=(8, 6),
                    background=COLOR_PRIMARIO, foreground="white",
                    borderwidth=0, relief="flat")
    style.map("App.Treeview.Heading",
              background=[("active", COLOR_PRIMARIO_HOVER)])
    style.map("App.Treeview",
              background=[("selected", COLOR_SELECCION)],
              foreground=[("selected", COLOR_SELECCION_TEXTO)])

    # Tags para filas alternadas y hover (se aplican en TablaOrdenable)
    # No se definen aquí porque requieren tag_configure en el widget específico

    # --- Separator ---
    style.configure("App.TSeparator", background=COLOR_BORDE)

    # --- Labelframe ---
    style.configure("App.TLabelframe", background=COLOR_FONDO_PANEL, borderwidth=1, relief="solid")
    style.configure("App.TLabelframe.Label", background=COLOR_FONDO_PANEL, foreground=COLOR_TEXTO, font=FUENTE_SUBTITULO)


def centrar_ventana(ventana: tk.Tk, ancho: int, alto: int) -> None:
    """Centra la ventana en la pantalla."""
    ventana.update_idletasks()
    x = (ventana.winfo_screenwidth() // 2) - (ancho // 2)
    y = (ventana.winfo_screenheight() // 2) - (alto // 2)
    ventana.geometry(f"{ancho}x{alto}+{x}+{y}")


def configurar_ventana_base(ventana: tk.Tk, titulo: str, ancho_min: int = 1000, alto_min: int = 650) -> None:
    """Configuración común para todas las ventanas."""
    ventana.title(titulo)
    ventana.minsize(ancho_min, alto_min)
    ventana.configure(bg=COLOR_FONDO)
    centrar_ventana(ventana, ancho_min, alto_min)
    aplicar_estilos(ventana)