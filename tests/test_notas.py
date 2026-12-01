"""Tests de lógica de notas."""

import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import academico.alumnos as mod_alumnos
import academico.materias as mod_materias
import academico.notas as mod_notas
from academico.almacenamiento import guardar


class TestNotas(unittest.TestCase):
    """Tests de notas: crear, editar, eliminar, promedios, estado."""

    def setUp(self):
        guardar({
            "version": 1,
            "ultimo_id": {"alumnos": 0, "materias": 0, "notas": 0},
            "alumnos": [],
            "materias": [],
            "notas": [],
        })
        # Crear alumno y materia base
        mod_alumnos.crear({"dni": "40123456", "nombre": "Juan", "apellido": "Perez"})
        mod_materias.crear({"codigo": "MAT101", "nombre": "Matemática", "anio_carrera": 1, "cuatrimestre": 1})

    # --- Crear ---

    def test_crear_nota_con_coma(self):
        """Nota con coma decimal (7,5) se guarda como 7.5."""
        res = mod_notas.cargar_nota({
            "id_alumno": 1, "id_materia": 1, "valor": "7,5",
            "tipo": "Parcial", "fecha": "2024-06-15"
        })
        self.assertTrue(res["ok"])
        self.assertEqual(res["dato"]["valor"], 7.5)

    def test_crear_nota_con_punto(self):
        res = mod_notas.cargar_nota({
            "id_alumno": 1, "id_materia": 1, "valor": "7.5",
            "tipo": "Parcial", "fecha": "2024-06-15"
        })
        self.assertTrue(res["ok"])
        self.assertEqual(res["dato"]["valor"], 7.5)

    def test_crear_nota_entero(self):
        res = mod_notas.cargar_nota({
            "id_alumno": 1, "id_materia": 1, "valor": 8,
            "tipo": "Parcial", "fecha": "2024-06-15"
        })
        self.assertTrue(res["ok"])
        self.assertEqual(res["dato"]["valor"], 8.0)

    def test_crear_nota_cero_falla(self):
        res = mod_notas.cargar_nota({
            "id_alumno": 1, "id_materia": 1, "valor": 0,
            "tipo": "Parcial", "fecha": "2024-06-15"
        })
        self.assertFalse(res["ok"])
        self.assertIn("1 y 10", res["error"])

    def test_crear_nota_11_falla(self):
        res = mod_notas.cargar_nota({
            "id_alumno": 1, "id_materia": 1, "valor": 11,
            "tipo": "Parcial", "fecha": "2024-06-15"
        })
        self.assertFalse(res["ok"])

    def test_crear_nota_abc_falla(self):
        res = mod_notas.cargar_nota({
            "id_alumno": 1, "id_materia": 1, "valor": "abc",
            "tipo": "Parcial", "fecha": "2024-06-15"
        })
        self.assertFalse(res["ok"])
        self.assertIn("numérico", res["error"])

    def test_crear_nota_mas_de_2_decimales_falla(self):
        res = mod_notas.cargar_nota({
            "id_alumno": 1, "id_materia": 1, "valor": "7.555",
            "tipo": "Parcial", "fecha": "2024-06-15"
        })
        self.assertFalse(res["ok"])
        self.assertIn("2 decimales", res["error"])

    def test_crear_fecha_futura_falla(self):
        from datetime import datetime, timedelta
        manana = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        res = mod_notas.cargar_nota({
            "id_alumno": 1, "id_materia": 1, "valor": 8,
            "tipo": "Parcial", "fecha": manana
        })
        self.assertFalse(res["ok"])
        self.assertIn("futura", res["error"])

    def test_crear_alumno_inexistente_falla(self):
        res = mod_notas.cargar_nota({
            "id_alumno": 999, "id_materia": 1, "valor": 8,
            "tipo": "Parcial", "fecha": "2024-06-15"
        })
        self.assertFalse(res["ok"])
        self.assertIn("alumno", res["error"].lower())

    def test_crear_materia_inexistente_falla(self):
        res = mod_notas.cargar_nota({
            "id_alumno": 1, "id_materia": 999, "valor": 8,
            "tipo": "Parcial", "fecha": "2024-06-15"
        })
        self.assertFalse(res["ok"])
        self.assertIn("materia", res["error"].lower())

    def test_crear_tipo_invalido_falla(self):
        res = mod_notas.cargar_nota({
            "id_alumno": 1, "id_materia": 1, "valor": 8,
            "tipo": "Invalido", "fecha": "2024-06-15"
        })
        self.assertFalse(res["ok"])

    # --- Obtener ---

    def test_obtener_nota(self):
        mod_notas.cargar_nota({"id_alumno": 1, "id_materia": 1, "valor": 8, "tipo": "Parcial", "fecha": "2024-06-15"})
        res = mod_notas.obtener_nota(1)
        self.assertTrue(res["ok"])
        self.assertEqual(res["dato"]["valor"], 8.0)

    # --- Editar ---

    def test_editar_valor_y_promedio_cambia(self):
        mod_notas.cargar_nota({"id_alumno": 1, "id_materia": 1, "valor": 8, "tipo": "Parcial", "fecha": "2024-06-15"})
        mod_notas.cargar_nota({"id_alumno": 1, "id_materia": 1, "valor": 6, "tipo": "Recuperatorio", "fecha": "2024-07-01"})

        # Promedio antes: (8+6)/2 = 7.0
        prom_antes = mod_notas.promedio_por_materia_alumno(1, 1)
        self.assertEqual(prom_antes["dato"], 7.0)

        # Editar la nota 8 → 4
        res = mod_notas.editar_nota(1, {"valor": 4})
        self.assertTrue(res["ok"])

        # Promedio después: (4+6)/2 = 5.0
        prom_despues = mod_notas.promedio_por_materia_alumno(1, 1)
        self.assertEqual(prom_despues["dato"], 5.0)

    def test_editar_fecha(self):
        mod_notas.cargar_nota({"id_alumno": 1, "id_materia": 1, "valor": 8, "tipo": "Parcial", "fecha": "2024-06-15"})
        res = mod_notas.editar_nota(1, {"fecha": "2024-06-20"})
        self.assertTrue(res["ok"])
        self.assertEqual(res["dato"]["fecha"], "2024-06-20")

    # --- Eliminar ---

    def test_eliminar_nota_y_promedio_cambia(self):
        mod_notas.cargar_nota({"id_alumno": 1, "id_materia": 1, "valor": 8, "tipo": "Parcial", "fecha": "2024-06-15"})
        mod_notas.cargar_nota({"id_alumno": 1, "id_materia": 1, "valor": 6, "tipo": "Recuperatorio", "fecha": "2024-07-01"})

        # Eliminar la nota de 8
        res = mod_notas.eliminar_nota(1)
        self.assertTrue(res["ok"])

        # Promedio ahora solo 6
        prom = mod_notas.promedio_por_materia_alumno(1, 1)
        self.assertEqual(prom["dato"], 6.0)

    # --- Promedios ---

    def test_promedio_por_materia_alumno(self):
        mod_notas.cargar_nota({"id_alumno": 1, "id_materia": 1, "valor": 8, "tipo": "Parcial", "fecha": "2024-06-15"})
        mod_notas.cargar_nota({"id_alumno": 1, "id_materia": 1, "valor": 6, "tipo": "Final", "fecha": "2024-07-15"})
        res = mod_notas.promedio_por_materia_alumno(1, 1)
        self.assertTrue(res["ok"])
        self.assertEqual(res["dato"], 7.0)

    def test_promedio_general_alumno(self):
        mod_notas.cargar_nota({"id_alumno": 1, "id_materia": 1, "valor": 8, "tipo": "Parcial", "fecha": "2024-06-15"})
        mod_notas.cargar_nota({"id_alumno": 1, "id_materia": 1, "valor": 6, "tipo": "Final", "fecha": "2024-07-15"})
        res = mod_notas.promedio_general_alumno(1)
        self.assertTrue(res["ok"])
        self.assertEqual(res["dato"], 7.0)

    def test_promedio_materia_todos_alumnos(self):
        mod_alumnos.crear({"dni": "30987654", "nombre": "María", "apellido": "Gómez"})
        mod_notas.cargar_nota({"id_alumno": 1, "id_materia": 1, "valor": 8, "tipo": "Parcial", "fecha": "2024-06-15"})
        mod_notas.cargar_nota({"id_alumno": 2, "id_materia": 1, "valor": 6, "tipo": "Parcial", "fecha": "2024-06-20"})
        res = mod_notas.promedio_materia(1)
        self.assertTrue(res["ok"])
        self.assertEqual(res["dato"], 7.0)

    def test_promedio_sin_notas_devuelve_none(self):
        """Sin notas → None, no 0."""
        res = mod_notas.promedio_general_alumno(1)
        self.assertTrue(res["ok"])
        self.assertIsNone(res["dato"])

    # --- Estado ---

    def test_estado_sin_notas(self):
        res = mod_notas.estado_materia_alumno(1, 1)
        self.assertTrue(res["ok"])
        self.assertEqual(res["dato"], "Sin notas")

    def test_estado_aprobada(self):
        mod_notas.cargar_nota({"id_alumno": 1, "id_materia": 1, "valor": 8, "tipo": "Parcial", "fecha": "2024-06-15"})
        res = mod_notas.estado_materia_alumno(1, 1)
        self.assertTrue(res["ok"])
        self.assertEqual(res["dato"], "Aprobada")

    def test_estado_no_aprobada(self):
        mod_notas.cargar_nota({"id_alumno": 1, "id_materia": 1, "valor": 3, "tipo": "Parcial", "fecha": "2024-06-15"})
        res = mod_notas.estado_materia_alumno(1, 1)
        self.assertTrue(res["ok"])
        self.assertEqual(res["dato"], "No aprobada")


if __name__ == "__main__":
    unittest.main()