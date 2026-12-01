"""Lógica de búsqueda y filtros: notas, alumnos, materias y años disponibles.

Todas las búsquedas son puras (no tocan disco): reciben los datos ya cargados
y devuelven listas filtradas y ordenadas. La UI llama a almacenamiento.cargar()
y pasa el dict a estas funciones.
"""

from academico.validaciones import normalizar_comparar
from academico.notas import NOTA_APROBACION


def _coincide_texto(texto_busqueda: str, *campos: str) -> bool:
    """True si el texto normalizado está contenido en alguno de los campos normalizados."""
    if not texto_busqueda:
        return True
    busca = normalizar_comparar(texto_busqueda)
    for campo in campos:
        if busca in normalizar_comparar(campo or ""):
            return True
    return False


def _promedio_alumno_materia(notas: list[dict], alumno_id: int, materia_id: int) -> float | None:
    """Calcula promedio de un alumno en una materia usando las notas en memoria."""
    valores = [n["valor"] for n in notas
               if n["id_alumno"] == alumno_id and n["id_materia"] == materia_id]
    if not valores:
        return None
    return round(sum(valores) / len(valores), 2)


def _estado_alumno_materia(notas: list[dict], alumno_id: int, materia_id: int) -> str:
    """Estado de una materia para un alumno: 'Sin notas' | 'Aprobada' | 'No aprobada'."""
    prom = _promedio_alumno_materia(notas, alumno_id, materia_id)
    if prom is None:
        return "Sin notas"
    if prom >= NOTA_APROBACION:
        return "Aprobada"
    return "No aprobada"


def buscar_notas(datos: dict, filtros: dict | None = None,
                 orden_por: str = "fecha", orden_dir: str = "asc") -> list[dict]:
    """Busca notas aplicando todos los filtros (AND) y ordena.

    filtros: dict con claves opcionales:
      - texto: busca en apellido, nombre, DNI del alumno (normalizado)
      - anio: año de la fecha de la nota (int o str "2024")
      - id_materia: int
      - tipo: str exacto ("Parcial", "Recuperatorio", "Trabajo práctico", "Final")
      - nota_min, nota_max: float/int
      - fecha_desde, fecha_hasta: str "AAAA-MM-DD" (inclusive)
      - estado: "Aprobada" | "No aprobada" (evalúa promedio del alumno en esa materia)

    orden_por: "fecha" | "apellido" | "materia" | "valor"
    orden_dir: "asc" | "desc"

    Devuelve lista de dicts con: id, alumno (apellido, nombre, dni), materia (nombre),
    valor, tipo, fecha.
    """
    if filtros is None:
        filtros = {}

    notas = datos.get("notas", [])
    alumnos = {a["id"]: a for a in datos.get("alumnos", [])}
    materias = {m["id"]: m for m in datos.get("materias", [])}

    resultados = []

    for n in notas:
        alumno = alumnos.get(n["id_alumno"])
        materia = materias.get(n["id_materia"])
        if not alumno or not materia:
            continue  # dato inconsistente, salteamos

        # Filtro texto (apellido, nombre, DNI del alumno)
        if not _coincide_texto(filtros.get("texto", ""),
                                alumno.get("apellido", ""),
                                alumno.get("nombre", ""),
                                alumno.get("dni", "")):
            continue

        # Filtro año de la nota
        anio_filtro = filtros.get("anio")
        if anio_filtro is not None:
            anio_nota = int(n["fecha"][:4])
            if anio_nota != int(anio_filtro):
                continue

        # Filtro materia
        if "id_materia" in filtros and n["id_materia"] != filtros["id_materia"]:
            continue

        # Filtro tipo
        if "tipo" in filtros and n["tipo"] != filtros["tipo"]:
            continue

        # Filtro rango de valor
        if "nota_min" in filtros and n["valor"] < filtros["nota_min"]:
            continue
        if "nota_max" in filtros and n["valor"] > filtros["nota_max"]:
            continue

        # Filtro rango de fecha
        if "fecha_desde" in filtros and n["fecha"] < filtros["fecha_desde"]:
            continue
        if "fecha_hasta" in filtros and n["fecha"] > filtros["fecha_hasta"]:
            continue

        # Filtro estado (calculado en memoria con los datos recibidos)
        if "estado" in filtros:
            estado = _estado_alumno_materia(notas, alumno["id"], materia["id"])
            if estado != filtros["estado"]:
                continue

        # Pasa todos los filtros: armo resultado enriquecido
        resultados.append({
            "id": n["id"],
            "alumno": {
                "apellido": alumno["apellido"],
                "nombre": alumno["nombre"],
                "dni": alumno["dni"],
            },
            "materia": {
                "nombre": materia["nombre"],
            },
            "valor": n["valor"],
            "tipo": n["tipo"],
            "fecha": n["fecha"],
        })

    # Ordenamiento
    clave_map = {
        "fecha": lambda x: x["fecha"],
        "apellido": lambda x: (x["alumno"]["apellido"].lower(), x["alumno"]["nombre"].lower()),
        "materia": lambda x: x["materia"]["nombre"].lower(),
        "valor": lambda x: x["valor"],
    }
    clave = clave_map.get(orden_por, clave_map["fecha"])
    reverse = (orden_dir == "desc")
    resultados.sort(key=clave, reverse=reverse)

    return resultados


def buscar_alumnos(datos: dict, texto: str | None = None,
                   anio_ingreso: int | str | None = None) -> list[dict]:
    """Busca alumnos por texto (apellido, nombre, DNI normalizado) y/o año de ingreso."""
    alumnos = datos.get("alumnos", [])
    resultados = []

    for a in alumnos:
        if not _coincide_texto(texto or "", a.get("apellido", ""), a.get("nombre", ""), a.get("dni", "")):
            continue
        if anio_ingreso is not None and a.get("anio_ingreso") != int(anio_ingreso):
            continue
        resultados.append({
            "id": a["id"],
            "dni": a["dni"],
            "nombre": a["nombre"],
            "apellido": a["apellido"],
            "email": a.get("email", ""),
            "anio_ingreso": a.get("anio_ingreso"),
        })

    # Orden por apellido, nombre
    resultados.sort(key=lambda x: (x["apellido"].lower(), x["nombre"].lower()))
    return resultados


def buscar_materias(datos: dict, texto: str | None = None,
                    anio_carrera: int | str | None = None) -> list[dict]:
    """Busca materias por texto (código, nombre normalizado) y/o año de carrera."""
    materias = datos.get("materias", [])
    resultados = []

    for m in materias:
        if not _coincide_texto(texto or "", m.get("codigo", ""), m.get("nombre", "")):
            continue
        if anio_carrera is not None and m.get("anio_carrera") != int(anio_carrera):
            continue
        resultados.append({
            "id": m["id"],
            "codigo": m["codigo"],
            "nombre": m["nombre"],
            "anio_carrera": m["anio_carrera"],
            "cuatrimestre": m["cuatrimestre"],
        })

    # Orden por año carrera, luego nombre
    resultados.sort(key=lambda x: (x["anio_carrera"], x["nombre"].lower()))
    return resultados


def anios_disponibles(datos: dict) -> list[int]:
    """Devuelve lista de años únicos que tienen notas, ordenados descendente."""
    notas = datos.get("notas", [])
    anios = {int(n["fecha"][:4]) for n in notas if n.get("fecha")}
    return sorted(anios, reverse=True)