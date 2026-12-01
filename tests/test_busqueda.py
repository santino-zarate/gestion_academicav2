"""Tests de búsqueda y filtros."""

import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from academico.busqueda import (
    buscar_notas, buscar_alumnos, buscar_materias, anios_disponibles
)
import academico.alumnos as mod_alumnos
import academico.materias as mod_materias
import academico.notas as mod_notas
from academico.almacenamiento import guardar


class TestBusqueda(unittest.TestCase):
    """Tests de búsqueda: cada filtro individual y combinados."""

    def setUp(self):
        guardar({
            "version": 1,
            "ultimo_id": {"alumnos": 3, "materias": 2, "notas": 6},
            "alumnos": [
                {"id": 1, "dni": "40123456", "nombre": "Juan", "apellido": "Pérez", "email": "", "anio_ingreso": 2020},
                {"id": 2, "dni": "30987654", "nombre": "María", "apellido": "Gómez", "email": "", "anio_ingreso": 2021},
                {"id": 3, "dni": "35555555", "nombre": "Carlos", "apellido": "López", "email": "", "anio_ingreso": 2020},
            ],
            "materias": [
                {"id": 1, "codigo": "MAT101", "nombre": "Matemática", "anio_carrera": 1, "cuatrimestre": 1},
                {"id": 2, "codigo": "FIS101", "nombre": "Física", "anio_carrera": 1, "cuatrimestre": 2},
            ],
            "notas": [
                {"id": 1, "id_alumno": 1, "id_materia": 1, "valor": 8.0, "tipo": "Parcial", "fecha": "2024-06-15"},
                {"id": 2, "id_alumno": 1, "id_materia": 1, "valor": 6.0, "tipo": "Recuperatorio", "fecha": "2024-07-01"},
                {"id": 3, "id_alumno": 1, "id_materia": 1, "valor": 9.0, "tipo": "Final", "fecha": "2024-07-15"},
                {"id": 4, "id_alumno": 2, "id_materia": 1, "valor": 7.0, "tipo": "Parcial", "fecha": "2024-06-20"},
                {"id": 5, "id_alumno": 2, "id_materia": 2, "valor": 5.0, "tipo": "Parcial", "fecha": "2024-08-10"},
                {"id": 6, "id_alumno": 3, "id_materia": 2, "valor": 3.0, "tipo": "Parcial", "fecha": "2023-11-05"},
            ],
        })
        self.datos = {
            "version": 1,
            "ultimo_id": {"alumnos": 3, "materias": 2, "notas": 6},
            "alumnos": [
                {"id": 1, "dni": "40123456", "nombre": "Juan", "apellido": "Pérez", "email": "", "anio_ingreso": 2020},
                {"id": 2, "dni": "30987654", "nombre": "María", "apellido": "Gómez", "email": "", "anio_ingreso": 2021},
                {"id": 3, "dni": "35555555", "nombre": "Carlos", "apellido": "López", "email": "", "anio_ingreso": 2020},
            ],
            "materias": [
                {"id": 1, "codigo": "MAT101", "nombre": "Matemática", "anio_carrera": 1, "cuatrimestre": 1},
                {"id": 2, "codigo": "FIS101", "nombre": "Física", "anio_carrera": 1, "cuatrimestre": 2},
            ],
            "notas": [
                {"id": 1, "id_alumno": 1, "id_materia": 1, "valor": 8.0, "tipo": "Parcial", "fecha": "2024-06-15"},
                {"id": 2, "id_alumno": 1, "id_materia": 1, "valor": 6.0, "tipo": "Recuperatorio", "fecha": "2024-07-01"},
                {"id": 3, "id_alumno": 1, "id_materia": 1, "valor": 9.0, "tipo": "Final", "fecha": "2024-07-15"},
                {"id": 4, "id_alumno": 2, "id_materia": 1, "valor": 7.0, "tipo": "Parcial", "fecha": "2024-06-20"},
                {"id": 5, "id_alumno": 2, "id_materia": 2, "valor": 5.0, "tipo": "Parcial", "fecha": "2024-08-10"},
                {"id": 6, "id_alumno": 3, "id_materia": 2, "valor": 3.0, "tipo": "Parcial", "fecha": "2023-11-05"},
            ],
        }

    # --- buscar_notas: cada filtro individual ---

    def test_filtro_texto(self):
        """Busca en apellido, nombre, DNI (sin tildes ni mayúsculas)."""
        res = buscar_notas(self.datos, {"texto": "perez"})
        self.assertEqual(len(res), 3)
        res = buscar_notas(self.datos, {"texto": "40123456"})
        self.assertEqual(len(res), 3)
        res = buscar_notas(self.datos, {"texto": "juan"})
        self.assertEqual(len(res), 3)

    def test_filtro_anio(self):
        res = buscar_notas(self.datos, {"anio": 2024})
        self.assertEqual(len(res), 5)
        res = buscar_notas(self.datos, {"anio": 2023})
        self.assertEqual(len(res), 1)

    def test_filtro_id_materia(self):
        res = buscar_notas(self.datos, {"id_materia": 2})
        self.assertEqual(len(res), 2)

    def test_filtro_tipo(self):
        res = buscar_notas(self.datos, {"tipo": "Parcial"})
        self.assertEqual(len(res), 4)
        res = buscar_notas(self.datos, {"tipo": "Final"})
        self.assertEqual(len(res), 1)

    def test_filtro_nota_min(self):
        res = buscar_notas(self.datos, {"nota_min": 7})
        self.assertEqual(len(res), 3)  # 8, 9, 7

    def test_filtro_nota_max(self):
        # Notas con valor <= 6: id=2 (6.0), id=5 (5.0), id=6 (3.0)
        res = buscar_notas(self.datos, {"nota_max": 6})
        self.assertEqual(len(res), 3)

    def test_filtro_fecha_desde(self):
        res = buscar_notas(self.datos, {"fecha_desde": "2024-07-01"})
        self.assertEqual(len(res), 3)

    def test_filtro_fecha_hasta(self):
        # Notas con fecha <= 2024-06-20: id=1 (2024-06-15), id=4 (2024-06-20), id=6 (2023-11-05)
        res = buscar_notas(self.datos, {"fecha_hasta": "2024-06-20"})
        self.assertEqual(len(res), 3)

    def test_filtro_estado_aprobada(self):
        # Pérez Matemática: 3 notas (prom 7.67) → Aprobada
        # Gómez Matemática: 1 nota (7) → Aprobada
        # Gómez Física: 1 nota (5) → Aprobada
        # López Física: 1 nota (3) → No aprobada
        res = buscar_notas(self.datos, {"estado": "Aprobada"})
        self.assertEqual(len(res), 5)

    def test_filtro_estado_no_aprobada(self):
        res = buscar_notas(self.datos, {"estado": "No aprobada"})
        self.assertEqual(len(res), 1)  # Solo la nota de López en Física

    # --- buscar_notas: combinados (al menos 2) ---

    def test_combinado_texto_mas_anio(self):
        res = buscar_notas(self.datos, {"texto": "gomez", "anio": 2024})
        self.assertEqual(len(res), 2)

    def test_combinado_materia_mas_nota_max(self):
        res = buscar_notas(self.datos, {"id_materia": 1, "nota_max": 7})
        self.assertEqual(len(res), 2)  # 6 y 7

    def test_combinado_tipo_mas_fecha_desde(self):
        res = buscar_notas(self.datos, {"tipo": "Parcial", "fecha_desde": "2024-07-01"})
        self.assertEqual(len(res), 1)  # Solo la de 5.0 en 2024-08-10

    # --- buscar_notas: orden ---

    def test_orden_por_apellido_asc(self):
        res = buscar_notas(self.datos, {}, orden_por="apellido", orden_dir="asc")
        apellidos = [n["alumno"]["apellido"] for n in res]
        self.assertEqual(apellidos, ["Gómez", "Gómez", "López", "Pérez", "Pérez", "Pérez"])

    def test_orden_por_valor_desc(self):
        res = buscar_notas(self.datos, {}, orden_por="valor", orden_dir="desc")
        valores = [n["valor"] for n in res]
        self.assertEqual(valores, [9.0, 8.0, 7.0, 6.0, 5.0, 3.0])

    # --- buscar_alumnos ---

    def test_buscar_alumnos_texto(self):
        res = buscar_alumnos(self.datos, texto="lopez")
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["apellido"], "López")

    def test_buscar_alumnos_anio_ingreso(self):
        res = buscar_alumnos(self.datos, anio_ingreso=2020)
        self.assertEqual(len(res), 2)

    def test_buscar_alumnos_combinado(self):
        res = buscar_alumnos(self.datos, texto="perez", anio_ingreso=2020)
        self.assertEqual(len(res), 1)

    # --- buscar_materias ---

    def test_buscar_materias_texto(self):
        res = buscar_materias(self.datos, texto="mat")
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["nombre"], "Matemática")

    def test_buscar_materias_anio_carrera(self):
        res = buscar_materias(self.datos, anio_carrera=1)
        self.assertEqual(len(res), 2)

    # --- anios_disponibles ---

    def test_anios_disponibles(self):
        res = anios_disponibles(self.datos)
        self.assertEqual(res, [2024, 2023])

    # --- Sin filtros y sin coincidencias ---

    def test_sin_filtros_devuelve_todo(self):
        res = buscar_notas(self.datos, {})
        self.assertEqual(len(res), 6)

    def test_sin_coincidencias_devuelve_lista_vacia(self):
        res = buscar_notas(self.datos, {"texto": "zzz"})
        self.assertEqual(len(res), 0)


if __name__ == "__main__":
    unittest.main()