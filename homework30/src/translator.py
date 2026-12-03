"""Разбор учебного конфигурационного языка посредством Lark."""

import ast

from lark import Lark
from lark.exceptions import LarkError, UnexpectedInput


GRAMMAR = r"""
start: declaration* value

declaration: "const" NAME "=" value ";"

?value: NUMBER             -> number
      | STRING             -> string
      | list_value
      | "^[" NAME "]"     -> reference

list_value: "(" "list" value* ")"

NAME: /[a-z][a-z0-9_]*/
NUMBER: /-?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?/
STRING: /'(?:\\.|[^'\\])*'/
COMMENT: /![^\n]*/

%import common.WS
%ignore WS
%ignore COMMENT
"""

PARSER = Lark(GRAMMAR, parser="lalr", propagate_positions=True)


class TranslationError(ValueError):
    """Ошибка синтаксиса или использования констант."""


def evaluate(node, constants):
    """Вычислить узел дерева разбора, используя таблицу констант."""
    if node.data == "number":
        value = str(node.children[0])
        return float(value) if any(c in value for c in ".eE") else int(value)
    if node.data == "string":
        return ast.literal_eval(str(node.children[0]))
    if node.data == "reference":
        name = str(node.children[0])
        if name not in constants:
            raise TranslationError(f"Неизвестная константа: {name}")
        return constants[name]
    if node.data == "list_value":
        return [evaluate(child, constants) for child in node.children]
    raise TranslationError(f"Неподдерживаемая конструкция: {node.data}")


def translate(text):
    """Преобразовать текст конфигурации в числа, строки и списки Python."""
    try:
        tree = PARSER.parse(text)
    except UnexpectedInput as error:
        raise TranslationError(
            f"Синтаксическая ошибка: строка {error.line}, "
            f"столбец {error.column}"
        ) from error
    except LarkError as error:
        raise TranslationError(f"Ошибка разбора: {error}") from error

    constants = {}
    for statement in tree.children[:-1]:
        name = str(statement.children[0])
        if name in constants:
            raise TranslationError(f"Повторное объявление константы: {name}")
        constants[name] = evaluate(statement.children[1], constants)
    return evaluate(tree.children[-1], constants)
