"""Tests de lógica de alumnos."""

import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import academico.alumnos as mod_alumnos
import academico.notas as mod_notas
from academico.almacenamiento import guardar


class TestAlumnos(unittest.TestCase):
    """Tests de alumnos: crear, editar, eliminar, validaciones."""

    def setUp(self):
        """Resetea el JSON a vacío antes de cada test."""
        guardar({
            "version": 1,
            "ultimo_id": {"alumnos": 0, "materias": 0, "notas": 0},
            "alumnos": [],
            "materias": [],
            "notas": [],
        })

    # --- Crear ---

    def test_crear_alumno_valido(self):
        res = mod_alumnos.crear({
            "dni": "40123456",
            "nombre": "juan",
            "apellido": "perez",
            "email": "JUAN@MAIL.COM",
            "anio_ingreso": "2020"
        })
        self.assertTrue(res["ok"])
        self.assertEqual(res["dato"]["dni"], "40123456")
        self.assertEqual(res["dato"]["nombre"], "Juan")
        self.assertEqual(res["dato"]["apellido"], "Perez")
        self.assertEqual(res["dato"]["email"], "juan@mail.com")
        self.assertEqual(res["dato"]["anio_ingreso"], 2020)

    def test_crear_dni_con_espacios(self):
        """DNI con espacios se normaliza (quita espacios)."""
        res = mod_alumnos.crear({
            "dni": "  40 123 456  ",
            "nombre": "Con",
            "apellido": "Espacios"
        })
        self.assertTrue(res["ok"])
        self.assertEqual(res["dato"]["dni"], "40123456")

    def test_crear_dni_con_letras_falla(self):
        res = mod_alumnos.crear({"dni": "40abc123", "nombre": "A", "apellido": "B"})
        self.assertFalse(res["ok"])
        self.assertIn("7 u 8", res["error"])

    def test_crear_dni_6_digitos_falla(self):
        res = mod_alumnos.crear({"dni": "123456", "nombre": "A", "apellido": "B"})
        self.assertFalse(res["ok"])

    def test_crear_dni_duplicado_falla(self):
        mod_alumnos.crear({"dni": "40123456", "nombre": "Uno", "apellido": "Dos"})
        res = mod_alumnos.crear({"dni": "40123456", "nombre": "Otro", "apellido": "Alumno"})
        self.assertFalse(res["ok"])
        self.assertIn("ya existe", res["error"])

    def test_crear_email_invalido_falla(self):
        res = mod_alumnos.crear({"dni": "40123456", "nombre": "A", "apellido": "B", "email": "no-es-email"})
        self.assertFalse(res["ok"])
        self.assertIn("email", res["error"].lower())

    def test_crear_anio_futuro_falla(self):
        from datetime import datetime
        futuro = datetime.now().year + 1
        res = mod_alumnos.crear({"dni": "40123456", "nombre": "A", "apellido": "B", "anio_ingreso": str(futuro)})
        self.assertFalse(res["ok"])

    def test_crear_anio_muy_antiguo_falla(self):
        res = mod_alumnos.crear({"dni": "40123456", "nombre": "A", "apellido": "B", "anio_ingreso": "1940"})
        self.assertFalse(res["ok"])

    # --- Obtener y Listar ---

    def test_obtener_existente(self):
        mod_alumnos.crear({"dni": "40123456", "nombre": "Juan", "apellido": "Perez"})
        res = mod_alumnos.obtener(1)
        self.assertTrue(res["ok"])
        self.assertEqual(res["dato"]["dni"], "40123456")

    def test_obtener_inexistente(self):
        res = mod_alumnos.obtener(999)
        self.assertFalse(res["ok"])

    def test_listar(self):
        mod_alumnos.crear({"dni": "11111111", "nombre": "A", "apellido": "B"})
        mod_alumnos.crear({"dni": "22222222", "nombre": "C", "apellido": "D"})
        res = mod_alumnos.listar()
        self.assertTrue(res["ok"])
        self.assertEqual(len(res["dato"]), 2)

    # --- Editar ---

    def test_editar_sin_cambiar_dni(self):
        """Editar nombre sin tocar DNI → ok."""
        mod_alumnos.crear({"dni": "40123456", "nombre": "Juan", "apellido": "Perez"})
        res = mod_alumnos.editar(1, {"nombre": "Juan Carlos"})
        self.assertTrue(res["ok"])
        self.assertEqual(res["dato"]["nombre"], "Juan Carlos")
        self.assertEqual(res["dato"]["dni"], "40123456")

    def test_editar_cambiando_dni_a_libre(self):
        mod_alumnos.crear({"dni": "40123456", "nombre": "A", "apellido": "B"})
        mod_alumnos.crear({"dni": "30987654", "nombre": "C", "apellido": "D"})
        res = mod_alumnos.editar(2, {"dni": "29876543"})
        self.assertTrue(res["ok"])
        self.assertEqual(res["dato"]["dni"], "29876543")

    def test_editar_cambiando_dni_a_existente_falla(self):
        mod_alumnos.crear({"dni": "40123456", "nombre": "A", "apellido": "B"})
        mod_alumnos.crear({"dni": "30987654", "nombre": "C", "apellido": "D"})
        res = mod_alumnos.editar(2, {"dni": "40123456"})
        self.assertFalse(res["ok"])
        self.assertIn("ya existe", res["error"])

    def test_editar_inexistente_falla(self):
        res = mod_alumnos.editar(999, {"nombre": "X"})
        self.assertFalse(res["ok"])

    # --- Eliminar ---

    def test_eliminar_sin_notas(self):
        mod_alumnos.crear({"dni": "40123456", "nombre": "Juan", "apellido": "Perez"})
        res = mod_alumnos.eliminar(1, confirmar=False)
        self.assertTrue(res["ok"])
        self.assertEqual(res["dato"]["notas_borradas"], 0)
        # Verificar que ya no está
        self.assertFalse(mod_alumnos.obtener(1)["ok"])

    def test_eliminar_con_notas_sin_confirmar_falla(self):
        """Si tiene notas y confirmar=False → no borra y avisa cuántas."""
        mod_alumnos.crear({"dni": "40123456", "nombre": "Juan", "apellido": "Perez"})
        # Agregar nota manualmente
        from academico.almacenamiento import cargar
        datos = cargar()["dato"]
        datos["ultimo_id"]["notas"] = 1
        datos["notas"].append({"id": 1, "id_alumno": 1, "id_materia": 1, "valor": 8, "tipo": "Parcial", "fecha": "2024-06-15"})
        guardar(datos)

        res = mod_alumnos.eliminar(1, confirmar=False)
        self.assertFalse(res["ok"])
        self.assertIn("1 nota", res["error"])
        self.assertEqual(res["notas_afectadas"], 1)
        # Alumno sigue existiendo
        self.assertTrue(mod_alumnos.obtener(1)["ok"])

    def test_eliminar_con_notas_con_confirmar_borra_todo(self):
        mod_alumnos.crear({"dni": "40123456", "nombre": "Juan", "apellido": "Perez"})
        from academico.almacenamiento import cargar
        datos = cargar()["dato"]
        datos["ultimo_id"]["notas"] = 1
        datos["notas"].append({"id": 1, "id_alumno": 1, "id_materia": 1, "valor": 8, "tipo": "Parcial", "fecha": "2024-06-15"})
        guardar(datos)

        res = mod_alumnos.eliminar(1, confirmar=True)
        self.assertTrue(res["ok"])
        self.assertEqual(res["dato"]["notas_borradas"], 1)
        # Alumno y nota ya no existen
        self.assertFalse(mod_alumnos.obtener(1)["ok"])
        datos = cargar()["dato"]
        self.assertEqual(len(datos["notas"]), 0)

    def test_eliminar_inexistente_falla(self):
        res = mod_alumnos.eliminar(999)
        self.assertFalse(res["ok"])


if __name__ == "__main__":
    unittest.main()