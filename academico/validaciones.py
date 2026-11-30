"""Validaciones y normalizaciones puras (sin I/O, sin UI).

Funciones compartidas por toda la lógica de negocio.
"""

import re
from datetime import datetime
from typing import Union


# mapa para quitar tildes (solo vocales acentuadas del español)
_TILDES = str.maketrans(
    "áéíóúÁÉÍÓÚ",
    "aeiouAEIOU",
)


def limpiar_texto(texto: str) -> str:
    """Quita espacios al inicio/fin y colapsa espacios internos múltiples a uno solo."""
    return re.sub(r"\s+", " ", texto.strip())


def normalizar_comparar(texto: str) -> str:
    """Minúsculas + sin tildes: para comparaciones/búsquedas insensibles a mayúsculas y tildes."""
    return limpiar_texto(texto).translate(_TILDES).lower()


def normalizar_dni(dni: str) -> str:
    """Deja solo dígitos (quita puntos, espacios, guiones)."""
    return re.sub(r"\D", "", dni)


def convertir_nota(valor: Union[str, int]) -> dict:
    """Valida y normaliza una nota.

    Acepta:
    - Entero 1 a 10
    - Strings "1" a "10"
    - "aprobado" / "desaprobado" (case-insensitive, con o sin tilde)

    Devuelve {ok: True, dato: int|str} o {ok: False, error: str}.
    """
    if isinstance(valor, int):
        if 1 <= valor <= 10:
            return {"ok": True, "dato": valor}
        return {"ok": False, "error": "la nota numérica debe estar entre 1 y 10"}

    if isinstance(valor, str):
        v = normalizar_comparar(valor)
        if v in ("aprobado", "desaprobado"):
            return {"ok": True, "dato": v.capitalize()}
        # intenta como número
        if v.isdigit():
            n = int(v)
            if 1 <= n <= 10:
                return {"ok": True, "dato": n}
        return {"ok": False, "error": 'nota inválida: debe ser 1-10, "aprobado" o "desaprobado"'}

    return {"ok": False, "error": "tipo de nota no soportado"}


def convertir_fecha(fecha: str) -> dict:
    """Valida y normaliza fecha a AAAA-MM-DD.

    Acepta formatos: AAAA-MM-DD, DD/MM/AAAA, DD-MM-AAAA.
    Devuelve {ok: True, dato: "AAAA-MM-DD"} o {ok: False, error: str}.
    """
    f = limpiar_texto(fecha)
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            dt = datetime.strptime(f, fmt)
            return {"ok": True, "dato": dt.strftime("%Y-%m-%d")}
        except ValueError:
            continue
    return {"ok": False, "error": "formato de fecha inválido (usá AAAA-MM-DD, DD/MM/AAAA o DD-MM-AAAA)"}