"""PLY lexer and grammar for Mini-LISP."""

from ply.lex import lex
from ply.yacc import yacc

from .errors import LispSyntaxError
from .nodes import (
    Call,
    Conditional,
    Definition,
    Function,
    Literal,
    Name,
    Operation,
    Print,
    Statement,
)

KEYWORDS = {
    "define": "DEFINE",
    "fun": "FUN",
    "if": "IF",
    "print-num": "PRINT",
    "print-bool": "PRINT",
    "and": "OPERATOR",
    "or": "OPERATOR",
    "not": "OPERATOR",
    "mod": "OPERATOR",
}
FIXED_ARITY = {"-": 2, "/": 2, "mod": 2, "<": 2, ">": 2, "not": 1}

tokens = (
    "LEFT",
    "RIGHT",
    "NUMBER",
    "BOOLEAN",
    "NAME",
    "OPERATOR",
    "DEFINE",
    "FUN",
    "IF",
    "PRINT",
)
t_LEFT = r"\("
t_RIGHT = r"\)"
t_ignore = " \t"


def t_newline(token):
    r"\r\n|\r|\n"
    token.lexer.lineno += 1


def t_NUMBER(token):
    r"-?[0-9]+(?=[\s()]|$)"
    try:
        token.value = int(token.value)
    except ValueError as exc:
        raise LispSyntaxError("integer literal is too large", token.lineno) from exc
    return token


def t_BOOLEAN(token):
    r"\#[tf](?=[\s()]|$)"
    token.value = token.value == "#t"
    return token


def t_NAME(token):
    r"[A-Za-z][A-Za-z0-9-]*"
    token.type = KEYWORDS.get(token.value, "NAME")
    return token


def t_OPERATOR(token):
    r"[+*/<>=-](?=[\s()]|$)"
    return token


def t_error(token):
    raise LispSyntaxError(f"unexpected character {token.value[0]!r}", token.lineno)


def p_program(rule):
    """program : statements"""
    rule[0] = tuple(rule[1])


def p_statements_first(rule):
    """statements : statement"""
    rule[0] = [rule[1]]


def p_statements_append(rule):
    """statements : statements statement"""
    rule[1].append(rule[2])
    rule[0] = rule[1]


def p_statement(rule):
    """statement : definition
    | expression"""
    rule[0] = rule[1]


def p_statement_print(rule):
    """statement : LEFT PRINT expression RIGHT"""
    rule[0] = Print(rule.lineno(2), rule[2], rule[3])


def p_definition(rule):
    """definition : LEFT DEFINE NAME expression RIGHT"""
    rule[0] = Definition(rule.lineno(2), rule[3], rule[4])


def p_expression_literal(rule):
    """expression : NUMBER
    | BOOLEAN"""
    rule[0] = Literal(rule.lineno(1), rule[1])


def p_expression_name(rule):
    """expression : NAME"""
    rule[0] = Name(rule.lineno(1), rule[1])


def p_expression_operation(rule):
    """expression : LEFT OPERATOR expressions RIGHT"""
    name, operands = rule[2], rule[3]
    arity = FIXED_ARITY.get(name)
    line = rule.lineno(2)
    if arity is not None and len(operands) != arity:
        raise LispSyntaxError(
            f"{name} expects {arity} operand(s), got {len(operands)}", line
        )
    if not operands:
        raise LispSyntaxError(f"{name} expects at least one operand", line)
    rule[0] = Operation(line, name, tuple(operands))


def p_expression_if(rule):
    """expression : LEFT IF expression expression expression RIGHT"""
    rule[0] = Conditional(rule.lineno(2), rule[3], rule[4], rule[5])


def p_expression_function(rule):
    """expression : LEFT FUN LEFT parameters RIGHT definitions expression RIGHT"""
    parameters = rule[4]
    if len(parameters) != len(set(parameters)):
        raise LispSyntaxError("function parameters must be unique", rule.lineno(2))
    rule[0] = Function(rule.lineno(2), tuple(parameters), tuple(rule[6]), rule[7])


def p_expression_call(rule):
    """expression : LEFT expression expressions RIGHT"""
    rule[0] = Call(rule.lineno(1), rule[2], tuple(rule[3]))


def p_empty_lists(rule):
    """expressions :
    parameters :
    definitions :"""
    rule[0] = []


def p_append_to_list(rule):
    """expressions : expressions expression
    parameters : parameters NAME
    definitions : definitions definition"""
    rule[1].append(rule[2])
    rule[0] = rule[1]


def p_error(token):
    if token is None:
        raise LispSyntaxError("unexpected end of input")
    raise LispSyntaxError(f"unexpected token {token.value!r}", token.lineno)


_LEXER = lex()


def parse(source: str) -> tuple[Statement, ...]:
    """Parse a complete program before any statements are evaluated."""
    lexer = _LEXER.clone()
    lexer.lineno = 1
    return yacc(start="program", debug=False).parse(source, lexer=lexer)
