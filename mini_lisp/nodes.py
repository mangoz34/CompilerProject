"""Syntax nodes shared by the parser and interpreter."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Node:
    line: int


@dataclass(frozen=True)
class Literal(Node):
    value: int | bool


@dataclass(frozen=True)
class Name(Node):
    text: str


@dataclass(frozen=True)
class Operation(Node):
    operator: str
    arguments: tuple[Expression, ...]


@dataclass(frozen=True)
class Conditional(Node):
    condition: Expression
    consequent: Expression
    alternative: Expression


@dataclass(frozen=True)
class Function(Node):
    parameters: tuple[str, ...]
    definitions: tuple[Definition, ...]
    body: Expression


@dataclass(frozen=True)
class Call(Node):
    function: Expression
    arguments: tuple[Expression, ...]


@dataclass(frozen=True)
class Definition(Node):
    name: str
    value: Expression


@dataclass(frozen=True)
class Print(Node):
    operator: str
    argument: Expression


Expression = Literal | Name | Operation | Conditional | Function | Call
Statement = Expression | Definition | Print
