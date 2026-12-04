"""Sign-in: every protected call carries an access token (OIDC bearer token).

Normally a Keycloak token, checked against Keycloak's signing keys (fetched over the internal
network), the issuer (the public Keycloak address) and the audience "eax-api". People are given
roles in Keycloak; the token's Keycloak roles are turned into EA Explorer roles through
core.role_mappings (permissions.py, D92).

When Keycloak is down, the break-glass account (D80) signs in through the API instead
(api/break_glass.py) and gets a short-lived token signed by the API itself, with the Super Admin
role. Every call it makes is audited.

EA Explorer Lite (Release 16, D1078): one person on their own desktop, reached on localhost only, with no Keycloak and
no sign-in. The screens ask api/lite_session.py for a token signed by the API itself (issuer eaexplorer-lite), which
signs that person in as the installation's one user, with the Super Admin role. It is given only when the deployment is
lite; on any other deployment such a token is refused.

Machine access (phase 25, D366): a token or API key (eaxt_..., eaxk_...) or a trusted client certificate signs a call in
as its owner, limited to the credential's areas (eax/machine_access.py). Every route that uses current_user() or
require_auth() takes them, the OData feed and reports included; the MCP server checks them the same way.
"""

from __future__ import annotations

import hashlib
import re
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from functools import lru_cache, wraps

import jwt
from flask import g, request
from flask_smorest import abort

from . import permissions, reports
from .config import get_settings

BREAK_GLASS_ISSUER = "eaexplorer-break-glass"
BREAK_GLASS_USER = "break-glass"
LITE_ISSUER = "eaexplorer-lite"          # EA Explorer Lite's own sign-in (D1078)
# A break-glass session does not expire (D100): it lasts until the person signs out or the break-glass
# password is changed (the signing key comes from the password, so changing it ends every session).


@dataclass
class User:
    """The person (or machine) making a call: their name, email, global roles as EA Explorer maps them and as Keycloak
    gave them, and how they signed in."""
    username: str
    email: str | None = None
    name: str | None = None
    roles: list[str] = field(default_factory=list)            # EA Explorer global roles (mapped from Keycloak)
    keycloak_roles: list[str] = field(default_factory=list)   # as Keycloak gave them
    break_glass: bool = False
    machine: object | None = None                              # the machine credential that signed the call in (phase 25)
    auditor_view: bool = False                                 # an Auditor's read, answered as a Super Admin's (R5.22)
    real_roles: list[str] = field(default_factory=list)        # the roles as mapped, before the Auditor's view

    def has_role(self, role: str) -> bool:
        """Whether the person has this global role."""
        return role in self.roles

    def can(self, permission: str, model_roles=None) -> bool:
        """Whether the person may do this (a permission name), by their global roles and their roles on the model in
        question."""
        return permissions.allowed(self.roles, permission, model_roles)


@lru_cache(maxsize=1)
def _jwks_client() -> jwt.PyJWKClient:
    return jwt.PyJWKClient(get_settings().jwks_url, cache_keys=True, lifespan=3600)


def break_glass_key() -> bytes | None:
    """The key break-glass tokens are signed with: derived from the break-glass password, so changing
    the password ends every break-glass session. None when no break-glass password is set."""
    secret = get_settings().break_glass_password
    if not secret:
        return None
    return hashlib.sha256(b"eaexplorer-break-glass:" + secret.encode()).digest()


def make_break_glass_token() -> str:
    """A signed token for the break-glass account (when Keycloak is down), refused when no break-glass password is set."""
    key = break_glass_key()
    if not key:
        raise RuntimeError("no break-glass password set")
    now = int(time.time())
    return jwt.encode({"iss": BREAK_GLASS_ISSUER, "aud": get_settings().api_audience, "sub": BREAK_GLASS_USER,
                       "preferred_username": BREAK_GLASS_USER, "name": "Break-glass account",
                       "iat": now, "eax_break_glass": True},
                      key, algorithm="HS256")


def lite_user() -> str:
    """The one person of a Lite installation: EAX_LITE_USER, else the first admin's name (eaadmin)."""
    import os
    return (os.environ.get("EAX_LITE_USER") or os.environ.get("EAX_FIRST_ADMIN_USER") or "eaadmin").strip().lower()


def is_lite() -> bool:
    """Whether this installation is EA Explorer Lite (EAX_DEPLOYMENT=lite, D1078)."""
    return get_settings().deployment == "lite"


def lite_key() -> bytes | None:
    """The key Lite's tokens are signed with: derived from the break-glass password (made at random when Lite was
    installed), with its own prefix so a Lite token is never a break-glass token. None when there is no such password
    or the installation is not Lite."""
    secret = get_settings().break_glass_password
    if not secret or not is_lite():
        return None
    return hashlib.sha256(b"eaexplorer-lite:" + secret.encode()).digest()


def make_lite_token() -> str:
    """A signed token for Lite's one person (D1078), refused when the installation is not Lite."""
    key = lite_key()
    if not key:
        raise RuntimeError("not an EA Explorer Lite installation")
    now = int(time.time())
    who = lite_user()
    return jwt.encode({"iss": LITE_ISSUER, "aud": get_settings().api_audience, "sub": who, "preferred_username": who,
                       "name": "You (EA Explorer Lite)", "iat": now, "eax_lite": True}, key, algorithm="HS256")


def decode_token(token: str, *, key=None) -> dict:
    """Checks a bearer token and returns its claims: a break-glass token (HS256) by the break-glass key, any other by
    Keycloak's published keys, the audience and the issuer."""
    settings = get_settings()
    if jwt.get_unverified_header(token).get("alg") == "HS256":
        lk = lite_key()                     # EA Explorer Lite only: its own token, checked by its key (D1078, D1096)
        if lk:
            try:
                return jwt.decode(token, lk, algorithms=["HS256"], audience=settings.api_audience,
                                  issuer=LITE_ISSUER, options={"require": ["iat", "iss"]})
            except jwt.InvalidTokenError:
                pass                        # not Lite's token: perhaps a break-glass one, checked below
        bg = break_glass_key()
        if not bg:
            raise jwt.InvalidTokenError("break-glass sign-in is not set up")
        return jwt.decode(token, bg, algorithms=["HS256"], audience=settings.api_audience,
                          issuer=BREAK_GLASS_ISSUER, options={"require": ["iat", "iss"]})
    signing_key = key if key is not None else _jwks_client().get_signing_key_from_jwt(token).key
    claims = jwt.decode(
        token,
        signing_key,
        algorithms=["RS256"],
        audience=settings.api_audience,
        options={"require": ["exp", "iat", "iss"], "verify_iss": False},
        leeway=30,
    )
    if claims.get("iss") not in settings.accepted_issuers:
        raise jwt.InvalidIssuerError(f"unexpected issuer {claims.get('iss')}")
    return claims


def user_from_claims(claims: dict, mapping: dict[str, set[str]] | None = None) -> User:
    """The person a token's claims describe: the break-glass account, or a Keycloak user with their realm roles and
    groups mapped to EA Explorer's global roles."""
    if claims.get("eax_break_glass") and claims.get("iss") == BREAK_GLASS_ISSUER:
        return User(username=BREAK_GLASS_USER, name="Break-glass account", roles=[permissions.SUPER_ADMIN],
                    break_glass=True)
    if claims.get("eax_lite") and claims.get("iss") == LITE_ISSUER:          # Lite's one person (D1078)
        return User(username=lite_user(), name="You (EA Explorer Lite)", roles=[permissions.SUPER_ADMIN])
    kc_roles = sorted(claims.get("realm_access", {}).get("roles", []))
    # directory groups (Active Directory through Keycloak's LDAP federation, or Entra ID group claims; phase 36, D503):
    # the "groups" claim, each group mapped like a role under the key "group:<name>"
    groups = permissions.group_keys(claims.get("groups"))
    return User(
        username=(claims.get("preferred_username") or claims.get("sub", "unknown")).lower(),
        email=claims.get("email"),
        name=claims.get("name"),
        roles=permissions.app_roles([*kc_roles, *groups], mapping),
        keycloak_roles=kc_roles,
    )


def machine_user(kind: str, value: str) -> User:
    """A call signed in with a machine credential (phase 25): its owner, with the roles they have now, limited to its areas."""
    from . import machine_access as ma
    from .db import get_engine
    try:
        with get_engine().connect() as conn:
            machine, roles = ma.authenticate(conn, kind, value, request.headers.get("X-Real-IP") or request.remote_addr)
    except ma.Refused as exc:
        abort(exc.status, message=exc.message)
    why = machine.refusal(request.method, request.path)
    g.machine = machine                      # last used and the change log after the call (app.py)
    if why:
        g.machine_status = 403
        abort(403, message=why)
    return User(username=machine.owner, name=f"{machine.name} ({ma.KINDS[machine.kind].lower()})", roles=list(roles),
                machine=machine)


def current_user() -> User:
    """The person making this request: from a machine credential (API key or client certificate) when one is shown, else
    from the bearer token; 401 when neither is good."""
    header = request.headers.get("Authorization", "")
    bearer = header.split(" ", 1)[1].strip() if header.lower().startswith("bearer ") else None
    from . import machine_access as ma
    shown = ma.presented(request.headers, bearer)
    if shown:
        user = machine_user(*shown)
        g.username = user.username
        return user
    if not header.lower().startswith("bearer "):
        abort(401, message="Sign in required: send a Keycloak access token as a Bearer token.")
    try:
        claims = decode_token(header.split(" ", 1)[1].strip())
    except jwt.PyJWTError as exc:
        abort(401, message=f"Invalid token: {exc}")
    user = user_from_claims(claims)
    g.username = user.username
    return user


def _audit_break_glass(user: User) -> None:
    from . import audit
    from .db import get_engine
    with get_engine().begin() as conn:
        audit.record(conn, actor=user.username, action="break-glass.request", object_type="api",
                     object_id=request.path, source="api", request_id=getattr(g, "request_id", None),
                     details={"method": request.method})


def _test_lock(user: User) -> None:
    """A self-test in progress: a normal person's changes are refused (R2.51, D609); admins and the test go on."""
    from . import test_lock
    if test_lock.exempt(user.username, user.roles):
        return
    from .testing import store
    try:
        with store.engine().connect() as conn:       # the tests database (R2.28)
            run = test_lock.active(conn)
    except Exception:  # noqa: BLE001 - no test tables yet (a first start): nothing to wait for
        return
    if run:
        abort(423, **test_lock.refusal(run))


_SECRET_KEY = re.compile(r"(PASSWORD|SECRET|TOKEN|_KEY$|PRIVATE|PASSPHRASE)", re.I)
_NAME_CHAR = re.compile(r"[A-Z0-9_]", re.I)
_SECRET_WORD = re.compile(r"PASSWORD|SECRET|TOKEN|_KEY|PRIVATE|PASSPHRASE", re.I)


def _next_line(text: str, at: int) -> int:
    """The first line start at or after `at` (len(text) + 1 when there is none)."""
    if at == 0 or (at <= len(text) and text[at - 1] == "\n"):
        return at
    nl = text.find("\n", at)
    return nl + 1 if nl != -1 else len(text) + 1


def mask_secret_lines(text: str) -> str:
    """Every line NAME=value or NAME: value whose name holds PASSWORD, SECRET, TOKEN, _KEY, PRIVATE or PASSPHRASE (any
    case) with its value shown as "(set)". String work giving the same answers as the multi-line regular expression it
    replaces, without its slow cases (SonarQube python:S8786, D804)."""
    out, at, n, p = [], 0, len(text), 0
    while p <= n:
        w = p
        while w < n and text[w].isspace():
            w += 1
        e = w
        while e < n and _NAME_CHAR.match(text, e):
            e += 1
        j = e
        while j < n and text[j].isspace():
            j += 1
        if e > w and _SECRET_WORD.search(text, w, e) and j < n and text[j] in "=:":
            v = j + 1
            while v < n and text[v].isspace():
                v += 1
            if v < n:                                    # a value: to the end of its line
                end = text.find("\n", v)
                end = n if end == -1 else end
            else:                                        # only spaces after it: the last one that is not a line break
                v = next((k for k in range(n - 1, j, -1) if text[k] != "\n"), -1)
                end = v + 1
            if v != -1:
                out.append(text[at:v] + "(set)")
                at, p = end, _next_line(text, end)
                continue
        p = _next_line(text, w + 1) if w < n else n + 1
    return "".join(out) + text[at:]


def _shown(value) -> str:
    return "(set)" if value not in (None, "") else "(not set)"


def hide_secrets(obj):
    """An answer as the Auditor may see it (R5.22, D693: "No secrets"): every password, key and token shown only as
    set or not set: in mappings ({"PASSWORD": x}, {"key": K, "value": x}) and in text (KEY=x lines: config files,
    container environments)."""
    if isinstance(obj, dict):
        if isinstance(obj.get("key"), str) and "value" in obj and _SECRET_KEY.search(obj["key"]):
            return {**obj, "value": _shown(obj["value"])}
        return {k: (_shown(v) if isinstance(k, str) and _SECRET_KEY.search(k) and not isinstance(v, (dict, list, bool))
                    else hide_secrets(v)) for k, v in obj.items()}
    if isinstance(obj, list):
        return [hide_secrets(v) for v in obj]
    if isinstance(obj, tuple):
        return tuple(hide_secrets(v) for v in obj)
    if isinstance(obj, str) and "=" in obj or isinstance(obj, str) and ":" in obj:
        return mask_secret_lines(obj)
    return obj


def require_auth(permission: str | None = None) -> Callable:
    """Decorator: the caller must be signed in and, when `permission` is given, allowed it: a global
    permission by their global roles; a model permission (model.*) by their role on the model in the
    view's `model_id` (or a global role that gives it on every model). The person is set for the
    database for the whole call."""

    def decorator(view: Callable) -> Callable:
        @wraps(view)
        def wrapper(*args, **kwargs):
            user = current_user()
            g.user = user
            reports.note_user(user.username, user.roles)   # who is who, for the reports' model access (D138)
            user.real_roles = list(user.roles)
            user.roles, user.auditor_view = permissions.auditor_roles(user.roles, request.method, request.path)   # R5.22
            token = permissions.current.set(permissions.Principal(user.username, tuple(user.roles), user.break_glass))
            try:
                if permission:
                    mine: list[str] = []
                    if permission in permissions.MODEL_PERMISSIONS and kwargs.get("model_id") is not None \
                            and not user.can(permission):
                        from .db import get_engine
                        with get_engine().connect() as conn:
                            mine = permissions.model_roles(conn, user.username, kwargs["model_id"])
                    if not user.can(permission, mine) and permissions.AUDITOR in user.real_roles \
                            and not permissions.is_read(request.method, request.path):
                        abort(403, message="Auditor: view only. Your role lets you see everything but change nothing "
                                           f"('{permission}' needs another role).")
                    if not user.can(permission, mine):
                        abort(403, message=f"Not allowed: '{permission}' needs "
                                           + ("a role on this model that gives it "
                                              f"(yours: {', '.join(mine) or 'none'})" if permission in permissions.MODEL_PERMISSIONS
                                              else f"a global role that gives it (yours: {', '.join(user.roles) or 'none'})")
                                           + ".")
                if user.break_glass:
                    _audit_break_glass(user)
                if request.method not in ("GET", "HEAD", "OPTIONS"):
                    _test_lock(user)
                out = view(*args, **kwargs)
                return hide_secrets(out) if user.auditor_view else out   # the Auditor sees no secret (R5.22, D693)
            finally:
                permissions.current.reset(token)

        return wrapper

    return decorator
