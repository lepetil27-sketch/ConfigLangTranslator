"""Преобразование дерева разбора в XML.

Объявления констант попадают в элементы
<decl>, вычисления — в элементы <eval>.
"""

import xml.etree.ElementTree as ET

from lark import Tree


class ConfigError(Exception):
    """Семантическая ошибка конфигурации."""


def tree_to_root(tree: Tree) -> ET.Element:
    """Строит корень XML из дерева разбора.

    Args:
        tree: дерево разбора lark.

    Returns:
        Корневой элемент <config>.

    Raises:
        ConfigError: если константа не задана.
    """
    root = ET.Element("config")
    constants: dict = {}
    for statement in tree.children:
        _apply_statement(root, statement, constants)
    return root


def _apply_statement(root: ET.Element,
                     statement: Tree,
                     constants: dict) -> None:
    """Применяет один оператор к XML."""
    node = statement.children[0]
    if node.data == "decl":
        _apply_decl(root, node, constants)
    else:
        _apply_eval(root, node, constants)


def _apply_decl(root: ET.Element,
                node: Tree,
                constants: dict) -> None:
    """Обрабатывает объявление константы."""
    name = str(node.children[0])
    value = _to_value(node.children[1])
    constants[name] = value
    element = ET.SubElement(root, "decl")
    element.set("name", name)
    element.append(_value_to_xml(value))


def _apply_eval(root: ET.Element,
                node: Tree,
                constants: dict) -> None:
    """Обрабатывает вычисление константы."""
    name = str(node.children[0])
    if name not in constants:
        raise ConfigError(
            f"Не объявлена константа: {name}"
        )
    element = ET.SubElement(root, "eval")
    element.set("name", name)
    element.append(
        _value_to_xml(constants[name])
    )


def _to_value(node: Tree) -> tuple:
    """Преобразует узел значения в объект."""
    child = node.children[0]
    if isinstance(child, Tree):
        return ("array", [
            _to_value(i) for i in child.children
        ])
    if child.type == "HEX":
        return ("number", str(child))
    return ("string", str(child)[1:-1])


def _value_to_xml(value: tuple) -> ET.Element:
    """Строит XML-элемент значения."""
    kind, payload = value
    if kind == "array":
        element = ET.Element("array")
        for item in payload:
            element.append(_value_to_xml(item))
        return element
    element = ET.Element(kind)
    element.text = payload
    return element