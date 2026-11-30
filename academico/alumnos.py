"""Lógica de alumnos: crear, obtener, listar, editar, eliminar.

Reglas:
- DNI: solo dígitos, 7 u 8, único (normalizado).
- Nombre y apellido: limpio, mayúscula inicial cada palabra.
- Email opcional: formato simple.
- Año ingreso opcional: 1950 a año actual.
- Eliminar: si tiene notas y confirmar=False, no borra y avisa cuántas notas.
"""

from datetime import datetime
from academico.almacenamiento import cargar, guardar
from academico.validaciones import (
    limpiar_texto,
    normalizar_comparar,
    normalizar_dni,
)


def _cargar_datos() -> dict:
    res = cargar()
    return res["dato"]


def _guardar_datos(datos: dict) -> dict:
    return guardar(datos)


def _proximo_id(datos: dict) -> int:
    datos["ultimo_id"]["alumnos"] += 1
    return datos["ultimo_id"]["alumnos"]


def _dni_existe(datos: dict, dni_norm: str, excluir_id: int | None = None) -> bool:
    for a in datos["alumnos"]:
        if a["id"] != excluir_id and a["dni"] == dni_norm:
            return True
    return False


def _validar_nombre_apellido(valor: str, campo: str) -> dict:
    limpio = limpiar_texto(valor)
    if not limpio:
        return {"ok": False, "error": f"{campo} no puede estar vacío"}
    # mayúscula inicial en cada palabra
    return {"ok": True, "dato": " ".join(p.capitalize() for p in limpio.split())}


def _validar_email(email: str) -> dict:
    limpio = limpiar_texto(email)
    if not limpio:
        return {"ok": True, "dato": ""}
    if "@" not in limpio or "." not in limpio.split("@")[-1]:
        return {"ok": False, "error": "email inválido"}
    return {"ok": True, "dato": limpio.lower()}


def _validar_anio_ingreso(anio: str | int | None) -> dict:
    if anio is None or anio == "":
        return {"ok": True, "dato": None}
    try:
        n = int(anio)
    except (ValueError, TypeError):
        return {"ok": False, "error": "año de ingreso debe ser numérico"}
    actual = datetime.now().year
    if not (1950 <= n <= actual):
        return {"ok": False, "error": f"año de ingreso debe estar entre 1950 y {actual}"}
    return {"ok": True, "dato": n}


def crear(datos_alumno: dict) -> dict:
    """Crea un alumno. datos_alumno: dni, nombre, apellido, email?, anio_ingreso?"""
    datos = _cargar_datos()

    # DNI
    dni_raw = datos_alumno.get("dni", "")
    dni_norm = normalizar_dni(dni_raw)
    if len(dni_norm) not in (7, 8):
        return {"ok": False, "error": "DNI debe tener 7 u 8 dígitos"}
    if _dni_existe(datos, dni_norm):
        return {"ok": False, "error": "ya existe un alumno con ese DNI"}

    # Nombre
    r_nom = _validar_nombre_apellido(datos_alumno.get("nombre", ""), "nombre")
    if not r_nom["ok"]:
        return r_nom
    nombre = r_nom["dato"]

    # Apellido
    r_ape = _validar_nombre_apellido(datos_alumno.get("apellido", ""), "apellido")
    if not r_ape["ok"]:
        return r_ape
    apellido = r_ape["dato"]

    # Email
    r_email = _validar_email(datos_alumno.get("email", ""))
    if not r_email["ok"]:
        return r_email
    email = r_email["dato"]

    # Año ingreso
    r_anio = _validar_anio_ingreso(datos_alumno.get("anio_ingreso"))
    if not r_anio["ok"]:
        return r_anio
    anio_ingreso = r_anio["dato"]

    # Crear
    nuevo_id = _proximo_id(datos)
    alumno = {
        "id": nuevo_id,
        "dni": dni_norm,
        "nombre": nombre,
        "apellido": apellido,
        "email": email,
        "anio_ingreso": anio_ingreso,
    }
    datos["alumnos"].append(alumno)
    res_guardar = _guardar_datos(datos)
    if not res_guardar["ok"]:
        return res_guardar
    return {"ok": True, "dato": alumno}


def obtener(alumno_id: int) -> dict:
    """Devuelve alumno por id o error si no existe."""
    datos = _cargar_datos()
    for a in datos["alumnos"]:
        if a["id"] == alumno_id:
            return {"ok": True, "dato": a}
    return {"ok": False, "error": "alumno no encontrado"}


def listar() -> dict:
    """Devuelve lista de todos los alumnos."""
    datos = _cargar_datos()
    return {"ok": True, "dato": list(datos["alumnos"])}


def editar(alumno_id: int, campos: dict) -> dict:
    """Edita solo los campos recibidos. Valida unicidad de DNI si se cambia."""
    datos = _cargar_datos()
    alumno = None
    for a in datos["alumnos"]:
        if a["id"] == alumno_id:
            alumno = a
            break
    if not alumno:
        return {"ok": False, "error": "alumno no encontrado"}

    # DNI
    if "dni" in campos:
        dni_norm = normalizar_dni(campos["dni"])
        if len(dni_norm) not in (7, 8):
            return {"ok": False, "error": "DNI debe tener 7 u 8 dígitos"}
        if _dni_existe(datos, dni_norm, excluir_id=alumno_id):
            return {"ok": False, "error": "ya existe un alumno con ese DNI"}
        alumno["dni"] = dni_norm

    # Nombre
    if "nombre" in campos:
        r_nom = _validar_nombre_apellido(campos["nombre"], "nombre")
        if not r_nom["ok"]:
            return r_nom
        alumno["nombre"] = r_nom["dato"]

    # Apellido
    if "apellido" in campos:
        r_ape = _validar_nombre_apellido(campos["apellido"], "apellido")
        if not r_ape["ok"]:
            return r_ape
        alumno["apellido"] = r_ape["dato"]

    # Email
    if "email" in campos:
        r_email = _validar_email(campos["email"])
        if not r_email["ok"]:
            return r_email
        alumno["email"] = r_email["dato"]

    # Año ingreso
    if "anio_ingreso" in campos:
        r_anio = _validar_anio_ingreso(campos["anio_ingreso"])
        if not r_anio["ok"]:
            return r_anio
        alumno["anio_ingreso"] = r_anio["dato"]

    res_guardar = _guardar_datos(datos)
    if not res_guardar["ok"]:
        return res_guardar
    return {"ok": True, "dato": alumno}


def _contar_notas_alumno(datos: dict, alumno_id: int) -> int:
    return sum(1 for n in datos["notas"] if n["id_alumno"] == alumno_id)


def eliminar(alumno_id: int, confirmar: bool = False) -> dict:
    """Elimina alumno. Si tiene notas y confirmar=False, no borra y avisa cuántas."""
    datos = _cargar_datos()
    idx = None
    for i, a in enumerate(datos["alumnos"]):
        if a["id"] == alumno_id:
            idx = i
            break
    if idx is None:
        return {"ok": False, "error": "alumno no encontrado"}

    cant_notas = _contar_notas_alumno(datos, alumno_id)
    if cant_notas > 0 and not confirmar:
        return {
            "ok": False,
            "error": f"el alumno tiene {cant_notas} nota(s) asociada(s); usá confirmar=True para borrar todo",
            "notas_afectadas": cant_notas,
        }

    # Borrar alumno y sus notas
    datos["alumnos"].pop(idx)
    datos["notas"] = [n for n in datos["notas"] if n["id_alumno"] != alumno_id]

    res_guardar = _guardar_datos(datos)
    if not res_guardar["ok"]:
        return res_guardar
    return {"ok": True, "dato": {"borrado": True, "notas_borradas": cant_notas}}