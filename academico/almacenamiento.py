"""Persistencia en JSON: única capa que toca disco.

- Carga al iniciar; si no existe, crea estructura vacía.
- Guarda con escritura atómica (archivo temporal + os.replace).
- Si el JSON está corrupto: renombra a backup con timestamp, crea vacío y avisa.
"""

import json
import os
from datetime import datetime
from pathlib import Path

# ruta del archivo de datos (dentro de datos/, no se sube a git)
_RUTA_DATOS = Path(__file__).resolve().parents[1] / "datos" / "academico.json"


def _estructura_vacia() -> dict:
    """Estructura base del JSON: version, contadores de id y tres listas."""
    return {
        "version": 1,
        "ultimo_id": {"alumnos": 0, "materias": 0, "notas": 0},
        "alumnos": [],
        "materias": [],
        "notas": [],
    }


def _ruta_backup_corrupto() -> Path:
    """Genera nombre de backup con timestamp: academico.corrupto-AAAAMMDD-HHMMSS.json"""
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    return _RUTA_DATOS.with_name(f"academico.corrupto-{timestamp}.json")


def cargar() -> dict:
    """Carga el JSON. Devuelve {ok: True, dato: dict, aviso?: str} o {ok: False, error: str}."""
    # si no existe el archivo, creamos estructura vacía y guardamos
    if not _RUTA_DATOS.exists():
        _guardar_atomico(_estructura_vacia())
        return {"ok": True, "dato": _estructura_vacia()}

    # intentamos leer y parsear
    try:
        contenido = _RUTA_DATOS.read_text(encoding="utf-8")
        datos = json.loads(contenido)
        # validación mínima de estructura esperada
        if not all(k in datos for k in ("version", "ultimo_id", "alumnos", "materias", "notas")):
            raise ValueError("estructura incompleta")
        return {"ok": True, "dato": datos}
    except (json.JSONDecodeError, ValueError, OSError) as e:
        # archivo corrupto: renombramos a backup y creamos uno vacío
        try:
            backup = _ruta_backup_corrupto()
            _RUTA_DATOS.rename(backup)
        except OSError:
            pass  # si no se puede renombrar, seguimos igual
        _guardar_atomico(_estructura_vacia())
        return {
            "ok": True,
            "dato": _estructura_vacia(),
            "aviso": "el archivo de datos estaba corrupto; se creó uno vacío y el original se guardó como backup",
        }


def guardar(datos: dict) -> dict:
    """Guarda el dict completo en disco con escritura atómica.

    Devuelve {ok: True} o {ok: False, error: str}.
    """
    return _guardar_atomico(datos)


def _guardar_atomico(datos: dict) -> dict:
    """Escribe a archivo temporal y reemplaza atómicamente con os.replace."""
    tmp = _RUTA_DATOS.with_suffix(".tmp")
    try:
        # ensure_ascii=False para guardar acentos y ñ como caracteres reales
        tmp.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, _RUTA_DATOS)
        return {"ok": True}
    except OSError as e:
        # limpiamos temporal si quedó
        try:
            tmp.unlink(missing_ok=True)
        except OSError:
            pass
        return {"ok": False, "error": f"no se pudo guardar: {e}"}