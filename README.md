# Mini-LISP Interpreter

A Python interpreter for a Mini-LISP dialect, built for a compiler course with [PLY](https://github.com/dabeaz/ply). It parses source into an abstract syntax tree and evaluates that tree in lexical environments. The language supports integer and Boolean expressions, conditionals, definitions, and first-class functions.

## Quick start

Use Python 3.10 or newer. The repository includes PLY, so no installation step is required.

```bash
git clone https://github.com/mangoz34/CompilerProject.git
cd CompilerProject
python -m mini_lisp data/08_1.lsp
```

This prints `91`. You can also run a program from standard input. Running `python main.py` accepts the same arguments.

```bash
python -m mini_lisp <<'LISP'
(define add-to (fun (x) (fun (y) (+ x y))))
(define add10 (add-to 10))
(print-num (add10 5))
LISP
```

The example prints `15`. Program output goes to standard output. Syntax errors, undefined names, type errors, incorrect function arity, and division by zero are reported on standard error with a nonzero exit status.

## Language

| Form | Examples |
| --- | --- |
| Literals and names | `-123`, `#t`, `#f`, `add-to` |
| Arithmetic and comparison | `(+ 1 2 3)`, `(* 2 3)`, `(- 8 3)`, `(/ 8 3)`, `(mod 8 3)`, `(< 1 2)`, `(> 8 3)`, `(= 4 4)` |
| Boolean operators | `(and #t #f)`, `(or #t #f)`, `(not #f)` |
| Conditional | `(if #t 1 2)` |
| Definition and printing | `(define x 7)`, `(print-num x)`, `(print-bool #t)` |
| Functions and calls | `(fun (x) (+ x 1))`, `((fun (x) (+ x 1)) 3)`, `(g)` for a zero-argument function |

Operations are prefix expressions. Division rounds down and `mod` uses the corresponding remainder. Numeric operators require integers and Boolean operators require Booleans. `if` evaluates only its selected branch. Functions capture their lexical environment and may contain local definitions before the final expression. This supports recursion, closures, and passing functions as arguments.

## Project layout

| Path | Purpose |
| --- | --- |
| [`mini_lisp/syntax.py`](mini_lisp/syntax.py) | PLY token rules and grammar |
| [`mini_lisp/nodes.py`](mini_lisp/nodes.py) | Abstract syntax tree |
| [`mini_lisp/interpreter.py`](mini_lisp/interpreter.py) | Evaluation, scopes, and function calls |
| [`mini_lisp/__main__.py`](mini_lisp/__main__.py) | File and stdin CLI |
| [`data/`](data/) | Original course programs |
| [`tests/`](tests/) | Regression tests for CLI behavior and all 48 original programs |
| [`ply/`](ply/) | Vendored PLY source with upstream copyright and license notices |

For Python callers, `mini_lisp.parse(source)` returns the AST without running the program. Use `mini_lisp.run(source, output=callback)` to execute a program in a fresh environment and collect each printed line.

## Development

```bash
python -m pip install ruff==0.17.6
ruff check mini_lisp main.py script.py tests
ruff format --check mini_lisp main.py script.py tests
python -m unittest discover -s tests -v
```

`python script.py` also runs the regression suite. See [CONTRIBUTING.md](CONTRIBUTING.md) for commit conventions.
