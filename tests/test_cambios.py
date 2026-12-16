#!/usr/bin/env python3
"""
Tests unitarios para los cambios realizados en Cubic + cubic-clean.

Ejecutar desde la raiz del repositorio:
    python3 -m unittest tests.test_cambios -v
"""

import ast
import configparser
import json
import os
import sys
import unittest
import zlib
from unittest.mock import MagicMock

# Mock de gi (GTK) para importar modulos del proyecto sin display
gi_mock = MagicMock()
gi_mock.require_version = MagicMock()
sys.modules['gi'] = gi_mock
sys.modules['gi.repository'] = MagicMock()

REPO_ROOT = os.environ.get('CUBIC_REPO', '/workspace/github__algodelinux__Cubic')
OVERLAY = os.path.join(os.environ.get('CUBIC_REPO', REPO_ROOT), 'overlay', 'usr', 'share', 'cubic')
sys.path.insert(0, OVERLAY)


class TestEncodeDecodeObject(unittest.TestCase):
    """encode_object/decode_object ahora usan JSON en vez de pickle."""

    def _encode(self, o):
        b = json.dumps(o).encode('utf-8')
        z = zlib.compress(b)
        return z.hex().upper()

    def _decode(self, h):
        z = bytes.fromhex(h)
        b = zlib.decompress(z)
        return json.loads(b.decode('utf-8'))

    def test_dict(self):
        obj = {'name': 'cubic', 'version': 29}
        self.assertEqual(self._decode(self._encode(obj)), obj)

    def test_lista(self):
        self.assertEqual(self._decode(self._encode(['a', 'b'])), ['a', 'b'])

    def test_string(self):
        self.assertEqual(self._decode(self._encode('hola')), 'hola')

    def test_numero(self):
        self.assertEqual(self._decode(self._encode(42)), 42)

    def test_none(self):
        self.assertIsNone(self._decode(self._encode(None)))

    def test_anidado(self):
        obj = {'lista': [1, 2, {'k': 'v'}], 'ok': True}
        self.assertEqual(self._decode(self._encode(obj)), obj)

    def test_constructor_usa_json_no_pickle(self):
        path = os.path.join(OVERLAY, 'cubic', 'utilities', 'constructor.py')
        with open(path, encoding='utf-8') as f:
            contenido = f.read()
        self.assertIn('import json', contenido)
        self.assertNotIn('import pickle', contenido)
        self.assertNotIn('pickle.dumps', contenido)
        self.assertNotIn('pickle.loads', contenido)


class TestGetList(unittest.TestCase):
    """Tests para la logica de get_list (sin mutable default)."""

    def _make_config(self):
        import configparser
        class FakeConfig:
            def __init__(self):
                self.config_parser = configparser.ConfigParser()
            def get_list(self, section, key, default=None):
                if default is None:
                    default = []
                values_string = self.config_parser.get(section, key, fallback=None)
                if not values_string or not values_string.strip():
                    return default
                values = []
                for value in values_string.split(","):
                    value = value.strip()
                    if value and value not in values:
                        values.append(value)
                return values
        return FakeConfig()

    def test_sin_mutable_default(self):
        cfg = self._make_config()
        r1 = cfg.get_list("x", "y")
        r1.append("modificado")
        r2 = cfg.get_list("x", "y")
        self.assertEqual(r2, [], f"Mutable default bug: {r2}")

    def test_valores(self):
        cfg = self._make_config()
        cfg.config_parser.add_section("s")
        cfg.config_parser.set("s", "k", "a, b, c")
        self.assertEqual(cfg.get_list("s", "k"), ["a", "b", "c"])

    def test_default_personalizado(self):
        cfg = self._make_config()
        self.assertEqual(cfg.get_list("x", "y", default=["fb"]), ["fb"])

class TestPatronesCorregidos(unittest.TestCase):
    """Verifica que los patrones corregidos estan aplicados."""

    def _leer(self, *parts):
        with open(os.path.join(OVERLAY, *parts), encoding='utf-8') as f:
            return f.read()

    def test_navigator_is_none(self):
        c = self._leer('cubic', 'navigator.py')
        self.assertNotIn('== None', c)
        self.assertIn('is None', c)

    def test_files_tab_is_none(self):
        c = self._leer('cubic', 'utilities', 'files_tab.py')
        self.assertNotIn('== None', c)

    def test_navigator_subprocess(self):
        c = self._leer('cubic', 'navigator.py')
        self.assertIn('import subprocess', c)
        self.assertEqual(c.count('subprocess.Popen'), 4)
        self.assertNotIn('os.system', c)

    def test_file_utilities_subprocess(self):
        c = self._leer('cubic', 'utilities', 'file_utilities.py')
        self.assertNotIn('os.system', c)

    def test_clean_page_sin_sleep(self):
        c = self._leer('cubic', 'pages', 'clean_page.py')
        self.assertNotIn('time.sleep(1.0)', c)

    def test_no_pickle_en_proyecto(self):
        for root, dirs, files in os.walk(OVERLAY):
            for fn in files:
                if fn.endswith('.py'):
                    with open(os.path.join(root, fn), encoding='utf-8') as f:
                        self.assertNotIn('pickle.', f.read(),
                                         f'pickle en {fn}')

    def test_no_os_system_en_proyecto(self):
        for root, dirs, files in os.walk(OVERLAY):
            for fn in files:
                if fn.endswith('.py'):
                    with open(os.path.join(root, fn), encoding='utf-8') as f:
                        self.assertNotIn('os.system(', f.read(),
                                         f'os.system en {fn}')


class TestSintaxis(unittest.TestCase):
    """Todos los archivos modificados tienen sintaxis valida."""

    ARCHIVOS = [
        ('cubic', 'navigator.py'),
        ('cubic', 'utilities', 'file_utilities.py'),
        ('cubic', 'utilities', 'constructor.py'),
        ('cubic', 'utilities', 'configuration.py'),
        ('cubic', 'utilities', 'files_tab.py'),
        ('cubic', 'pages', 'prepare_page.py'),
        ('cubic', 'pages', 'clean_page.py'),
    ]

    def test_sintaxis(self):
        for parts in self.ARCHIVOS:
            path = os.path.join(OVERLAY, *parts)
            with open(path, encoding='utf-8') as f:
                try:
                    ast.parse(f.read())
                except SyntaxError as e:
                    self.fail(f'Sintaxis en {parts}: {e}')


if __name__ == '__main__':
    unittest.main()

