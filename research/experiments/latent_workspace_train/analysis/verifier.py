"""Independent AST interpreter for the experiment's straight-line register programs."""
import ast
from collections.abc import Sequence


def statements(source: str | Sequence[str]) -> list[ast.stmt]:
    lines = source.splitlines() if isinstance(source, str) else source
    stripped = [line.removeprefix(">>> ").strip() for line in lines]
    return ast.parse("\n".join(stripped)).body


def expression(node: ast.expr, registers: dict[str, int]) -> int:
    if isinstance(node, ast.Name):
        return registers[node.id]
    if isinstance(node, ast.Constant) and type(node.value) is int:
        return node.value
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        return expression(node.left, registers) + expression(node.right, registers)
    raise ValueError(f"Unsupported expression {ast.dump(node)}")


def run(source: str | Sequence[str]) -> dict[str, int]:
    values = {}
    for assignment in statements(source):
        if not isinstance(assignment, ast.Assign) or len(assignment.targets) != 1:
            raise ValueError(f"Expected single assignment, got {ast.dump(assignment)}")
        target = assignment.targets[0]
        if not isinstance(target, ast.Name):
            raise ValueError("Register name required on assignment left")
        values[target.id] = expression(assignment.value, values)
    return values


def query(source: str | Sequence[str], question: str) -> int:
    forms = statements(question)
    if len(forms) != 1 or not isinstance(forms[0], ast.Expr):
        raise ValueError("Expected one expression")
    call = forms[0].value
    if not isinstance(call, ast.Call) or not isinstance(call.func, ast.Name) or call.func.id != 'print' or len(call.args) != 1 or call.keywords:
        raise ValueError("Expected print of one register expression")
    return expression(call.args[0], run(source))


def signature(source: str | Sequence[str]) -> tuple:
    """A program signature invariant to register names, preserving RHS use and constants."""
    ids = {}
    result = []
    for assignment in statements(source):
        target = assignment.targets[0].id
        rhs = assignment.value
        if isinstance(rhs, ast.Name):
            kind = ("reg", ids[rhs.id])
        elif isinstance(rhs, ast.Constant) and type(rhs.value) is int:
            kind = ("lit", rhs.value)
        else:
            raise ValueError(f"Unexpected assignment {ast.dump(assignment)}")
        index = ids.setdefault(target, len(ids))
        result.append((index, kind))
    return tuple(result)
