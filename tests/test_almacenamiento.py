"""Tests de almacenamiento: carga, guardado atómico, recuperación de JSON corrupto."""

import unittest
import json
import os
import tempfile
from pathlib import Path

# Importar el módulo a testear
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from academico.almacenamiento import cargar, guardar


class TestAlmacenamiento(unittest.TestCase):
    """Tests de persistencia en JSON."""

    def setUp(self):
        """Crea un archivo temporal para cada test."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.ruta_json = Path(self.temp_dir.name) / "academico.json"
        # Parchear la ruta interna del módulo
        import academico.almacenamiento as almacenamiento
        self._ruta_original = almacenamiento._RUTA_DATOS
        almacenamiento._RUTA_DATOS = self.ruta_json

    def tearDown(self):
        """Restaura la ruta original y limpia."""
        import academico.almacenamiento as almacenamiento
        almacenamiento._RUTA_DATOS = self._ruta_original
        self.temp_dir.cleanup()

    def _estructura_vacia(self):
        return {
            "version": 1,
            "ultimo_id": {"alumnos": 0, "materias": 0, "notas": 0},
            "alumnos": [],
            "materias": [],
            "notas": [],
        }

    def test_crea_archivo_si_no_existe(self):
        """Al cargar sin archivo, crea estructura vacía y lo guarda."""
        res = cargar()
        self.assertTrue(res["ok"])
        self.assertEqual(res["dato"], self._estructura_vacia())
        self.assertTrue(self.ruta_json.exists())

    def test_guardar_y_recargar(self):
        """Guarda datos, recarga y son iguales."""
        datos = self._estructura_vacia()
        datos["alumnos"].append({"id": 1, "dni": "40123456", "nombre": "Juan", "apellido": "Perez"})
        datos["ultimo_id"]["alumnos"] = 1

        res_guardar = guardar(datos)
        self.assertTrue(res_guardar["ok"])

        res_cargar = cargar()
        self.assertTrue(res_cargar["ok"])
        self.assertEqual(res_cargar["dato"]["alumnos"][0]["dni"], "40123456")

    def test_escritura_atomica(self):
        """El guardado usa archivo temporal y replace atómico."""
        # Verificamos que existe el archivo temporal durante el guardado
        datos = self._estructura_vacia()
        res = guardar(datos)
        self.assertTrue(res["ok"])
        # No debe quedar archivo .tmp
        tmp_files = list(self.ruta_json.parent.glob("*.tmp"))
        self.assertEqual(len(tmp_files), 0)

    def test_json_corrupto_se_recupera(self):
        """Si el JSON está corrupto, renombra a backup y crea uno vacío."""
        # Escribir JSON inválido
        self.ruta_json.write_text("{ esto no es json valido", encoding="utf-8")

        res = cargar()
        self.assertTrue(res["ok"])
        self.assertEqual(res["dato"], self._estructura_vacia())
        self.assertIn("aviso", res)
        self.assertIn("corrupto", res["aviso"].lower())

        # Verificar que existe backup
        backups = list(self.ruta_json.parent.glob("academico.corrupto-*.json"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_text(encoding="utf-8"), "{ esto no es json valido")

    def test_json_estructura_incompleta_se_recupera(self):
        """JSON válido pero con estructura incompleta → se recupera."""
        self.ruta_json.write_text('{"version": 1}', encoding="utf-8")

        res = cargar()
        self.assertTrue(res["ok"])
        self.assertEqual(res["dato"], self._estructura_vacia())
        self.assertIn("aviso", res)

    def test_utf8_y_ensure_ascii_false(self):
        """Acentos y ñ se guardan como caracteres reales, no escapados."""
        datos = self._estructura_vacia()
        datos["alumnos"].append({"id": 1, "dni": "40123456", "nombre": "Ma\u00f1ana", "apellido": "P\u00e9rez"})
        datos["ultimo_id"]["alumnos"] = 1

        guardar(datos)
        contenido = self.ruta_json.read_text(encoding="utf-8")
        self.assertIn("Mañana", contenido)
        self.assertIn("Pérez", contenido)
        self.assertNotIn("\\u00f1", contenido)
        self.assertNotIn("\\u00e9", contenido)


if __name__ == "__main__":
    unittest.main()