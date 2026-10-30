"""Parse a deliberately small regular-expression language into postfix form."""


def to_postfix(pattern: str) -> list[tuple[str, str]]:
    """Support literals, grouping, union, concatenation, star, and epsilon.

    Escapes always mean a literal character. Empty patterns/groups/branches
    are rejected; use the explicit epsilon character for the empty word.
    """
    output = []
    operators = []
    precedence = {"|": 1, "concat": 2}
    need_atom = True

    def operator(op: str) -> None:
        while operators and operators[-1] != "(":
            if precedence[operators[-1]] < precedence[op]:
                break
            output.append((operators.pop(), ""))
        operators.append(op)

    index = 0
    while index < len(pattern):
        char = pattern[index]
        position = index + 1
        index += 1
        escaped = char == "\\"
        if escaped:
            if index == len(pattern):
                raise ValueError(f"Dangling escape at position {position}")
            char = pattern[index]
            index += 1
        if escaped or char not in "()|*":
            if not escaped and (char in ".+?[]{}^$" or char.isspace()):
                raise ValueError(f"Escape literal {char!r} at position {position}; this syntax is unsupported")
            if not need_atom:
                operator("concat")
            output.append(("epsilon" if char == "ε" and not escaped else "literal", char))
            need_atom = False
        elif char == "(":
            if not need_atom:
                operator("concat")
            operators.append("(")
            need_atom = True
        elif char == ")":
            if need_atom or "(" not in operators:
                raise ValueError(f"Unexpected ')' at position {position}")
            while operators[-1] != "(":
                output.append((operators.pop(), ""))
            operators.pop()
            need_atom = False
        elif char == "*":
            if need_atom:
                raise ValueError(f"Missing operand for '*' at position {position}")
            output.append(("star", ""))
        else:
            if need_atom:
                raise ValueError(f"Missing operand for '|' at position {position}")
            operator("|")
            need_atom = True
    if need_atom:
        raise ValueError("Expected an expression; use ε for the empty word")
    if "(" in operators:
        raise ValueError("Unclosed '('")
    output.extend((op, "") for op in reversed(operators))
    return output
