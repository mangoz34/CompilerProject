"""Evaluate syntax nodes in lexical environments."""

from __future__ import annotations

import operator
from collections.abc import Callable
from dataclasses import dataclass
from math import prod

from .errors import LispRuntimeError
from .nodes import (
    Call,
    Conditional,
    Definition,
    Function,
    Literal,
    Name,
    Operation,
    Print,
)
from .syntax import parse

BINARY_OPERATORS = {
    "-": operator.sub,
    "/": operator.floordiv,
    "mod": operator.mod,
    "<": operator.lt,
    ">": operator.gt,
}
BOOLEAN_OPERATORS = {"and", "or", "not"}


class Environment:
    def __init__(self, parent: Environment | None = None):
        self.parent = parent
        self.bindings: dict[str, Value] = {}

    def lookup(self, reference: Name) -> Value:
        environment = self
        while environment is not None:
            if reference.text in environment.bindings:
                return environment.bindings[reference.text]
            environment = environment.parent
        raise LispRuntimeError(f"undefined name {reference.text!r}", reference.line)


@dataclass(frozen=True)
class Closure:
    function: Function
    environment: Environment


Value = int | bool | Closure
TYPE_NAMES = {bool: "boolean", int: "integer", Closure: "function"}


def require_type(value, expected, context, line):
    if type(value) is not expected:
        raise LispRuntimeError(
            f"{context} expects {TYPE_NAMES[expected]}, got {TYPE_NAMES[type(value)]}",
            line,
        )
    return value


def apply_operation(operation, environment):
    name = operation.operator
    expected = bool if name in BOOLEAN_OPERATORS else int
    values = [
        require_type(evaluate(argument, environment), expected, name, operation.line)
        for argument in operation.arguments
    ]
    if name == "+":
        return sum(values)
    if name == "*":
        return prod(values)
    if name == "=":
        return all(value == values[0] for value in values[1:])
    if name == "and":
        return all(values)
    if name == "or":
        return any(values)
    if name == "not":
        return not values[0]
    try:
        return BINARY_OPERATORS[name](*values)
    except ZeroDivisionError as exc:
        raise LispRuntimeError(
            f"{name} cannot use zero as its divisor", operation.line
        ) from exc


def call_function(call, environment):
    closure = require_type(
        evaluate(call.function, environment), Closure, "call", call.line
    )
    function = closure.function
    expected, actual = len(function.parameters), len(call.arguments)
    if expected != actual:
        raise LispRuntimeError(
            f"function expects {expected} argument(s), got {actual}", call.line
        )

    local = Environment(closure.environment)
    local.bindings.update(
        (name, evaluate(argument, environment))
        for name, argument in zip(function.parameters, call.arguments, strict=True)
    )
    for definition in function.definitions:
        bind(definition, local)
    return evaluate(function.body, local)


def evaluate(expression, environment):
    match expression:
        case Literal(value=value):
            return value
        case Name():
            return environment.lookup(expression)
        case Operation():
            return apply_operation(expression, environment)
        case Conditional(
            line=line, condition=test, consequent=consequent, alternative=alternative
        ):
            condition = require_type(evaluate(test, environment), bool, "if", line)
            return evaluate(consequent if condition else alternative, environment)
        case Function():
            return Closure(expression, environment)
        case Call():
            return call_function(expression, environment)
    raise TypeError(f"unexpected AST node {type(expression).__name__}")


def bind(definition, environment):
    environment.bindings[definition.name] = evaluate(definition.value, environment)


def run(source: str, *, output: Callable[[str], None] = print) -> None:
    """Execute a program in a fresh environment, sending each printed line to output."""
    program = parse(source)
    environment = Environment()
    for statement in program:
        if isinstance(statement, Definition):
            bind(statement, environment)
        elif isinstance(statement, Print):
            value = evaluate(statement.argument, environment)
            expected = bool if statement.operator == "print-bool" else int
            require_type(value, expected, statement.operator, statement.line)
            if expected is bool:
                output("#t" if value else "#f")
            else:
                output(str(value))
        else:
            evaluate(statement, environment)
