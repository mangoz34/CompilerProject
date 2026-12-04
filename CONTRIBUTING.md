# Contributing

Create a branch from `main` and keep related changes together. Run the [development checks](README.md#development) before opening a pull request. For grammar or evaluation changes, include a small Mini-LISP example and its expected output or error.

Use `type(scope): short imperative summary` for new commits. Omit the scope for repository-wide changes.

| Type | Example |
| --- | --- |
| `feat` | `feat(cli): read programs from stdin` |
| `fix` | `fix(runtime): preserve lexical scope in nested calls` |
| `refactor` | `refactor(parser): produce an AST before evaluation` |
| `test` | `test(interpreter): cover the original course programs` |
| `docs` | `docs: document Mini-LISP forms and CLI usage` |
| `ci` | `ci: test on Python 3.10 and 3.12` |
| `chore` | `chore: ignore generated Python bytecode` |
