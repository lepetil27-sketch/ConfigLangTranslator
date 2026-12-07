"""Грамматика учебного конфигурационного языка.

Вариант 19 домашней работы (РТУ МИРЭА).
Применяется специализированный инструмент
синтаксического разбора lark (LALR).
"""

from lark import Lark

GRAMMAR = r"""
    start: statement*

    statement: decl
             | eval_stmt

    decl: NAME ":" value
    eval_stmt: "[" NAME "]"

    value: HEX
         | SSTRING
         | array

    array: "#(" value* ")"

    NAME: /[_a-z]+/
    HEX: /0[xX][0-9a-fA-F]+/
    SSTRING: /'[^']*'/

    LINE_COMMENT: /C[^\n]*/
    BLOCK_COMMENT: /\{\{![\s\S]*?\}\}/

    %ignore LINE_COMMENT
    %ignore BLOCK_COMMENT
    %ignore /[ \t\r\n]+/
"""


def create_parser() -> Lark:
    """Создаёт парсер конфигурационного языка."""
    return Lark(GRAMMAR, parser="lalr")