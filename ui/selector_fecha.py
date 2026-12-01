"""Widget SelectorFecha: campo de fecha con calendario emergente.

Usa solo Tkinter y calendar (biblioteca estándar). Nombres de meses/días en español.
"""

import calendar
import tkinter as tk
from datetime import datetime, date
from typing import Optional


# Nombres propios en español (no dependen del locale del sistema)
MESES_ES = [
    "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
    "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"
]

DIAS_SEMANA_ES = ["L", "M", "M", "J", "V", "S", "D"]  # Lunes a Domingo


class SelectorFecha(tk.Frame):
    """Campo de fecha DD/MM/AAAA con botón que abre calendario emergente.

    Args:
        parent: widget padre.
        maximo_hoy: si True, deshabilita días futuros (para carga de notas).
        fecha_inicial: string "AAAA-MM-DD" o "DD/MM/AAAA"; por defecto hoy.
        permitir_vacio: si True, arranca vacío (None) y el vacío es válido.
    """

    def __init__(
        self,
        parent: tk.Widget,
        maximo_hoy: bool = False,
        fecha_inicial: Optional[str] = None,
        permitir_vacio: bool = False,
        **kwargs
    ):
        super().__init__(parent, **kwargs)

        self.maximo_hoy = maximo_hoy
        self.permitir_vacio = permitir_vacio
        self._fecha_seleccionada: Optional[date] = None
        self._popup: Optional[tk.Toplevel] = None
        self._after_id: Optional[str] = None

        # Contenedor del entry + botones
        self.frame_entry = tk.Frame(self)
        self.frame_entry.pack(side="left")

        # Campo de texto
        self.entry = tk.Entry(self.frame_entry, width=12, justify="center", font=("Segoe UI", 10))
        self.entry.pack(side="left", padx=(0, 2))
        self.entry.bind("<KeyRelease>", self._on_key_release)
        self.entry.bind("<FocusOut>", self._on_focus_out)

        # Botón borrar (solo si permitir_vacio)
        self.btn_borrar = None
        if self.permitir_vacio:
            self.btn_borrar = tk.Button(
                self.frame_entry, text="✕", width=2, command=self._borrar_fecha,
                font=("Segoe UI", 9), cursor="hand2", relief="flat", fg="#666666"
            )
            self.btn_borrar.pack(side="left", padx=(0, 2))

        # Botón calendario
        self.btn_cal = tk.Button(
            self.frame_entry, text="📅", width=3, command=self._abrir_calendario,
            font=("Segoe UI", 10), cursor="hand2"
        )
        self.btn_cal.pack(side="left")

        # Colores para validación visual
        self._color_normal = self.entry.cget("bg")
        self._color_error = "#ffcccc"

        # Establecer fecha inicial
        if fecha_inicial:
            self.establecer(fecha_inicial)
        elif not self.permitir_vacio:
            self._fecha_seleccionada = date.today()
            self._actualizar_entry()
        # Si permitir_vacio y sin fecha_inicial: arranca vacío (None)

    # --- API pública ---

    def obtener(self) -> Optional[str]:
        """Devuelve la fecha en formato AAAA-MM-DD, o None si está vacío/inválida."""
        if self._fecha_seleccionada is None:
            return None
        return self._fecha_seleccionada.strftime("%Y-%m-%d")

    def establecer(self, fecha: str) -> bool:
        """
        Establece la fecha desde string "AAAA-MM-DD" o "DD/MM/AAAA".
        Si fecha es string vacío y permitir_vacio=True, limpia la fecha.
        Devuelve True si ok, False si formato inválido.
        """
        fecha = fecha.strip()
        if not fecha:
            if self.permitir_vacio:
                self._fecha_seleccionada = None
                self._actualizar_entry()
                return True
            return False

        for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
            try:
                dt = datetime.strptime(fecha, fmt).date()
                self._fecha_seleccionada = dt
                self._actualizar_entry()
                self._marcar_valido(True)
                return True
            except ValueError:
                continue
        # Formato inválido
        self._fecha_seleccionada = None
        self.entry.delete(0, tk.END)
        self.entry.insert(0, fecha)
        self._marcar_valido(False)
        return False

    def _borrar_fecha(self) -> None:
        """Limpia la fecha (vuelve a vacío). Solo si permitir_vacio."""
        if self.permitir_vacio:
            self._fecha_seleccionada = None
            self._actualizar_entry()

    # --- Internos ---

    def _actualizar_entry(self) -> None:
        """Escribe la fecha en el entry en formato DD/MM/AAAA, o deja vacío."""
        self.entry.delete(0, tk.END)
        if self._fecha_seleccionada:
            self.entry.insert(0, self._fecha_seleccionada.strftime("%d/%m/%Y"))
        # Si es None y permitir_vacio: queda vacío (no marca error)
        self._marcar_valido(True)

    def _marcar_valido(self, valido: bool) -> None:
        """Cambia color de fondo del entry según validez."""
        # Si permitir_vacio y está vacío, siempre es válido (no rojo)
        if self.permitir_vacio and self._fecha_seleccionada is None:
            self.entry.configure(bg=self._color_normal)
        else:
            self.entry.configure(bg=self._color_normal if valido else self._color_error)

    def _on_key_release(self, event: tk.Event) -> None:
        """Valida al escribir: si tiene 10 chars intenta parsear."""
        texto = self.entry.get()
        if len(texto) == 10 and texto[2] == "/" and texto[5] == "/":
            self.establecer(texto)

    def _on_focus_out(self, event: tk.Event) -> None:
        """Al salir del campo, revalida lo escrito."""
        texto = self.entry.get().strip()
        if texto:
            self.establecer(texto)
        else:
            if self.permitir_vacio:
                self._fecha_seleccionada = None
                self._marcar_valido(True)
            else:
                # Si no permite vacío, mantener la fecha actual (no borrar)
                pass

    def _abrir_calendario(self) -> None:
        """Abre el Toplevel con la grilla del mes."""
        if self._popup and self._popup.winfo_exists():
            return

        self._popup = tk.Toplevel(self)
        self._popup.title("")
        self._popup.resizable(False, False)
        self._popup.transient(self.winfo_toplevel())
        self._popup.grab_set()

        # Posicionar debajo del botón
        x = self.btn_cal.winfo_rootx()
        y = self.btn_cal.winfo_rooty() + self.btn_cal.winfo_height()
        self._popup.geometry(f"+{x}+{y}")

        # Mes/año base para navegar
        base = self._fecha_seleccionada or date.today()
        self._mes_actual = base.month
        self._anio_actual = base.year

        self._construir_calendario()
        self._popup.bind("<Escape>", lambda e: self._cerrar_popup())

    def _construir_calendario(self) -> None:
        """Construye la grilla del mes actual en el popup."""
        for w in self._popup.winfo_children():
            w.destroy()

        # Cabecera: mes anterior, nombre mes/año, mes siguiente, botón "Sin fecha"
        header = tk.Frame(self._popup)
        header.pack(padx=8, pady=6)

        tk.Button(
            header, text="◀", width=3, command=self._mes_anterior,
            font=("Segoe UI", 9), cursor="hand2"
        ).pack(side="left")

        lbl_mes = tk.Label(
            header, text=f"{MESES_ES[self._mes_actual - 1]} {self._anio_actual}",
            font=("Segoe UI", 10, "bold"), width=18
        )
        lbl_mes.pack(side="left", padx=8)

        tk.Button(
            header, text="▶", width=3, command=self._mes_siguiente,
            font=("Segoe UI", 9), cursor="hand2"
        ).pack(side="left")

        # Botón "Sin fecha" (solo si permitir_vacio)
        if self.permitir_vacio:
            tk.Button(
                header, text="Sin fecha", width=8, command=self._seleccionar_vacio_popup,
                font=("Segoe UI", 9), cursor="hand2"
            ).pack(side="left", padx=(8, 0))

        # Días de la semana
        dias_frame = tk.Frame(self._popup)
        dias_frame.pack(padx=8)
        for i, d in enumerate(DIAS_SEMANA_ES):
            tk.Label(dias_frame, text=d, width=3, font=("Segoe UI", 9, "bold"))\
                .grid(row=0, column=i, padx=1, pady=1)

        # Grilla de días (calendar.monthcalendar usa lunes=0)
        cal = calendar.Calendar(firstweekday=0)  # lunes
        semanas = cal.monthdayscalendar(self._anio_actual, self._mes_actual)
        hoy = date.today()

        grid_frame = tk.Frame(self._popup)
        grid_frame.pack(padx=8, pady=(0, 8))

        for fila, semana in enumerate(semanas):
            for col, dia in enumerate(semana):
                if dia == 0:
                    # Día de otro mes: celda vacía
                    tk.Label(grid_frame, text="", width=3).grid(row=fila, column=col, padx=1, pady=1)
                    continue

                fecha = date(self._anio_actual, self._mes_actual, dia)
                es_hoy = (fecha == hoy)
                es_seleccionado = (fecha == self._fecha_seleccionada)
                es_futuro = (fecha > hoy)

                # Estilo
                if es_seleccionado:
                    bg, fg = "#0078d7", "white"
                elif es_hoy:
                    bg, fg = "#cce8ff", "black"
                elif self.maximo_hoy and es_futuro:
                    bg, fg = "#f0f0f0", "#999999"
                else:
                    bg, fg = "white", "black"

                btn = tk.Button(
                    grid_frame, text=str(dia), width=3,
                    font=("Segoe UI", 9), bg=bg, fg=fg,
                    relief="flat", cursor="hand2" if not (self.maximo_hoy and es_futuro) else "arrow",
                    command=lambda f=fecha: self._seleccionar_dia(f)
                )
                if self.maximo_hoy and es_futuro:
                    btn.configure(state="disabled")
                btn.grid(row=fila, column=col, padx=1, pady=1)

    def _seleccionar_vacio_popup(self) -> None:
        """Selecciona 'sin fecha' desde el popup."""
        if self.permitir_vacio:
            self._fecha_seleccionada = None
            self._actualizar_entry()
            self._cerrar_popup()

    def _mes_anterior(self) -> None:
        self._mes_actual -= 1
        if self._mes_actual == 0:
            self._mes_actual = 12
            self._anio_actual -= 1
        self._construir_calendario()

    def _mes_siguiente(self) -> None:
        self._mes_actual += 1
        if self._mes_actual == 13:
            self._mes_actual = 1
            self._anio_actual += 1
        self._construir_calendario()

    def _seleccionar_dia(self, fecha: date) -> None:
        self._fecha_seleccionada = fecha
        self._actualizar_entry()
        self._cerrar_popup()

    def _cerrar_popup(self) -> None:
        if self._popup and self._popup.winfo_exists():
            self._popup.grab_release()
            self._popup.destroy()
        self._popup = None

    def destroy(self) -> None:
        """Cancela after pendiente al destruir el widget."""
        if self._after_id:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
        super().destroy()