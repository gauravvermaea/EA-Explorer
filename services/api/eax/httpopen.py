"""Opening a web address (Bandit B310, the full test of 24 Nov 2026, D912): urllib's urlopen also opens file:// and other
schemes, so an address read from a setting or a form could read a file of the container. Every address EA Explorer
opens goes through here: http and https only, anything else refused as urllib refuses an unknown one."""

import io
import re
import time
import urllib.error
import urllib.request
from typing import Any
from urllib.parse import urlsplit

SCHEMES = ("http", "https")
DEFAULT_TIMEOUT = 60          # seconds, when the caller gives none (D1264)


def urlopen(req: Any, *args: Any, **kwargs: Any) -> Any:
    """urllib.request.urlopen for an http or https address (a text or a Request); urllib.error.URLError for any other."""
    url = req.full_url if isinstance(req, urllib.request.Request) else str(req)
    scheme = urlsplit(url).scheme.lower()
    if scheme not in SCHEMES:
        raise urllib.error.URLError(f"only http and https addresses are opened, not {scheme or 'one with no scheme'}")
    if not args and "timeout" not in kwargs:      # never wait for ever (bandit, D1264): a caller may give its own
        kwargs["timeout"] = DEFAULT_TIMEOUT
    data = req.data if isinstance(req, urllib.request.Request) else kwargs.get("data", args[0] if args else None)
    again = data is None or isinstance(data, (bytes, bytearray))     # a stream could not be sent a second time
    for attempt in range(THROTTLE_TRIES + 1):
        try:
            return urllib.request.urlopen(req, *args, **kwargs)  # nosec B310 - the scheme is checked above
        except urllib.error.HTTPError as exc:
            wait = throttle_wait(exc, attempt) if exc.code == 429 and again and attempt < THROTTLE_TRIES else None
            if wait is None:
                raise
            exc.close()
            _sleep(wait)
    raise AssertionError("not reached")   # pragma: no cover


# A service that throttles a caller that is too quick answers HTTP 429 and says how long to wait (Mayan, Django REST
# framework: "Request was throttled. Expected available in 1 second."). Nothing was done, so the same call is made again
# after that wait, for every address EA Explorer opens (the server's full test, 30 Dec 2026: a check-in and a document
# from a template refused by Documents as 502; a faster machine sends calls faster; the owner: "fix it everywhere";
# D1360). At most THROTTLE_TRIES more times; never a wait longer than THROTTLE_MAX: a service asking for longer is
# answered as before, at once, so a screen never hangs on it.
THROTTLE_TRIES = 5
THROTTLE_MAX = 10.0
_sleep = time.sleep
_NAMED = re.compile(r"available in (\d+(?:\.\d+)?) second")


def throttle_wait(exc: urllib.error.HTTPError, attempt: int) -> float | None:
    """Seconds to wait before calling again after a 429: its Retry-After, or the seconds its message names, or 1, 2,
    4...; None when that is more than THROTTLE_MAX (the refusal then stands). At least half a second. The answer's body
    is kept for the caller, who reads it when the refusal stands."""
    asked = exc.headers.get("Retry-After") if exc.headers is not None else None
    if asked is None:
        try:
            body = exc.read()
            exc.fp = exc.file = io.BytesIO(body)           # read again by the caller when the refusal stands
            exc.__dict__.pop("read", None)                 # tempfile's wrapper keeps the old file's read
            found = _NAMED.search(body[:500].decode(errors="replace"))
            asked = found.group(1) if found else None
        except (OSError, AttributeError, ValueError):
            asked = None
    try:
        secs = float(asked) if asked is not None else float(2 ** attempt)
    except ValueError:
        secs = float(2 ** attempt)
    if secs > THROTTLE_MAX:
        return None
    return max(0.5, secs + 0.2 * attempt)
