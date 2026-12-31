import ast
import json
import os
import re
import sys
import unittest
import zlib
from unittest.mock import MagicMock

gi_mock = MagicMock()
gi_mock.require_version = MagicMock()
sys.modules["gi"] = gi_mock
sys.modules["gi.repository"] = MagicMock()

REPO_ROOT = os.environ.get("CUBIC_REPO", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OVERLAY = os.path.join(REPO_ROOT, "src", "usr", "share", "cubic")
sys.path.insert(0, OVERLAY)

def leer(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


class TestEstructuraProyecto(unittest.TestCase):
    def test_archivos_python_existen(self):
        archivos = [
            "cubic/navigator.py",
            "cubic/constants.py",
            "cubic_wizard.py",
            "cubic/utilities/configuration.py",
            "cubic/utilities/constructor.py",
            "cubic/utilities/console.py",
            "cubic/utilities/displayer.py",
            "cubic/utilities/file_utilities.py",
            "cubic/utilities/files_tab.py",
            "cubic/utilities/files_tree.py",
            "cubic/utilities/i18n.py",
            "cubic/utilities/logger.py",
            "cubic/utilities/model.py",
            "cubic/utilities/processor.py",
            "cubic/utilities/progressor.py",
            "cubic/utilities/structures.py",
            "cubic/utilities/emulator.py",
            "cubic/utilities/iso_utilities.py",
       ]
        for rel in archivos:
            path = os.path.join(OVERLAY, rel)
            self.assertTrue(os.path.isfile(path)), f"Falta {rel}")

    def test_paginas_existen(self):
        paginas = [f for f in os.listdir(os.path.join(OVERLAY, "cubic", "pages")) if f.endswith(".py")]
        self.assertGreater(len(paginas), 15, f"Se esperaban >15 páginas, hay {len(paginas)}")

    def test_comandos_bash_existen(self):
        comandos_dir = os.path.join(OVERLAY, "commands")
        comandos = os.listdir(comandos_dir)
        self.assertGreater(len(comandos), 15)

    def test_archivos_ui_validos(self):
        import xml.etree.ElementTree as ET
        pages_dir = os.path.join(OVERLAY, "cubic", "pages")
        for f in os.listdir(pages_dir):
            if f.endswith(".ui"):
                ET.parse(os.path.join(pages_dir, f))
        ET.parse(os.path.join(OVERLAY, "cubic_wizard.ui"))


class TestCalculosUtilidades(unittest.TestCase):
    def test_hex_zlib_json_roundtrip(self):
        datos = {"version": 29, "name": "cubic-clean", "active": True}
        h = zlib.compress(json.dumps(datos).encode()).hex().upper()
        dec = json.loads(zlib.decompress(bytes.fromhex(h)).decode())
        self.assertEqual(dec, datos)

    def test_no_hay_errores_sintaxis_global(self):
        errores = []
        for root, dirs, files in os.walk(OVERLAY):
            for f in files:
                if f.endswith(".py"):
                    path = os.path.join(root, f)
                    try:
                        ast.parse(leer(path))
                    except SyntaxError as e:
                        errores.append(f"{path}:{e.lineno}")
                self.assertEqual(errores, [], f"Errores de sintaxis: {errores}")

class TestCalidadCodigo(unittest.TestCase):
    def _walk_py(self):
        for root, dirs, files in os.walk(OVERLAY):
            for f in files:
                if f.endswith(".py"):
                        yield os.path.join(root, f)

    def test_no_os_system(self):
        for path in self._walk_py():
            self.assertNotIn("os.system(", leer(path), f"os.system en {path}")

    def test_no_pickle(self):
        for path in self._walk_py():
            self.assertNotIn("pickle.", leer(path), f"pickle en {path}")

    def test_no_bare_except(self):
        for path in self._walk_py():
            for i, line in enumerate(leer(path).splitlines(), 1):
                if re.match(r"^except\sr*:", line.strip()):
                    self.fail(f"Bare except en {path}:{i}")

    def test_no_eq_none(self):
        for path in self._walk_py():
            for i, line in enumerate(leer(path).splitlines(), 1):
                if re.search(r"[=!]=\s*None\b", line):
                    self.fail(f"== None en {path}:{i}")


if __name__ == "__main__":
    unittest.main()
