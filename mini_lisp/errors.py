"""Source-level errors suitable for CLI diagnostics."""


class LispError(Exception):
    def __init__(self, message, line=None):
        super().__init__(message)
        self.line = line


class LispSyntaxError(LispError):
    pass


class LispRuntimeError(LispError):
    pass
