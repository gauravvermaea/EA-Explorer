"""Plain words for a request the API refused (owner, 29 Nov 2026, 18:31: "ensure error messages are more user friendly.
Today I had no idea that I had to select an icon"; D1007).

A form's values are checked before anything is done (flask-smorest and marshmallow). Their answer (422) lists, field by
field, what marshmallow found ("Unknown field.", "Missing data for required field.") under errors.json and had no
message, so the screens showed "422 UNPROCESSABLE ENTITY". explain() turns that list into one sentence a person can act
on, naming each field the way the screen does; fields() keeps them one by one for a screen that marks the field. The
same words are made in the browser (services/web/src/errorText.js) for an answer that comes without them, and both are
checked against one list of cases (services/web/tests/error_cases.json)."""

from __future__ import annotations

import re

# where a value came from: only the address is worth saying (the body is what the form sent)
PLACES = {"json": "", "form": "", "files": "", "query": " (in the address)", "headers": " (in the request's headers)",
          "cookies": "", "path": " (in the address)"}

# names a screen shows differently from the API's field
LABELS = {
    "url": "Address", "every_minutes": "Every (minutes)", "send_mode": "When", "commit_mode": "Commit",
    "version_label": "Version", "source": "Start from", "parent": "Derive from",
    "copy": "Copy", "_schema": "", "icon": "Icon", "email": "Email", "guid": "Id", "id": "Id", "app_role": "Global role", "store_in": "Stored in",
}

KINDS = {
    "string": "text", "integer": "a whole number", "number": "a number", "float": "a number", "decimal": "a number",
    "boolean": "yes or no", "email address": "an email address", "uuid": "an id (a guid)", "datetime": "a date and time",
    "date": "a date (YYYY-MM-DD)", "time": "a time", "url": "a web address", "list": "a list", "mapping type": "a set of values",
    "tuple": "a list",
}


def label(path: list[str]) -> str:
    """The field as a person reads it: scope.models.0 is "Scope › Models, item 1"; a list item's own number from 1."""
    out: list[str] = []
    for part in path:
        part = str(part)
        if part.isdigit():
            if out:
                out[-1] += f", item {int(part) + 1}"
            else:
                out.append(f"Item {int(part) + 1}")
            continue
        name = LABELS.get(part)
        if name is None:
            name = part.replace("_", " ").strip()
            name = name[:1].upper() + name[1:]
        if name:
            out.append(name)
    return " › ".join(out)


def phrase(field: str, msg: str) -> str:
    """One problem in plain words. field may be "" (a problem with the whole request)."""
    m = str(msg).strip()
    who = field or "What was sent"
    if m == "Missing data for required field.":
        return f"{who} is needed: fill it in"
    if m == "Unknown field.":
        return (f"{who} is not something this form takes. The screen may be newer or older than the server: "
                "reload the page (Ctrl+F5) and try again")
    if m == "Field may not be null.":
        return f"{who} cannot be left empty"
    if m in ("Invalid input type.", "Invalid JSON body.", "Invalid type."):
        return f"{who} is not in the form expected"
    k = re.fullmatch(r"Not a valid (.+?)\.", m)
    if k:
        kind = KINDS.get(k.group(1).lower(), k.group(1).lower())
        return f"{who} must be {kind}"
    k = re.fullmatch(r"Must be one of: (.+?)\.", m)
    if k:
        return f"{who} must be one of: {k.group(1)}"
    k = re.fullmatch(r"Must be greater than or equal to (\S+) and less than or equal to (\S+?)\.", m)
    if k:
        return f"{who} must be from {k.group(1)} to {k.group(2)}"
    k = re.fullmatch(r"Must be greater than or equal to (\S+?)\.", m)
    if k:
        return f"{who} must be {k.group(1)} or more"
    k = re.fullmatch(r"Must be less than or equal to (\S+?)\.", m)
    if k:
        return f"{who} must be {k.group(1)} or less"
    k = re.fullmatch(r"Length must be between (\d+) and (\d+)\.", m)
    if k:
        return f"{who} must be {k.group(1)} to {k.group(2)} characters long"
    k = re.fullmatch(r"Shorter than minimum length (\d+)\.", m)
    if k:
        return f"{who} must be at least {k.group(1)} characters long"
    k = re.fullmatch(r"Longer than maximum length (\d+)\.", m)
    if k:
        return f"{who} must be at most {k.group(1)} characters long"
    k = re.fullmatch(r"Length must be (\d+)\.", m)
    if k:
        return f"{who} must be exactly {k.group(1)} characters long"
    return f"{who}: {m.rstrip('.')}" if field else m.rstrip(".")


def _walk(node, path: list[str], out: list[tuple[list[str], str]]) -> None:
    if isinstance(node, dict):
        for k, v in node.items():
            _walk(v, [*path, str(k)], out)
    elif isinstance(node, (list, tuple)):
        if all(isinstance(x, str) for x in node):
            out.extend((path, x) for x in node)
        else:
            for i, v in enumerate(node):
                _walk(v, [*path, str(i)], out)
    elif node is not None:
        out.append((path, str(node)))


def fields(errors: dict) -> list[dict]:
    """Each problem: {"field": the API's path (scope.models.0), "label": as a person reads it, "problem": plain words}."""
    found: list[tuple[list[str], str]] = []
    _walk(errors or {}, [], found)
    out = []
    for path, msg in found:
        where, rest = "", path
        if path and path[0] in PLACES:
            where, rest = PLACES[path[0]], path[1:]
        name = label(rest)
        out.append({"field": ".".join(rest), "label": name, "problem": phrase(name, msg) + where})
    return out


def explain(errors: dict) -> str:
    """One message for the whole answer: "Please check Name: Name is needed: fill it in." or, for several, each in turn."""
    items = fields(errors)
    if not items:
        return "Some of what was sent could not be taken. Check the form and try again."
    if len(items) == 1:
        return items[0]["problem"] + "."
    return "Please check these: " + "; ".join(i["problem"] for i in items) + "."


def database_value(first_line: str) -> str:
    """A value PostgreSQL could not take (class 22), in plain words: 'invalid input syntax for type uuid: "model"' is
    '"model" is not an id (a guid)'."""
    k = re.search(r'invalid input syntax for type (\w+(?: \w+)?): "(.*)"', first_line or "")
    if k:
        kind = {"uuid": "an id (a guid)", "integer": "a whole number", "bigint": "a whole number", "smallint": "a whole number",
                "numeric": "a number", "double precision": "a number", "boolean": "yes or no", "date": "a date (YYYY-MM-DD)",
                "timestamp": "a date and time", "json": "JSON", "jsonb": "JSON"}.get(k.group(1), k.group(1))
        return f'A value given is not valid: "{k.group(2)[:80]}" is not {kind}.'
    if "value too long" in (first_line or ""):
        return "A value given is not valid: it is longer than this field takes."
    if "out of range" in (first_line or ""):
        return "A value given is not valid: the number is too big or too small."
    return f"A value given is not valid: {first_line}"
