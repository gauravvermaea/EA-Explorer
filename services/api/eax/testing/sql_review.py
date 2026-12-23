"""SQL built from code (Release 19.9, D1264; owner, 20 Dec 2026, 07:31: "the concern remains security and nothing else. I
think param is a good option. However can we check them for sql injection").

Every value a person sends goes into SQL as a :parameter; what code may still put into a query's text is a name (a table,
a column, a schema), a number the code fixed, or a fragment the code wrote whose own values are parameters. This finds
every place a query's text is built (an f-string, + or .format() passed to text(), execute() or exec_driver_sql()) and
holds each against the reviewed list (sql_reviewed.json): every one there says why it is safe. A new one, or one changed
so that it puts in something else, fails the unit tests (and so the dev check) until it is reviewed; a reviewed one that
is no longer in the code is taken off the list. What is put in is named by the expressions themselves, so a request's
own data reaching a query's text shows in the list's words before it can be accepted.
"""

from __future__ import annotations

import ast
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent                         # eax/
REVIEWED = HERE / "sql_reviewed.json"
CALLS = ("text", "execute", "exec_driver_sql", "executemany")
SQL_WORDS = ("SELECT", "INSERT", "UPDATE", "DELETE", "WITH", "CREATE", "ALTER", "DROP", "GRANT", "SET ", "VALUES", "FROM ",
             "WHERE")
# what never goes into a query's text, whatever the reason given (a request's own data)
NEVER = ("request.", "body[", "body.get", "data[", "data.get", "query[", "form[", "form.get", "args.get", "json[", ".json(")


def _parts(node: ast.AST) -> list[str]:
    """What is put into a query's text: the expressions, as written."""
    if isinstance(node, ast.JoinedStr):
        return [ast.unparse(v.value) for v in node.values if isinstance(v, ast.FormattedValue)]
    if isinstance(node, ast.BinOp):
        if isinstance(node.op, ast.Add):
            return _parts(node.left) + _parts(node.right)
        return [ast.unparse(node.right)]
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "format":
        return [ast.unparse(a) for a in node.args] + [f"{k.arg}={ast.unparse(k.value)}" for k in node.keywords]
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "join":
        return ["join:" + ast.unparse(node.args[0])]
    if isinstance(node, ast.Constant):
        return []
    return [ast.unparse(node)]


def _dynamic(node: ast.AST) -> bool:
    if isinstance(node, ast.JoinedStr):
        return any(isinstance(v, ast.FormattedValue) for v in node.values)
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Mod)):
        return True
    return isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in ("format", "join")


def found(root: Path = ROOT) -> dict[str, dict]:
    """Every query built from code: key (file::function::what is put in) -> {file, line, function, parts}."""
    out: dict[str, dict] = {}
    for p in sorted(root.rglob("*.py")):
        if "__pycache__" in p.parts:
            continue
        tree = ast.parse(p.read_text(encoding="utf-8"))
        owner: dict[int, str] = {}
        for f in ast.walk(tree):
            if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for n in ast.walk(f):
                    owner[id(n)] = f.name           # the innermost function wins (walked after its outer one)
        for n in ast.walk(tree):
            if not isinstance(n, ast.Call) or not n.args:
                continue
            name = n.func.attr if isinstance(n.func, ast.Attribute) else (n.func.id if isinstance(n.func, ast.Name) else "")
            a = n.args[0]
            if name in CALLS and _dynamic(a) and any(w in ast.unparse(a).upper() for w in SQL_WORDS):
                parts = _parts(a)
                rel = p.relative_to(root).as_posix()
                key = f"{rel}::{owner.get(id(n), '-')}::{' | '.join(parts)}"
                out.setdefault(key, {"file": rel, "line": n.lineno, "function": owner.get(id(n), "-"), "parts": parts})
    return out


def reviewed(path: Path = REVIEWED) -> dict[str, str]:
    """The reviewed list: key -> why it is safe."""
    return {r["key"]: r["why"] for r in json.loads(path.read_text(encoding="utf-8"))["reviewed"]}


def problems(root: Path = ROOT, path: Path = REVIEWED) -> list[str]:
    """What is wrong: a query built from code not reviewed, a review with no reason or one that puts in a request's own
    data, a review of something no longer in the code."""
    now, ok = found(root), reviewed(path)
    out = [f"{v['file']}:{v['line']} ({v['function']}) puts {', '.join(v['parts'])} into a query's text: make each value a "
           f":parameter, or review it in sql_reviewed.json with why it is safe" for k, v in now.items() if k not in ok]
    out += [f"reviewed with no reason: {k}" for k, why in ok.items() if len((why or "").strip()) < 15]
    out += [f"a request's own data in a query's text: {k}" for k in ok if any(x in k.split("::", 2)[-1] for x in NEVER)]
    out += [f"reviewed but no longer in the code (take it off the list): {k}" for k in ok if k not in now]
    return out
