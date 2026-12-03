"""Тесты транслятора варианта №30: синтаксис и CLI."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from homework30.src.translator import TranslationError, translate

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class TranslatorTests(unittest.TestCase):
    """Проверять числа, строки, массивы, константы и ошибки."""

    def test_integer(self):
        self.assertEqual(translate("12"), 12)

    def test_negative_integer(self):
        self.assertEqual(translate("-12"), -12)

    def test_fraction(self):
        self.assertEqual(translate("3.5"), 3.5)

    def test_leading_dot(self):
        self.assertEqual(translate(".25"), 0.25)

    def test_trailing_dot(self):
        self.assertEqual(translate("2."), 2.0)

    def test_exponent(self):
        self.assertEqual(translate("-1.5e+2"), -150.0)

    def test_string(self):
        self.assertEqual(translate("'Привет'"), "Привет")

    def test_string_escape(self):
        self.assertEqual(translate(" 'it\\'s' ".strip()), "it's")

    def test_empty_list(self):
        self.assertEqual(translate("(list)"), [])

    def test_nested_list(self):
        self.assertEqual(translate("(list 1 (list 2 3))"), [1, [2, 3]])

    def test_comment(self):
        text = "! comment\n(list 2 ! more\n3)"
        self.assertEqual(translate(text), [2, 3])

    def test_constant_number(self):
        self.assertEqual(translate("const x = 7; ^[x]"), 7)

    def test_constant_list(self):
        self.assertEqual(translate("const a = (list 1 2); ^[a]"), [1, 2])

    def test_constant_reference_in_declaration(self):
        code = "const a = 4; const b = ^[a]; ^[b]"
        self.assertEqual(translate(code), 4)

    def test_unknown_constant(self):
        with self.assertRaisesRegex(TranslationError, "Неизвестная"):
            translate("^[missing]")

    def test_duplicate_constant(self):
        with self.assertRaisesRegex(TranslationError, "Повторное"):
            translate("const a = 1; const a = 2; ^[a]")

    def test_bad_identifier(self):
        with self.assertRaises(TranslationError):
            translate("const ABC = 1; 0")

    def test_missing_semicolon(self):
        with self.assertRaises(TranslationError):
            translate("const x = 1 ^[x]")

    def test_examples(self):
        expected = {
            "school.cfg": ["ИКБО-42-25", [3, 5, 4], 4],
            "shop.cfg": ["Болты", 120, [10, 20, 30]],
            "server.cfg": ["web-1", [8080, 8443], ["prod", 2]],
        }
        for name, result in expected.items():
            with self.subTest(example=name):
                content = (EXAMPLES / name).read_text(encoding="utf-8")
                self.assertEqual(translate(content), result)

    def test_cli_writes_json(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "result.json"
            completed = subprocess.run(
                [sys.executable, "-m", "homework30.src.main",
                 "--output", str(output)],
                input="(list 5 'ok')", text=True, capture_output=True,
                check=False, encoding="utf-8",
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            actual = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(actual, [5, "ok"])

    def test_cli_syntax_error(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "result.json"
            completed = subprocess.run(
                [sys.executable, "-m", "homework30.src.main",
                 "--output", str(output)],
                input="(list 1", text=True, capture_output=True,
                check=False, encoding="utf-8",
            )
            self.assertEqual(completed.returncode, 1)
            self.assertIn("Ошибка", completed.stderr)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
