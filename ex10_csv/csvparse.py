"""ex10 — voir SPEC.md."""


class CSVError(ValueError):
    def __init__(self, message, line):
        super().__init__(f"ligne {line}: {message}")
        self.line = line


def parse_csv(text, delimiter=","):
    raise NotImplementedError


def write_csv(rows, delimiter=","):
    raise NotImplementedError
