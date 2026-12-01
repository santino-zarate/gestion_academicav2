"""Manejo centralizado de errores: muestra cartel y guarda en log."""

import traceback
import sys
from datetime import datetime
from pathlib import Path
from ui.dialogos import error


# Archivo de log en la carpeta del proyecto
LOG_FILE = Path(__file__).resolve().parents[1] / "errores.log"


def _escribir_log(mensaje: str) -> None:
    """Agrega una línea al archivo de log con timestamp."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    linea = f"[{timestamp}] {mensaje}\n"
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(linea)
    except OSError:
        pass  # Si no se puede escribir, al menos mostramos el cartel


def manejar_error(parent: any, titulo: str, exc: Exception, contexto: str = "") -> None:
    """
    Muestra cartel de error al usuario y guarda detalle técnico en log.

    Args:
        parent: ventana padre para el diálogo
        titulo: título del cartel
        exc: la excepción capturada
        contexto: descripción breve de dónde ocurrió (ej. "al cambiar a Alumnos")
    """
    # Mensaje técnico para el log
    tb = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))
    log_msg = f"{contexto}: {type(exc).__name__}: {exc}\n{tb}"
    _escribir_log(log_msg)

    # Mensaje amable para el usuario
    msg_usuario = (
        f"Ocurrió un error inesperado{f' {contexto}' if contexto else ''}.\n\n"
        f"Detalle: {type(exc).__name__}: {exc}\n\n"
        f"El error técnico se guardó en errores.log"
    )
    error(parent, titulo, msg_usuario)


def wrap_callback(parent: any, contexto: str):
    """
    Decorador para envolver callbacks del menú y atrapar errores.

    Uso:
        btn = ttk.Button(..., command=wrap_callback(self, "al cambiar a Alumnos")(self.cambiar_seccion))

    O en lambda:
        command=lambda k=key: wrap_callback(self, f"al cambiar a {k}")(lambda: self.cambiar_seccion(k))()
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                manejar_error(parent, "Error", e, contexto)
        return wrapper
    return decorator


# Hook global para excepciones no capturadas en hilos principales
def instalar_hook_global(app: any) -> None:
    """Instala sys.excepthook para atrapar errores que escapan a los callbacks."""
    def excepthook(exc_type, exc_value, exc_tb):
        tb = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
        _escribir_log(f"EXCEPCIÓN NO CAPTURADA:\n{tb}")
        # Mostrar cartel si la app ya tiene ventana
        try:
            error(app, "Error crítico",
                  f"Error no controlado: {exc_type.__name__}: {exc_value}\n\n"
                  f"Se guardó en errores.log")
        except Exception:
            pass
        # No llamar al hook original para no romper Tkinter
    sys.excepthook = excepthook