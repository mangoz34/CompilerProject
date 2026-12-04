"""Run a Mini-LISP program from a source file or standard input."""

import argparse
import sys
from pathlib import Path

from .errors import LispError, LispSyntaxError
from .interpreter import run


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "file", nargs="?", default="-", help="Source path, or - for stdin."
    )
    args = parser.parse_args(argv)
    name = "<stdin>" if args.file == "-" else args.file
    try:
        source = (
            sys.stdin.read()
            if args.file == "-"
            else Path(args.file).read_text(encoding="utf-8")
        )
        run(source)
    except LispError as exc:
        category = (
            "syntax error" if isinstance(exc, LispSyntaxError) else "runtime error"
        )
        location = name if exc.line is None else f"{name}:{exc.line}"
        print(f"{location}: {category}: {exc}", file=sys.stderr)
        return 1
    except (OSError, UnicodeError, RecursionError) as exc:
        print(f"{name}: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
