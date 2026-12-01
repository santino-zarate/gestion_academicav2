"""Tests de lógica de materias."""

import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import academico.materias as mod_materias
import academico.notas as mod_notas
from academico.almacenamiento import guardar


class TestMaterias(unittest.TestCase):
    """Tests de materias: crear, editar, eliminar, validaciones."""

    def setUp(self):
        guardar({
            "version": 1,
            "ultimo_id": {"alumnos": 0, "materias": 0, "notas": 0},
            "alumnos": [],
            "materias": [],
            "notas": [],
        })

    # --- Crear ---

    def test_crear_materia_valida(self):
        res = mod_materias.crear({
            "codigo": "MAT101",
            "nombre": "matemática",
            "anio_carrera": 1,
            "cuatrimestre": 1
        })
        self.assertTrue(res["ok"])
        self.assertEqual(res["dato"]["codigo"], "MAT101")
        self.assertEqual(res["dato"]["nombre"], "Matemática")
        self.assertEqual(res["dato"]["anio_carrera"], 1)
        self.assertEqual(res["dato"]["cuatrimestre"], 1)

    def test_crear_codigo_duplicado_falla(self):
        mod_materias.crear({"codigo": "MAT101", "nombre": "Matemática", "anio_carrera": 1, "cuatrimestre": 1})
        res = mod_materias.crear({"codigo": "MAT101", "nombre": "Física", "anio_carrera": 1, "cuatrimestre": 1})
        self.assertFalse(res["ok"])
        self.assertIn("código", res["error"].lower())

    def test_crear_nombre_duplicado_normalizado_falla(self):
        """Matemática y matematica son duplicados (sin tildes ni mayúsculas)."""
        mod_materias.crear({"codigo": "MAT101", "nombre": "Matemática", "anio_carrera": 1, "cuatrimestre": 1})
        res = mod_materias.crear({"codigo": "MAT102", "nombre": "matematica", "anio_carrera": 1, "cuatrimestre": 2})
        self.assertFalse(res["ok"])
        self.assertIn("nombre", res["error"].lower())

    def test_crear_anio_carrera_invalido(self):
        res = mod_materias.crear({"codigo": "MAT101", "nombre": "Matemática", "anio_carrera": 7, "cuatrimestre": 1})
        self.assertFalse(res["ok"])
        res = mod_materias.crear({"codigo": "MAT101", "nombre": "Matemática", "anio_carrera": 0, "cuatrimestre": 1})
        self.assertFalse(res["ok"])

    def test_crear_cuatrimestre_invalido(self):
        res = mod_materias.crear({"codigo": "MAT101", "nombre": "Matemática", "anio_carrera": 1, "cuatrimestre": 3})
        self.assertFalse(res["ok"])
        res = mod_materias.crear({"codigo": "MAT101", "nombre": "Matemática", "anio_carrera": 1, "cuatrimestre": "invalido"})
        self.assertFalse(res["ok"])

    def test_crear_cuatrimestre_anual(self):
        res = mod_materias.crear({"codigo": "MAT101", "nombre": "Matemática", "anio_carrera": 1, "cuatrimestre": "anual"})
        self.assertTrue(res["ok"])
        self.assertEqual(res["dato"]["cuatrimestre"], "anual")

    # --- Obtener y Listar ---

    def test_obtener_y_listar(self):
        mod_materias.crear({"codigo": "MAT101", "nombre": "Matemática", "anio_carrera": 1, "cuatrimestre": 1})
        mod_materias.crear({"codigo": "FIS101", "nombre": "Física", "anio_carrera": 1, "cuatrimestre": 2})
        res = mod_materias.listar()
        self.assertTrue(res["ok"])
        self.assertEqual(len(res["dato"]), 2)

    # --- Editar ---

    def test_editar_nombre_a_duplicado_normalizado_falla(self):
        mod_materias.crear({"codigo": "MAT101", "nombre": "Matemática", "anio_carrera": 1, "cuatrimestre": 1})
        mod_materias.crear({"codigo": "FIS101", "nombre": "Física", "anio_carrera": 1, "cuatrimestre": 1})
        res = mod_materias.editar(2, {"nombre": "matematica"})
        self.assertFalse(res["ok"])
        self.assertIn("nombre", res["error"].lower())

    def test_editar_codigo_duplicado_falla(self):
        mod_materias.crear({"codigo": "MAT101", "nombre": "Matemática", "anio_carrera": 1, "cuatrimestre": 1})
        mod_materias.crear({"codigo": "FIS101", "nombre": "Física", "anio_carrera": 1, "cuatrimestre": 1})
        res = mod_materias.editar(2, {"codigo": "MAT101"})
        self.assertFalse(res["ok"])

    # --- Eliminar ---

    def test_eliminar_sin_notas(self):
        mod_materias.crear({"codigo": "MAT101", "nombre": "Matemática", "anio_carrera": 1, "cuatrimestre": 1})
        res = mod_materias.eliminar(1, confirmar=False)
        self.assertTrue(res["ok"])
        self.assertEqual(res["dato"]["notas_borradas"], 0)

    def test_eliminar_con_notas_sin_confirmar_falla(self):
        mod_materias.crear({"codigo": "MAT101", "nombre": "Matemática", "anio_carrera": 1, "cuatrimestre": 1})
        from academico.almacenamiento import cargar
        datos = cargar()["dato"]
        datos["ultimo_id"]["notas"] = 1
        datos["notas"].append({"id": 1, "id_alumno": 1, "id_materia": 1, "valor": 8, "tipo": "Parcial", "fecha": "2024-06-15"})
        guardar(datos)

        res = mod_materias.eliminar(1, confirmar=False)
        self.assertFalse(res["ok"])
        self.assertIn("1 nota", res["error"])

    def test_eliminar_con_notas_con_confirmar_borra_todo(self):
        mod_materias.crear({"codigo": "MAT101", "nombre": "Matemática", "anio_carrera": 1, "cuatrimestre": 1})
        from academico.almacenamiento import cargar
        datos = cargar()["dato"]
        datos["ultimo_id"]["notas"] = 1
        datos["notas"].append({"id": 1, "id_alumno": 1, "id_materia": 1, "valor": 8, "tipo": "Parcial", "fecha": "2024-06-15"})
        guardar(datos)

        res = mod_materias.eliminar(1, confirmar=True)
        self.assertTrue(res["ok"])
        self.assertEqual(res["dato"]["notas_borradas"], 1)
        datos = cargar()["dato"]
        self.assertEqual(len(datos["notas"]), 0)


if __name__ == "__main__":
    unittest.main()