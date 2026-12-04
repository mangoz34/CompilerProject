import subprocess
import sys
import unittest
from pathlib import Path

from mini_lisp import parse, run
from mini_lisp.errors import LispRuntimeError, LispSyntaxError

ROOT = Path(__file__).resolve().parent.parent

# Every program in data/ has an expected output or an expected error category.
OUTPUTS = {
    "02_1": "1 2 3 4",
    "02_1_hidden": "4 3 2 1",
    "02_2": "0 -123 456",
    "02_2_hidden": "654 0 -321",
    "03_1": "133 2 -1 -256",
    "03_1_hidden": "67 3 0 -520",
    "03_2": "1 0 9",
    "03_2_hidden": "3 0 6",
    "04_1": "#t #f #f #t #t #f #f #t",
    "04_1_hidden": "#f #t #f #t #t #f #t #f",
    "04_2": "#t #t #f",
    "04_2_hidden": "#t #f #t",
    "05_1": "1 2",
    "05_1_hidden": "2 1",
    "05_2": "6 1",
    "05_2_hidden": "30240 2",
    "06_1": "1 6",
    "06_1_hidden": "8 1",
    "06_2": "26",
    "06_2_hidden": "6",
    "07_1": "4 9",
    "07_1_hidden": "2 1",
    "07_2": "610 0",
    "07_2_hidden": "0 10",
    "08_1": "91",
    "08_1_hidden": "20",
    "08_2": "3",
    "08_2_hidden": "6",
    "b1_1": "2 6 24 3628800 1 2 5 55 6765",
    "b1_1_hidden": "39916800 479001600 6227020800 87178291200 1 3 8 89 10946",
    "b1_2": "4 2 27",
    "b1_2_hidden": "5 7 55",
    "b3_1": "25",
    "b3_1_hidden": "136",
    "b3_2": "9 8",
    "b3_2_hidden": "5 5",
    "b4_1": "11",
    "b4_1_hidden": "15",
    "b4_2": "9",
    "b4_2_hidden": "10",
}
SYNTAX_ERRORS = {"01_1", "01_1_hidden", "01_2", "01_2_hidden"}
TYPE_ERRORS = {"b2_1", "b2_1_hidden", "b2_2", "b2_2_hidden"}


class InterpreterTests(unittest.TestCase):
    def test_archived_programs(self):
        samples = sorted((ROOT / "data").glob("*.lsp"))
        self.assertEqual(
            {sample.stem for sample in samples},
            OUTPUTS.keys() | SYNTAX_ERRORS | TYPE_ERRORS,
        )
        for sample in samples:
            with self.subTest(program=sample.name):
                source = sample.read_bytes().decode("utf-8")
                printed = []
                if sample.stem in SYNTAX_ERRORS:
                    with self.assertRaises(LispSyntaxError):
                        run(source, output=printed.append)
                elif sample.stem in TYPE_ERRORS:
                    with self.assertRaisesRegex(
                        LispRuntimeError, "expects integer, got boolean"
                    ):
                        run(source, output=printed.append)
                else:
                    run(source, output=printed.append)
                    self.assertEqual(printed, OUTPUTS[sample.stem].split())

    def test_parse_is_separate_from_evaluation(self):
        self.assertEqual(len(parse("(print-num missing)")), 1)
        printed = []
        with self.assertRaises(LispSyntaxError):
            run("(print-num 1)\n(print-num", output=printed.append)
        self.assertEqual(printed, [])

    def test_each_run_has_fresh_bindings_and_line_numbers(self):
        run("(define x 5)")
        with self.assertRaisesRegex(LispRuntimeError, "undefined name 'x'") as error:
            run("(print-num x)")
        self.assertEqual(error.exception.line, 1)

    def test_if_evaluates_only_the_selected_branch(self):
        printed = []
        run("(print-num (if #t 7 (/ 1 0)))", output=printed.append)
        self.assertEqual(printed, ["7"])

    def test_nested_expression_precedence_and_floor_division(self):
        output = []
        run(
            "(print-num (* (+ 1 2) 4)) (print-num (/ -3 2)) (print-num (mod -3 2))",
            output=output.append,
        )
        self.assertEqual(output, ["12", "-2", "1"])

    def test_function_arity_and_parameter_errors(self):
        with self.assertRaisesRegex(LispRuntimeError, "expects 1 argument"):
            run("((fun (x) x))")
        with self.assertRaisesRegex(LispSyntaxError, "parameters must be unique"):
            parse("(fun (x x) x)")

    def test_keyword_prefix_and_identifier_digits(self):
        output = []
        run("(define if-only1 4) (print-num if-only1)", output=output.append)
        self.assertEqual(output, ["4"])


class CommandLineTests(unittest.TestCase):
    def test_module_reads_standard_input(self):
        result = subprocess.run(
            [sys.executable, "-m", "mini_lisp"],
            cwd=ROOT,
            input="(print-bool (= 2 2 2))\n",
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(result.stdout, "#t\n")
        self.assertEqual(result.stderr, "")

    def test_root_script_accepts_file(self):
        result = subprocess.run(
            [sys.executable, "main.py", "data/08_1.lsp"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(result.stdout, "91\n")

    def test_diagnostics_use_stderr_and_source_line(self):
        result = subprocess.run(
            [sys.executable, "-m", "mini_lisp"],
            cwd=ROOT,
            input="\n(print-num (/ 1 0))\n",
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertIn("<stdin>:2: runtime error:", result.stderr)
