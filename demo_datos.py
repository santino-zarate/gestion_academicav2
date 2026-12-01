#!/usr/bin/env python3
"""Carga datos de ejemplo para la exposición.

Uso:
    python demo_datos.py          # Carga datos si no hay nada
    python demo_datos.py --reset  # Pide confirmación y borra todo antes de cargar
"""

import sys
import argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import academico.alumnos as mod_alumnos
import academico.materias as mod_materias
import academico.notas as mod_notas
from academico.almacenamiento import cargar, guardar


DATOS_EJEMPLO = {
    "alumnos": [
        {"dni": "40123456", "nombre": "Juan", "apellido": "Pérez", "email": "juan.perez@alumnos.edu.ar", "anio_ingreso": 2022},
        {"dni": "30987654", "nombre": "María", "apellido": "Gómez", "email": "maria.gomez@alumnos.edu.ar", "anio_ingreso": 2023},
        {"dni": "35555555", "nombre": "Carlos", "apellido": "López", "email": "carlos.lopez@alumnos.edu.ar", "anio_ingreso": 2022},
        {"dni": "41222333", "nombre": "Lucía", "apellido": "Fernández", "email": "lucia.fernandez@alumnos.edu.ar", "anio_ingreso": 2023},
        {"dni": "39888777", "nombre": "Pedro", "apellido": "Martínez", "email": "pedro.martinez@alumnos.edu.ar", "anio_ingreso": 2021},
        {"dni": "42333444", "nombre": "Sofía", "apellido": "Rodríguez", "email": "sofia.rodriguez@alumnos.edu.ar", "anio_ingreso": 2024},
        {"dni": "38777666", "nombre": "Diego", "apellido": "Sánchez", "email": "diego.sanchez@alumnos.edu.ar", "anio_ingreso": 2021},
        {"dni": "43444555", "nombre": "Valentina", "apellido": "Romero", "email": "valentina.romero@alumnos.edu.ar", "anio_ingreso": 2024},
        {"dni": "37666555", "nombre": "Andrés", "apellido": "Torres", "email": "andres.torres@alumnos.edu.ar", "anio_ingreso": 2020},
        {"dni": "44555666", "nombre": "Camila", "apellido": "Vargas", "email": "camila.vargas@alumnos.edu.ar", "anio_ingreso": 2024},
    ],
    "materias": [
        {"codigo": "MAT101", "nombre": "Matemática", "anio_carrera": 1, "cuatrimestre": 1},
        {"codigo": "FIS101", "nombre": "Física", "anio_carrera": 1, "cuatrimestre": 2},
        {"codigo": "QUI101", "nombre": "Química", "anio_carrera": 1, "cuatrimestre": 2},
        {"codigo": "ALG201", "nombre": "Álgebra", "anio_carrera": 2, "cuatrimestre": 1},
        {"codigo": "ANA201", "nombre": "Análisis Matemático", "anio_carrera": 2, "cuatrimestre": 1},
        {"codigo": "PROG101", "nombre": "Programación I", "anio_carrera": 1, "cuatrimestre": "anual"},
    ],
    "notas": [
        # Juan (1) - 2024
        {"alumno_dni": "40123456", "materia_codigo": "MAT101", "valor": "7,5", "tipo": "Parcial", "fecha": "2024-04-15"},
        {"alumno_dni": "40123456", "materia_codigo": "MAT101", "valor": "8", "tipo": "Recuperatorio", "fecha": "2024-05-10"},
        {"alumno_dni": "40123456", "materia_codigo": "MAT101", "valor": "7", "tipo": "Final", "fecha": "2024-06-20"},
        {"alumno_dni": "40123456", "materia_codigo": "FIS101", "valor": "6", "tipo": "Parcial", "fecha": "2024-08-15"},
        {"alumno_dni": "40123456", "materia_codigo": "FIS101", "valor": "7", "tipo": "Final", "fecha": "2024-11-20"},
        # María (2) - 2024
        {"alumno_dni": "30987654", "materia_codigo": "MAT101", "valor": "9", "tipo": "Parcial", "fecha": "2024-04-15"},
        {"alumno_dni": "30987654", "materia_codigo": "MAT101", "valor": "8", "tipo": "Final", "fecha": "2024-06-20"},
        {"alumno_dni": "30987654", "materia_codigo": "QUI101", "valor": "7,5", "tipo": "Parcial", "fecha": "2024-08-10"},
        {"alumno_dni": "30987654", "materia_codigo": "QUI101", "valor": "8", "tipo": "Final", "fecha": "2024-11-15"},
        # Carlos (3) - 2023 y 2024
        {"alumno_dni": "35555555", "materia_codigo": "MAT101", "valor": "5", "tipo": "Parcial", "fecha": "2023-05-10"},
        {"alumno_dni": "35555555", "materia_codigo": "MAT101", "valor": "6", "tipo": "Recuperatorio", "fecha": "2023-06-15"},
        {"alumno_dni": "35555555", "materia_codigo": "MAT101", "valor": "6", "tipo": "Final", "fecha": "2023-07-20"},
        {"alumno_dni": "35555555", "materia_codigo": "FIS101", "valor": "4", "tipo": "Parcial", "fecha": "2023-09-10"},
        {"alumno_dni": "35555555", "materia_codigo": "FIS101", "valor": "5", "tipo": "Final", "fecha": "2023-11-25"},
        {"alumno_dni": "35555555", "materia_codigo": "ALG201", "valor": "7", "tipo": "Parcial", "fecha": "2024-04-20"},
        {"alumno_dni": "35555555", "materia_codigo": "ALG201", "valor": "8", "tipo": "Final", "fecha": "2024-07-10"},
        # Lucía (4) - 2024
        {"alumno_dni": "41222333", "materia_codigo": "MAT101", "valor": "8,5", "tipo": "Parcial", "fecha": "2024-04-15"},
        {"alumno_dni": "41222333", "materia_codigo": "MAT101", "valor": "9", "tipo": "Final", "fecha": "2024-06-20"},
        {"alumno_dni": "41222333", "materia_codigo": "FIS101", "valor": "7", "tipo": "Parcial", "fecha": "2024-08-15"},
        {"alumno_dni": "41222333", "materia_codigo": "FIS101", "valor": "8", "tipo": "Final", "fecha": "2024-11-20"},
        {"alumno_dni": "41222333", "materia_codigo": "PROG101", "valor": "9", "tipo": "Parcial", "fecha": "2024-06-10"},
        {"alumno_dni": "41222333", "materia_codigo": "PROG101", "valor": "8", "tipo": "Trabajo práctico", "fecha": "2024-09-15"},
        {"alumno_dni": "41222333", "materia_codigo": "PROG101", "valor": "9", "tipo": "Final", "fecha": "2024-12-05"},
        # Pedro (5) - 2022, 2023
        {"alumno_dni": "39888777", "materia_codigo": "MAT101", "valor": "6", "tipo": "Parcial", "fecha": "2022-05-10"},
        {"alumno_dni": "39888777", "materia_codigo": "MAT101", "valor": "7", "tipo": "Final", "fecha": "2022-07-15"},
        {"alumno_dni": "39888777", "materia_codigo": "FIS101", "valor": "5", "tipo": "Parcial", "fecha": "2022-09-10"},
        {"alumno_dni": "39888777", "materia_codigo": "FIS101", "valor": "6", "tipo": "Final", "fecha": "2022-11-20"},
        {"alumno_dni": "39888777", "materia_codigo": "ALG201", "valor": "7", "tipo": "Parcial", "fecha": "2023-04-15"},
        {"alumno_dni": "39888777", "materia_codigo": "ALG201", "valor": "8", "tipo": "Final", "fecha": "2023-07-10"},
        # Sofía (6) - 2024
        {"alumno_dni": "42333444", "materia_codigo": "MAT101", "valor": "8", "tipo": "Parcial", "fecha": "2024-04-15"},
        {"alumno_dni": "42333444", "materia_codigo": "MAT101", "valor": "7", "tipo": "Final", "fecha": "2024-06-20"},
        {"alumno_dni": "42333444", "materia_codigo": "QUI101", "valor": "9", "tipo": "Parcial", "fecha": "2024-08-10"},
        {"alumno_dni": "42333444", "materia_codigo": "QUI101", "valor": "8", "tipo": "Final", "fecha": "2024-11-15"},
        # Diego (7) - 2022, 2023
        {"alumno_dni": "38777666", "materia_codigo": "MAT101", "valor": "4", "tipo": "Parcial", "fecha": "2022-05-10"},
        {"alumno_dni": "38777666", "materia_codigo": "MAT101", "valor": "5", "tipo": "Recuperatorio", "fecha": "2022-06-10"},
        {"alumno_dni": "38777666", "materia_codigo": "MAT101", "valor": "6", "tipo": "Final", "fecha": "2022-07-20"},
        {"alumno_dni": "38777666", "materia_codigo": "FIS101", "valor": "4", "tipo": "Parcial", "fecha": "2022-09-10"},
        {"alumno_dni": "38777666", "materia_codigo": "FIS101", "valor": "5", "tipo": "Final", "fecha": "2022-11-25"},
        # Valentina (8) - 2024
        {"alumno_dni": "43444555", "materia_codigo": "MAT101", "valor": "9,5", "tipo": "Parcial", "fecha": "2024-04-15"},
        {"alumno_dni": "43444555", "materia_codigo": "MAT101", "valor": "10", "tipo": "Final", "fecha": "2024-06-20"},
        {"alumno_dni": "43444555", "materia_codigo": "ANA201", "valor": "8", "tipo": "Parcial", "fecha": "2024-04-20"},
        {"alumno_dni": "43444555", "materia_codigo": "ANA201", "valor": "9", "tipo": "Final", "fecha": "2024-07-10"},
        # Andrés (9) - 2021, 2022, 2023
        {"alumno_dni": "37666555", "materia_codigo": "MAT101", "valor": "6", "tipo": "Parcial", "fecha": "2021-05-10"},
        {"alumno_dni": "37666555", "materia_codigo": "MAT101", "valor": "7", "tipo": "Final", "fecha": "2021-07-15"},
        {"alumno_dni": "37666555", "materia_codigo": "FIS101", "valor": "6", "tipo": "Parcial", "fecha": "2021-09-10"},
        {"alumno_dni": "37666555", "materia_codigo": "FIS101", "valor": "7", "tipo": "Final", "fecha": "2021-11-20"},
        {"alumno_dni": "37666555", "materia_codigo": "ALG201", "valor": "7", "tipo": "Parcial", "fecha": "2022-04-15"},
        {"alumno_dni": "37666555", "materia_codigo": "ALG201", "valor": "8", "tipo": "Final", "fecha": "2022-07-10"},
        {"alumno_dni": "37666555", "materia_codigo": "ANA201", "valor": "7", "tipo": "Parcial", "fecha": "2023-04-20"},
        {"alumno_dni": "37666555", "materia_codigo": "ANA201", "valor": "8", "tipo": "Final", "fecha": "2023-07-10"},
        # Camila (10) - 2024
        {"alumno_dni": "44555666", "materia_codigo": "MAT101", "valor": "8", "tipo": "Parcial", "fecha": "2024-04-15"},
        {"alumno_dni": "44555666", "materia_codigo": "MAT101", "valor": "7", "tipo": "Final", "fecha": "2024-06-20"},
        {"alumno_dni": "44555666", "materia_codigo": "PROG101", "valor": "9", "tipo": "Parcial", "fecha": "2024-06-10"},
        {"alumno_dni": "44555666", "materia_codigo": "PROG101", "valor": "8", "tipo": "Trabajo práctico", "fecha": "2024-09-15"},
        {"alumno_dni": "44555666", "materia_codigo": "PROG101", "valor": "9", "tipo": "Final", "fecha": "2024-12-05"},
    ],
}


def confirmar(msg: str) -> bool:
    """Pide confirmación s/n."""
    while True:
        r = input(f"{msg} [s/n]: ").strip().lower()
        if r in ("s", "si", "sí", "y", "yes"):
            return True
        if r in ("n", "no"):
            return False
        print("Respondé 's' o 'n'.")


def main():
    parser = argparse.ArgumentParser(description="Carga datos de ejemplo")
    parser.add_argument("--reset", action="store_true", help="Borra datos existentes antes de cargar")
    args = parser.parse_args()

    # Verificar si ya hay datos
    res = cargar()
    datos = res["dato"]
    hay_datos = len(datos["alumnos"]) > 0 or len(datos["materias"]) > 0 or len(datos["notas"]) > 0

    if args.reset or hay_datos:
        if args.reset:
            print("[!] Opción --reset: se borrarán TODOS los datos actuales.")
        else:
            print(f"[!] Ya hay datos: {len(datos['alumnos'])} alumnos, {len(datos['materias'])} materias, {len(datos['notas'])} notas.")
        if not confirmar("¿Continuar y PISAR los datos?"):
            print("Cancelado.")
            return
        # Reset
        guardar({
            "version": 1,
            "ultimo_id": {"alumnos": 0, "materias": 0, "notas": 0},
            "alumnos": [],
            "materias": [],
            "notas": [],
        })
        print("Datos anteriores borrados.")

    # Cargar alumnos
    print("Cargando alumnos...")
    dni_a_id = {}
    for a in DATOS_EJEMPLO["alumnos"]:
        res = mod_alumnos.crear(a)
        if res["ok"]:
            dni_a_id[a["dni"]] = res["dato"]["id"]
        else:
            print(f"  Error alumno {a['dni']}: {res['error']}")

    # Cargar materias
    print("Cargando materias...")
    cod_a_id = {}
    for m in DATOS_EJEMPLO["materias"]:
        res = mod_materias.crear(m)
        if res["ok"]:
            cod_a_id[m["codigo"]] = res["dato"]["id"]
        else:
            print(f"  Error materia {m['codigo']}: {res['error']}")

    # Cargar notas
    print("Cargando notas...")
    ok = 0
    errores = 0
    for n in DATOS_EJEMPLO["notas"]:
        alumno_id = dni_a_id.get(n["alumno_dni"])
        materia_id = cod_a_id.get(n["materia_codigo"])
        if not alumno_id or not materia_id:
            print(f"  Alumno/materia no encontrado para nota: {n}")
            errores += 1
            continue
        res = mod_notas.cargar_nota({
            "id_alumno": alumno_id,
            "id_materia": materia_id,
            "valor": n["valor"],
            "tipo": n["tipo"],
            "fecha": n["fecha"],
        })
        if res["ok"]:
            ok += 1
        else:
            errores += 1
            print(f"  Error nota: {res['error']}")

    # Resumen final
    res_final = cargar()
    d = res_final["dato"]
    print(f"\n[OK] Listo: {len(d['alumnos'])} alumnos, {len(d['materias'])} materias, {len(d['notas'])} notas cargadas.")
    if errores:
        print(f"[!] {errores} notas con error.")


if __name__ == "__main__":
    main()