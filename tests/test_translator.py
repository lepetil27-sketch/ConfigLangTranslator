"""Тесты транслятора (вариант 19)."""

import unittest
import xml.etree.ElementTree as ET

from lark.exceptions import LarkError

from src.grammar import create_parser
from src.translator import ConfigError
from src.translator import tree_to_root


def translate(text: str) -> ET.Element:
    """Транслирует текст конфигурации в XML."""
    tree = create_parser().parse(text)
    return tree_to_root(tree)


class TestValues(unittest.TestCase):
    """Тесты разбора всех видов значений."""

    def test_number(self):
        """Шестнадцатеричное число."""
        root = translate("speed: 0x1F")
        decl = root.find("decl")
        self.assertEqual(
            decl.get("name"), "speed"
        )
        self.assertEqual(
            decl.find("number").text, "0x1F"
        )

    def test_string(self):
        """Строка в одинарных кавычках."""
        root = translate("title: 'hello'")
        self.assertEqual(
            root.find("decl/string").text,
            "hello",
        )

    def test_array(self):
        """Массив значений."""
        root = translate("ids: #(0x1 'a')")
        array = root.find("decl/array")
        self.assertEqual(len(array), 2)

    def test_nested_array(self):
        """Вложенные массивы."""
        root = translate(
            "m: #(0x1 #(0x2 'x'))"
        )
        array = root.find("decl/array")
        self.assertEqual(array[1].tag, "array")

    def test_comments_ignored(self):
        """Одно- и многострочные комментарии."""
        text = (
            "C однострочный\n"
            "{{! многострочный\n"
            "комментарий }}\n"
            "a: 0x3"
        )
        root = translate(text)
        self.assertEqual(len(root), 1)


class TestEval(unittest.TestCase):
    """Тесты вычисления констант."""

    def test_eval_number(self):
        """Вычисление объявленной константы."""
        root = translate("a: 0x5\n[a]")
        self.assertEqual(
            root.find("eval/number").text,
            "0x5",
        )

    def test_undefined_constant(self):
        """Ошибка: константа не объявлена."""
        with self.assertRaises(ConfigError):
            translate("[missing]")


class TestSyntaxErrors(unittest.TestCase):
    """Тесты выявления синтаксических ошибок."""

    def test_decimal_number(self):
        """Десятичные числа запрещены."""
        with self.assertRaises(LarkError):
            translate("a: 123")

    def test_unclosed_array(self):
        """Незакрытый массив."""
        with self.assertRaises(LarkError):
            translate("a: #(0x1")

    def test_unclosed_string(self):
        """Незакрытая строка."""
        with self.assertRaises(LarkError):
            translate("a: 'abc")


if __name__ == "__main__":
    unittest.main()