"""Lógica de notas: crear, obtener, editar, eliminar, promedios y estado.

Reglas:
- Alumno y materia deben existir.
- Valor: 1 a 10, acepta coma o punto, máx 2 decimales.
- Fecha: AAAA-MM-DD, no futura; año de la nota = año de la fecha.
- Tipo: Parcial, Recuperatorio, Trabajo práctico, Final.
- NOTA_APROBACION = 4 (cambiar acá si la facultad usa otra).
"""

from datetime import datetime
from academico.almacenamiento import cargar, guardar
from academico.validaciones import convertir_fecha
import academico.alumnos as mod_alumnos
import academico.materias as mod_materias


# regla de aprobación: cambiar solo acá si la facultad usa otra
NOTA_APROBACION = 4

_TIPOS_VALIDOS = ("Parcial", "Recuperatorio", "Trabajo práctico", "Final")


def _cargar_datos() -> dict:
    return cargar()["dato"]


def _guardar_datos(datos: dict) -> dict:
    return guardar(datos)


def _proximo_id(datos: dict) -> int:
    datos["ultimo_id"]["notas"] += 1
    return datos["ultimo_id"]["notas"]


def _validar_valor(valor: str | float | int) -> dict:
    """Valida y normaliza nota: 1 a 10, acepta coma/punto, máx 2 decimales."""
    if isinstance(valor, (int, float)):
        v = float(valor)
    elif isinstance(valor, str):
        # reemplaza coma por punto
        v_str = valor.replace(",", ".")
        try:
            v = float(v_str)
        except ValueError:
            return {"ok": False, "error": "valor de nota inválido: debe ser numérico (ej. 7, 7.5, 7,5)"}
    else:
        return {"ok": False, "error": "tipo de nota no soportado"}

    if not (1 <= v <= 10):
        return {"ok": False, "error": "la nota debe estar entre 1 y 10"}

    # máx 2 decimales
    if round(v, 2) != v:
        return {"ok": False, "error": "la nota no puede tener más de 2 decimales"}

    # guardamos como float simple (punto decimal)
    return {"ok": True, "dato": v}


def _validar_tipo(tipo: str) -> dict:
    limpio = tipo.strip()
    if limpio not in _TIPOS_VALIDOS:
        return {"ok": False, "error": f"tipo inválido: debe ser uno de {', '.join(_TIPOS_VALIDOS)}"}
    return {"ok": True, "dato": limpio}


def _validar_fecha_no_futura(fecha_str: str) -> dict:
    """Valida formato, no futura, normaliza a AAAA-MM-DD."""
    res = convertir_fecha(fecha_str)
    if not res["ok"]:
        return res
    fecha = res["dato"]  # AAAA-MM-DD
    hoy = datetime.now().strftime("%Y-%m-%d")
    if fecha > hoy:
        return {"ok": False, "error": "la fecha no puede ser futura"}
    return {"ok": True, "dato": fecha}


def _existe_alumno(alumno_id: int, datos: dict) -> bool:
    return any(a["id"] == alumno_id for a in datos["alumnos"])


def _existe_materia(materia_id: int, datos: dict) -> bool:
    return any(m["id"] == materia_id for m in datos["materias"])


def cargar_nota(datos_nota: dict) -> dict:
    """Crea una nota. datos_nota: id_alumno, id_materia, valor, tipo, fecha."""
    datos = _cargar_datos()

    # Alumno existe
    alumno_id = datos_nota.get("id_alumno")
    if not isinstance(alumno_id, int) or not _existe_alumno(alumno_id, datos):
        return {"ok": False, "error": "alumno inexistente"}

    # Materia existe
    materia_id = datos_nota.get("id_materia")
    if not isinstance(materia_id, int) or not _existe_materia(materia_id, datos):
        return {"ok": False, "error": "materia inexistente"}

    # Valor
    r_val = _validar_valor(datos_nota.get("valor"))
    if not r_val["ok"]:
        return r_val
    valor = r_val["dato"]

    # Tipo
    r_tipo = _validar_tipo(datos_nota.get("tipo", ""))
    if not r_tipo["ok"]:
        return r_tipo
    tipo = r_tipo["dato"]

    # Fecha
    r_fecha = _validar_fecha_no_futura(datos_nota.get("fecha", ""))
    if not r_fecha["ok"]:
        return r_fecha
    fecha = r_fecha["dato"]

    # Crear
    nuevo_id = _proximo_id(datos)
    nota = {
        "id": nuevo_id,
        "id_alumno": alumno_id,
        "id_materia": materia_id,
        "valor": valor,
        "tipo": tipo,
        "fecha": fecha,
    }
    datos["notas"].append(nota)
    res_guardar = _guardar_datos(datos)
    if not res_guardar["ok"]:
        return res_guardar
    return {"ok": True, "dato": nota}


def obtener_nota(nota_id: int) -> dict:
    """Devuelve nota por id o error si no existe."""
    datos = _cargar_datos()
    for n in datos["notas"]:
        if n["id"] == nota_id:
            return {"ok": True, "dato": n}
    return {"ok": False, "error": "nota no encontrada"}


def editar_nota(nota_id: int, campos: dict) -> dict:
    """Edita solo los campos recibidos. Revalida todo lo que se cambie."""
    datos = _cargar_datos()
    nota = None
    for n in datos["notas"]:
        if n["id"] == nota_id:
            nota = n
            break
    if not nota:
        return {"ok": False, "error": "nota no encontrada"}

    # Alumno (si se cambia)
    if "id_alumno" in campos:
        alumno_id = campos["id_alumno"]
        if not isinstance(alumno_id, int) or not _existe_alumno(alumno_id, datos):
            return {"ok": False, "error": "alumno inexistente"}
        nota["id_alumno"] = alumno_id

    # Materia (si se cambia)
    if "id_materia" in campos:
        materia_id = campos["id_materia"]
        if not isinstance(materia_id, int) or not _existe_materia(materia_id, datos):
            return {"ok": False, "error": "materia inexistente"}
        nota["id_materia"] = materia_id

    # Valor
    if "valor" in campos:
        r_val = _validar_valor(campos["valor"])
        if not r_val["ok"]:
            return r_val
        nota["valor"] = r_val["dato"]

    # Tipo
    if "tipo" in campos:
        r_tipo = _validar_tipo(campos["tipo"])
        if not r_tipo["ok"]:
            return r_tipo
        nota["tipo"] = r_tipo["dato"]

    # Fecha
    if "fecha" in campos:
        r_fecha = _validar_fecha_no_futura(campos["fecha"])
        if not r_fecha["ok"]:
            return r_fecha
        nota["fecha"] = r_fecha["dato"]

    res_guardar = _guardar_datos(datos)
    if not res_guardar["ok"]:
        return res_guardar
    return {"ok": True, "dato": nota}


def eliminar_nota(nota_id: int) -> dict:
    """Elimina una nota por id."""
    datos = _cargar_datos()
    idx = None
    for i, n in enumerate(datos["notas"]):
        if n["id"] == nota_id:
            idx = i
            break
    if idx is None:
        return {"ok": False, "error": "nota no encontrada"}

    datos["notas"].pop(idx)
    res_guardar = _guardar_datos(datos)
    if not res_guardar["ok"]:
        return res_guardar
    return {"ok": True, "dato": {"borrado": True}}


def _notas_alumno_materia(datos: dict, alumno_id: int, materia_id: int) -> list[float]:
    """Devuelve lista de valores de notas de un alumno en una materia."""
    return [
        n["valor"]
        for n in datos["notas"]
        if n["id_alumno"] == alumno_id and n["id_materia"] == materia_id
    ]


def _notas_alumno(datos: dict, alumno_id: int) -> list[float]:
    """Devuelve lista de todos los valores de notas de un alumno."""
    return [n["valor"] for n in datos["notas"] if n["id_alumno"] == alumno_id]


def _notas_materia(datos: dict, materia_id: int) -> list[float]:
    """Devuelve lista de todos los valores de notas de una materia (todos los alumnos)."""
    return [n["valor"] for n in datos["notas"] if n["id_materia"] == materia_id]


def _promediar(valores: list[float]) -> float | None:
    """Promedia y redondea a 2 decimales. None si lista vacía."""
    if not valores:
        return None
    return round(sum(valores) / len(valores), 2)


def promedio_por_materia_alumno(alumno_id: int, materia_id: int) -> dict:
    """Promedio de un alumno en una materia específica."""
    datos = _cargar_datos()
    if not _existe_alumno(alumno_id, datos):
        return {"ok": False, "error": "alumno inexistente"}
    if not _existe_materia(materia_id, datos):
        return {"ok": False, "error": "materia inexistente"}
    valores = _notas_alumno_materia(datos, alumno_id, materia_id)
    return {"ok": True, "dato": _promediar(valores)}


def promedio_general_alumno(alumno_id: int) -> dict:
    """Promedio general de un alumno (todas sus notas)."""
    datos = _cargar_datos()
    if not _existe_alumno(alumno_id, datos):
        return {"ok": False, "error": "alumno inexistente"}
    valores = _notas_alumno(datos, alumno_id)
    return {"ok": True, "dato": _promediar(valores)}


def promedio_materia(materia_id: int) -> dict:
    """Promedio de una materia (notas de todos los alumnos)."""
    datos = _cargar_datos()
    if not _existe_materia(materia_id, datos):
        return {"ok": False, "error": "materia inexistente"}
    valores = _notas_materia(datos, materia_id)
    return {"ok": True, "dato": _promediar(valores)}


def estado_materia_alumno(alumno_id: int, materia_id: int) -> dict:
    """Estado de una materia para un alumno: Sin notas | Aprobada | No aprobada."""
    datos = _cargar_datos()
    if not _existe_alumno(alumno_id, datos):
        return {"ok": False, "error": "alumno inexistente"}
    if not _existe_materia(materia_id, datos):
        return {"ok": False, "error": "materia inexistente"}
    valores = _notas_alumno_materia(datos, alumno_id, materia_id)
    if not valores:
        return {"ok": True, "dato": "Sin notas"}
    prom = _promediar(valores)
    if prom is not None and prom >= NOTA_APROBACION:
        return {"ok": True, "dato": "Aprobada"}
    return {"ok": True, "dato": "No aprobada"}