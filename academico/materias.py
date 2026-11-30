"""Lógica de materias: crear, obtener, listar, editar, eliminar.

Reglas:
- Código: único (case-insensitive).
- Nombre: único normalizado (sin tildes ni mayúsculas).
- Año carrera: 1 a 6.
- Cuatrimestre: 1, 2 o "anual".
- Eliminar: si tiene notas y confirmar=False, no borra y avisa cuántas.
"""

from academico.almacenamiento import cargar, guardar
from academico.validaciones import limpiar_texto, normalizar_comparar


def _cargar_datos() -> dict:
    res = cargar()
    return res["dato"]


def _guardar_datos(datos: dict) -> dict:
    return guardar(datos)


def _proximo_id(datos: dict) -> int:
    datos["ultimo_id"]["materias"] += 1
    return datos["ultimo_id"]["materias"]


def _codigo_existe(datos: dict, codigo_norm: str, excluir_id: int | None = None) -> bool:
    for m in datos["materias"]:
        if m["id"] != excluir_id and m["codigo"].lower() == codigo_norm.lower():
            return True
    return False


def _nombre_normalizado_existe(datos: dict, nombre_norm: str, excluir_id: int | None = None) -> bool:
    for m in datos["materias"]:
        if m["id"] != excluir_id and normalizar_comparar(m["nombre"]) == nombre_norm:
            return True
    return False


def _validar_codigo(codigo: str) -> dict:
    limpio = limpiar_texto(codigo)
    if not limpio:
        return {"ok": False, "error": "código no puede estar vacío"}
    return {"ok": True, "dato": limpio}


def _validar_nombre(nombre: str) -> dict:
    limpio = limpiar_texto(nombre)
    if not limpio:
        return {"ok": False, "error": "nombre no puede estar vacío"}
    # mayúscula inicial en cada palabra
    return {"ok": True, "dato": " ".join(p.capitalize() for p in limpio.split())}


def _validar_anio_carrera(anio: str | int) -> dict:
    try:
        n = int(anio)
    except (ValueError, TypeError):
        return {"ok": False, "error": "año de carrera debe ser numérico"}
    if not (1 <= n <= 6):
        return {"ok": False, "error": "año de carrera debe ser entre 1 y 6"}
    return {"ok": True, "dato": n}


def _validar_cuatrimestre(cuat: str | int) -> dict:
    limpio = limpiar_texto(str(cuat)).lower()
    if limpio in ("1", "2"):
        return {"ok": True, "dato": int(limpio)}
    if limpio in ("anual", "año", "ano"):
        return {"ok": True, "dato": "anual"}
    return {"ok": False, "error": "cuatrimestre debe ser 1, 2 o anual"}


def crear(datos_materia: dict) -> dict:
    """Crea una materia. datos_materia: codigo, nombre, anio_carrera, cuatrimestre."""
    datos = _cargar_datos()

    # Código
    r_cod = _validar_codigo(datos_materia.get("codigo", ""))
    if not r_cod["ok"]:
        return r_cod
    codigo = r_cod["dato"]
    if _codigo_existe(datos, codigo):
        return {"ok": False, "error": "ya existe una materia con ese código"}

    # Nombre
    r_nom = _validar_nombre(datos_materia.get("nombre", ""))
    if not r_nom["ok"]:
        return r_nom
    nombre = r_nom["dato"]
    nombre_norm = normalizar_comparar(nombre)
    if _nombre_normalizado_existe(datos, nombre_norm):
        return {"ok": False, "error": "ya existe una materia con ese nombre"}

    # Año carrera
    r_anio = _validar_anio_carrera(datos_materia.get("anio_carrera"))
    if not r_anio["ok"]:
        return r_anio
    anio_carrera = r_anio["dato"]

    # Cuatrimestre
    r_cuat = _validar_cuatrimestre(datos_materia.get("cuatrimestre"))
    if not r_cuat["ok"]:
        return r_cuat
    cuatrimestre = r_cuat["dato"]

    # Crear
    nuevo_id = _proximo_id(datos)
    materia = {
        "id": nuevo_id,
        "codigo": codigo,
        "nombre": nombre,
        "anio_carrera": anio_carrera,
        "cuatrimestre": cuatrimestre,
    }
    datos["materias"].append(materia)
    res_guardar = _guardar_datos(datos)
    if not res_guardar["ok"]:
        return res_guardar
    return {"ok": True, "dato": materia}


def obtener(materia_id: int) -> dict:
    """Devuelve materia por id o error si no existe."""
    datos = _cargar_datos()
    for m in datos["materias"]:
        if m["id"] == materia_id:
            return {"ok": True, "dato": m}
    return {"ok": False, "error": "materia no encontrada"}


def listar() -> dict:
    """Devuelve lista de todas las materias."""
    datos = _cargar_datos()
    return {"ok": True, "dato": list(datos["materias"])}


def editar(materia_id: int, campos: dict) -> dict:
    """Edita solo los campos recibidos. Valida unicidad de código y nombre si se cambian."""
    datos = _cargar_datos()
    materia = None
    for m in datos["materias"]:
        if m["id"] == materia_id:
            materia = m
            break
    if not materia:
        return {"ok": False, "error": "materia no encontrada"}

    # Código
    if "codigo" in campos:
        r_cod = _validar_codigo(campos["codigo"])
        if not r_cod["ok"]:
            return r_cod
        codigo = r_cod["dato"]
        if _codigo_existe(datos, codigo, excluir_id=materia_id):
            return {"ok": False, "error": "ya existe una materia con ese código"}
        materia["codigo"] = codigo

    # Nombre
    if "nombre" in campos:
        r_nom = _validar_nombre(campos["nombre"])
        if not r_nom["ok"]:
            return r_nom
        nombre = r_nom["dato"]
        nombre_norm = normalizar_comparar(nombre)
        if _nombre_normalizado_existe(datos, nombre_norm, excluir_id=materia_id):
            return {"ok": False, "error": "ya existe una materia con ese nombre"}
        materia["nombre"] = nombre

    # Año carrera
    if "anio_carrera" in campos:
        r_anio = _validar_anio_carrera(campos["anio_carrera"])
        if not r_anio["ok"]:
            return r_anio
        materia["anio_carrera"] = r_anio["dato"]

    # Cuatrimestre
    if "cuatrimestre" in campos:
        r_cuat = _validar_cuatrimestre(campos["cuatrimestre"])
        if not r_cuat["ok"]:
            return r_cuat
        materia["cuatrimestre"] = r_cuat["dato"]

    res_guardar = _guardar_datos(datos)
    if not res_guardar["ok"]:
        return res_guardar
    return {"ok": True, "dato": materia}


def _contar_notas_materia(datos: dict, materia_id: int) -> int:
    return sum(1 for n in datos["notas"] if n["id_materia"] == materia_id)


def eliminar(materia_id: int, confirmar: bool = False) -> dict:
    """Elimina materia. Si tiene notas y confirmar=False, no borra y avisa cuántas."""
    datos = _cargar_datos()
    idx = None
    for i, m in enumerate(datos["materias"]):
        if m["id"] == materia_id:
            idx = i
            break
    if idx is None:
        return {"ok": False, "error": "materia no encontrada"}

    cant_notas = _contar_notas_materia(datos, materia_id)
    if cant_notas > 0 and not confirmar:
        return {
            "ok": False,
            "error": f"la materia tiene {cant_notas} nota(s) asociada(s); usá confirmar=True para borrar todo",
            "notas_afectadas": cant_notas,
        }

    # Borrar materia y sus notas
    datos["materias"].pop(idx)
    datos["notas"] = [n for n in datos["notas"] if n["id_materia"] != materia_id]

    res_guardar = _guardar_datos(datos)
    if not res_guardar["ok"]:
        return res_guardar
    return {"ok": True, "dato": {"borrado": True, "notas_borradas": cant_notas}}