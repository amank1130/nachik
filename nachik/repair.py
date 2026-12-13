"""Suggest reviewable patches for optional Python parameters."""
import ast
from difflib import unified_diff


def suggest(source, policy):
    if policy == "unchanged":
        return source
    if policy not in ("always", "present"):
        raise ValueError(policy)
    tree = ast.parse(source)
    lines = source.splitlines(keepends=True)
    edits = []
    for fn in ast.walk(tree):
        if not isinstance(fn, ast.FunctionDef):
            continue
        optional = {a.arg for a, d in zip(reversed(fn.args.args), reversed(fn.args.defaults))
                    if isinstance(d, ast.Constant) and d.value is None}
        for node in ast.walk(fn):
            if isinstance(node, ast.BoolOp) and isinstance(node.op, ast.Or) and len(node.values) == 2:
                key = node.values[0]
                fallback = ast.get_source_segment(source, node.values[1])
            elif isinstance(node, ast.IfExp):
                key, fallback = node.test, None
                node = key
            else:
                continue
            if not isinstance(key, ast.Name) or key.id not in optional or node.lineno != node.end_lineno:
                continue
            guard = "True" if policy == "always" else key.id + " is not None"
            value = guard if fallback is None else f"({key.id} if {guard} else ({fallback}))"
            edits.append((node.lineno - 1, node.col_offset, node.end_col_offset, value))
    for i, start, end, value in sorted(edits, reverse=True):
        raw = lines[i].encode()
        lines[i] = (raw[:start] + value.encode() + raw[end:]).decode()
    result = "".join(lines)
    ast.parse(result)
    return result


def learn(source, passes):
    for policy in ("unchanged", "always", "present"):
        if passes(suggest(source, policy)):
            return policy
    raise ValueError("No passing policy")


def diff(name, source, policy):
    return "".join(unified_diff(source.splitlines(True), suggest(source, policy).splitlines(True),
                                "a/" + name, "b/" + name))
