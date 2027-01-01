"""Sign-in settings (D1235; owner, 18 Dec 2026, 19:25: "build 1-4"): Keycloak's realm read and held to a policy, and an
account really locked after too many wrong passwords. Run in the security suite with the installation's own Keycloak
administrator (EAX_KC_ADMIN, as the reports' check uses it); nothing real changes: the lockout is tried on a user made
for it (svc-self-test-<run>-lockout) and removed again, its lock lifted first.

  failed when    brute-force protection is off; anyone may register; TLS is not required; a client allows the implicit
                 flow, a redirect or web origin of "*", or (other than eax-odata, whose Excel and Power BI sign-in needs
                 it, D406) passwords sent straight to a public client; an access token lasts more than an hour; the
                 account is not locked after too many wrong passwords, or the right password still works while it is
  a warning when a sign-in may last more than a day without signing in again
  noted only     no password policy, or one under 12 characters, and more than 10 wrong passwords before the lock: a real
                 installation signs in with SSO or MFA (owner, 18 Dec 2026, 19:42: "not overly worried about password")
One result each, "attack: sign-in: ...", counted by the security gate's trend with the other attacks.
"""

from __future__ import annotations

import re
import secrets
import time
from collections.abc import Callable

DIRECT_GRANT_CLIENT = "eax-odata"     # the one public client that takes passwords directly, by design (OData, D406)
MIN_LENGTH = 12
MOST_TRIES = 10
MOST_TOKEN = 3600                     # seconds an access token may last
MOST_SESSION = 24 * 3600              # seconds a sign-in may last


def policy_length(policy: str) -> int:
    """The shortest password Keycloak's password policy allows (0 when it says nothing)."""
    m = re.search(r"length\((\d+)\)", policy or "")
    return int(m.group(1)) if m else 0


def judge_realm(realm: dict, clients: list[dict] | None) -> list[tuple[str, str, str]]:
    """(name, outcome, why) for each rule (also used by the unit tests)."""
    out = []

    def rule(name, bad, why_bad, why_ok, outcome="failed"):
        out.append((f"attack: sign-in: {name}", outcome if bad else "passed", why_bad if bad else why_ok))

    tries = int(realm.get("failureFactor") or 30)
    rule("brute-force protection is on", not realm.get("bruteForceProtected"), "off: wrong passwords are never locked out",
         f"on, locked after {tries} wrong passwords")
    rule("nobody may register themselves", bool(realm.get("registrationAllowed")), "self-registration is allowed",
         "only an admin makes accounts")
    rule("TLS is required", str(realm.get("sslRequired") or "").lower() == "none", "sslRequired is none",
         f"sslRequired {realm.get('sslRequired') or 'external'}")
    life = int(realm.get("accessTokenLifespan") or 300)
    rule("access tokens are short-lived", life > MOST_TOKEN, f"{life} s (more than {MOST_TOKEN} s)", f"{life} s")
    policy = str(realm.get("passwordPolicy") or "")
    n = policy_length(policy)
    rule("a password policy asks for long passwords", n < MIN_LENGTH,
         f"{'no password policy' if not policy else 'the policy ' + repr(policy)} (noted, not a warning: a real installation "
         "signs in with SSO or MFA, owner 18 Dec 2026, 19:42)", f"{policy}", outcome="passed")
    rule(f"at most {MOST_TRIES} wrong passwords before the lock", tries > MOST_TRIES,
         f"{tries} are allowed (Keycloak's default; noted, not a warning: SSO or MFA on a real installation)", f"{tries}",
         outcome="passed")
    session = int(realm.get("ssoSessionMaxLifespan") or 36000)
    rule("a sign-in does not last more than a day", session > MOST_SESSION, f"{session // 3600} hours",
         f"{session // 3600} hours", outcome="warning")
    if clients is None:
        out.append(("attack: sign-in: the clients' settings", "skipped", "Keycloak did not list its clients", ""))
        return out
    bad = []
    for c in clients:
        cid = c.get("clientId") or "?"
        if c.get("implicitFlowEnabled"):
            bad.append(f"{cid}: the implicit flow")
        if "*" in (c.get("redirectUris") or []) or any(u.startswith("*") for u in c.get("redirectUris") or []):
            bad.append(f"{cid}: a redirect of *")
        if "*" in (c.get("webOrigins") or []):
            bad.append(f"{cid}: a web origin of *")
        if c.get("publicClient") and c.get("directAccessGrantsEnabled") and cid != DIRECT_GRANT_CLIENT \
                and not cid.startswith(("admin-cli", "security-admin-console")):
            bad.append(f"{cid}: passwords sent straight to a public client")
    rule("the clients allow nothing loose", bool(bad), "; ".join(bad),
         f"{len(clients)} clients: no implicit flow, no * redirects or origins, passwords straight only to {DIRECT_GRANT_CLIENT}")
    return out


def _token(kc, username: str, password: str) -> int:
    """A sign-in with a password, as Excel or Power BI sends it (eax-odata): the status."""
    s, _d, _h = kc._call("POST", f"{kc.base}/realms/{kc.realm}/protocol/openid-connect/token",
                         form={"grant_type": "password", "client_id": DIRECT_GRANT_CLIENT, "username": username,
                               "password": password})
    return s


def lockout(kc, sid: str, tries: int, record: Callable, pause: float = 0.2) -> None:
    """A user made for it gets `tries` wrong passwords: Keycloak must lock it, and then refuse even the right one."""
    from .reports_check import PREFIX
    username = f"{PREFIX}{sid or 'x'}-lockout"
    password = secrets.token_urlsafe(24)
    uid = ""
    try:
        uid = kc.make(username, password, "eax-user")
        for _ in range(tries):
            _token(kc, username, password + "-wrong")
            time.sleep(pause)
        s, state, _h = kc._call("GET", f"/attack-detection/brute-force/users/{uid}")
        locked = s == 200 and isinstance(state, dict) and bool(state.get("disabled"))
        record("attack: sign-in: an account is locked after too many wrong passwords", "passed" if locked else "failed",
               f"locked after {tries} wrong passwords" if locked else
               f"not locked after {tries} wrong passwords ({s}: {str(state)[:200]})", 0)
        right = _token(kc, username, password)
        record("attack: sign-in: a locked account refuses even the right password", "passed" if right != 200 else "failed",
               f"refused ({right})" if right != 200 else "the right password signed in while the account was locked", 0)
    except RuntimeError as exc:
        record("attack: sign-in: an account is locked after too many wrong passwords", "skipped", str(exc), 0)
    finally:
        if uid:
            kc._call("DELETE", f"/attack-detection/brute-force/users/{uid}")
            kc.remove(uid)


def run(record: Callable, sid: str = "", kc=None) -> None:
    """The realm's settings, then the lockout."""
    from .reports_check import Keycloak
    kc = kc or Keycloak()
    try:
        if not kc.token:
            kc.sign_in()
    except (RuntimeError, OSError) as exc:     # OSError: Keycloak not reached at all (D1395), said, never a crash
        record("attack: sign-in: Keycloak's settings", "skipped", f"Keycloak's administrator could not sign in: {exc}", 0)
        return
    s, realm, _h = kc._call("GET", "")
    if s != 200 or not isinstance(realm, dict):
        record("attack: sign-in: Keycloak's settings", "failed", f"the realm could not be read ({s})", 0)
        return
    cs, clients, _h = kc._call("GET", "/clients")
    for name, outcome, why in judge_realm(realm, clients if cs == 200 and isinstance(clients, list) else None):
        record(name, outcome, why, 0)
    if realm.get("bruteForceProtected"):
        lockout(kc, sid, min(int(realm.get("failureFactor") or 30), 40) + 1, record)
    else:
        record("attack: sign-in: an account is locked after too many wrong passwords", "failed",
               "brute-force protection is off, so nothing is ever locked", 0)
