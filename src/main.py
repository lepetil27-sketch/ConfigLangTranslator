"""CLI транслятора учебного языка.

Вход: stdin. Выход: XML-файл по ключу -o.
"""

import argparse
import sys
import xml.etree.ElementTree as ET

from lark.exceptions import LarkError

from src.grammar import create_parser
from src.translator import ConfigError
from src.translator import tree_to_root


def parse_args() -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        description="Транслятор учебного "
                    "конфигурационного языка "
                    "в XML (вариант 19)"
    )
    parser.add_argument(
        "-o",
        "--output",
        required=True,
        help="путь к выходному XML-файлу",
    )
    return parser.parse_args()


def main() -> int:
    """Точка входа: читает stdin, пишет XML."""
    args = parse_args()
    text = sys.stdin.read()
    try:
        tree = create_parser().parse(text)
        root = tree_to_root(tree)
    except LarkError as exc:
        print(
            f"Синтаксическая ошибка: {exc}",
            file=sys.stderr,
        )
        return 1
    except ConfigError as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1
    _write_xml(root, args.output)
    print(f"XML записан в файл: {args.output}")
    return 0


def _write_xml(root: ET.Element,
               path: str) -> None:
    """Записывает дерево XML в файл."""
    ET.indent(root)
    tree = ET.ElementTree(root)
    with open(path, "wb") as handle:
        tree.write(
            handle,
            encoding="utf-8",
            xml_declaration=True,
        )


if __name__ == "__main__":
    sys.exit(main())