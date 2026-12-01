"""Componente TablaOrdenable: ttk.Treeview con filas alternadas, orden por columna y selección."""

import tkinter as tk
from tkinter import ttk
from typing import Callable, Optional, List, Dict, Any
from ui.estilos import COLOR_FILA_ALT, COLOR_HOVER_FILA, COLOR_SELECCION, COLOR_SELECCION_TEXTO


class TablaOrdenable(ttk.Frame):
    """Treeview reutilizable con:
    - Columnas definidas por lista de dicts: [{'id': 'col1', 'texto': 'Columna 1', 'ancho': 120, 'ancla': 'w'}, ...]
    - Filas alternadas (par/impar)
    - Orden al hacer click en encabezado (toggle asc/desc)
    - Callback opcional al seleccionar fila
    - Métodos: cargar_datos(datos), obtener_seleccion(), limpiar()
    """

    def __init__(
        self,
        parent: tk.Widget,
        columnas: List[Dict[str, Any]],
        on_seleccion: Optional[Callable[[Dict[str, Any]], None]] = None,
        **kwargs
    ):
        super().__init__(parent, **kwargs)

        self.columnas_def = columnas
        self.on_seleccion = on_seleccion
        self._datos_originales: List[Dict[str, Any]] = []
        self._orden_col: Optional[str] = None
        self._orden_desc = False
        self._hover_item = ""

        # Treeview + scrollbars
        self.tree = ttk.Treeview(
            self,
            columns=[c["id"] for c in columnas],
            show="headings",
            style="App.Treeview",
            selectmode="browse"
        )

        vsb = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(self, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Configurar columnas y encabezados
        for col in columnas:
            cid = col["id"]
            ancho = col.get("ancho", 120)
            ancla = col.get("ancla", "w")
            self.tree.column(cid, width=ancho, anchor=ancla, minwidth=60, stretch=True)
            self.tree.heading(
                cid,
                text=col["texto"],
                command=lambda c=cid: self._ordenar_por_columna(c)
            )

        # Tags para filas alternadas
        self.tree.tag_configure("fila_par", background="white")
        self.tree.tag_configure("fila_impar", background=COLOR_FILA_ALT)
        self.tree.tag_configure("hover", background=COLOR_HOVER_FILA)

        # Bindings
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.bind("<Motion>", self._on_motion)
        self.tree.bind("<Leave>", self._on_leave)

    def _ordenar_por_columna(self, col_id: str) -> None:
        """Alterna orden asc/desc al click en encabezado."""
        if self._orden_col == col_id:
            self._orden_desc = not self._orden_desc
        else:
            self._orden_col = col_id
            self._orden_desc = False
        self._aplicar_orden()

    def _aplicar_orden(self) -> None:
        """Ordena self._datos_originales y recarga la vista."""
        if not self._orden_col:
            return

        def clave(item):
            val = item.get(self._orden_col)
            # Intentar convertir a número para orden numérico
            if isinstance(val, (int, float)):
                return val
            if isinstance(val, str):
                # Fechas ISO se ordenan bien como string
                try:
                    return float(val)
                except ValueError:
                    return val.lower()
            return val

        self._datos_originales.sort(key=clave, reverse=self._orden_desc)
        self._recargar_vista()

    def _recargar_vista(self) -> None:
        """Vuelve a pintar el treeview con los datos ordenados."""
        self.tree.delete(*self.tree.get_children())
        for idx, fila in enumerate(self._datos_originales):
            tag = "fila_par" if idx % 2 == 0 else "fila_impar"
            valores = [fila.get(c["id"], "") for c in self.columnas_def]
            self.tree.insert("", "end", iid=str(idx), values=valores, tags=(tag,))

    def _on_select(self, event: tk.Event) -> None:
        sel = self.tree.selection()
        if sel and self.on_seleccion:
            idx = int(sel[0])
            if 0 <= idx < len(self._datos_originales):
                self.on_seleccion(self._datos_originales[idx])

    def _on_motion(self, event: tk.Event) -> None:
        item = self.tree.identify_row(event.y)
        if item != self._hover_item:
            if self._hover_item:
                self.tree.item(self._hover_item, tags=self._tags_sin_hover(self._hover_item))
            if item:
                tags = list(self.tree.item(item, "tags"))
                if "hover" not in tags:
                    tags.append("hover")
                self.tree.item(item, tags=tuple(tags))
            self._hover_item = item

    def _on_leave(self, event: tk.Event) -> None:
        if self._hover_item:
            self.tree.item(self._hover_item, tags=self._tags_sin_hover(self._hover_item))
            self._hover_item = ""

    def _tags_sin_hover(self, item: str) -> tuple:
        tags = list(self.tree.item(item, "tags"))
        if "hover" in tags:
            tags.remove("hover")
        return tuple(tags)

    # --- API pública ---

    def cargar_datos(self, datos: List[Dict[str, Any]]) -> None:
        """Carga lista de dicts (cada dict tiene claves = ids de columnas)."""
        self._datos_originales = datos
        self._orden_col = None
        self._orden_desc = False
        self._recargar_vista()

    def obtener_seleccion(self) -> Optional[Dict[str, Any]]:
        """Devuelve el dict completo de la fila seleccionada o None."""
        sel = self.tree.selection()
        if not sel:
            return None
        idx = int(sel[0])
        if 0 <= idx < len(self._datos_originales):
            return self._datos_originales[idx]
        return None

    def limpiar(self) -> None:
        self.tree.delete(*self.tree.get_children())
        self._datos_originales = []