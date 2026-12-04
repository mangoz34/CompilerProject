"""Run all Mini-LISP regression tests from a checkout."""

import unittest
from pathlib import Path

if __name__ == "__main__":
    tests = unittest.defaultTestLoader.discover(
        str(Path(__file__).resolve().parent / "tests")
    )
    result = unittest.TextTestRunner(verbosity=2).run(tests)
    raise SystemExit(0 if result.wasSuccessful() else 1)
