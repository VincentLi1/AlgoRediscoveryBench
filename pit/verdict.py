"""Only confirmed submission failures count against a sample."""


class Rejected(ValueError):
    pass


def integers(data):
    result = []
    for token in data.split():
        digits = token[1:] if token.startswith((b"+", b"-")) else token
        if not digits.isdigit() or len(digits) > 100:
            raise Rejected("Invalid integer output")
        result.append(int(token))
    return result
