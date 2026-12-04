"""EA Explorer Lite's sign-in (Release 16, D1078; owner, 2 Dec 2026, 22:55: "lite doesnt need user name and password").

  GET /api/v1/lite/session   the token of Lite's one person

Lite runs on one desktop and answers on localhost only (every port bound to 127.0.0.1), with no Keycloak: the screens
ask here at start and use the token for every call, so the person is in at once. Only a Lite installation gives one
(EAX_DEPLOYMENT=lite); any other answers 404, as if the address did not exist, and refuses Lite's tokens (auth.py).
"""

from __future__ import annotations

from flask.views import MethodView
from flask_smorest import Blueprint, abort

from .. import auth
from .models import Free

blp = Blueprint("lite_session", __name__, url_prefix="/api/v1/lite", description="EA Explorer Lite's sign-in")


@blp.route("/session")
class Session(MethodView):
    """/api/v1/lite/session: GET the token of Lite's one person (a Lite installation only)."""
    @blp.doc(security=[])
    @blp.response(200, Free)
    def get(self):
        """The token of Lite's one person (a Lite installation only)"""
        if not auth.is_lite():
            abort(404, message="This is EA Explorer Lite's own sign-in: this installation signs you in on its sign-in page instead.")
        try:
            token = auth.make_lite_token()
        except RuntimeError:
            abort(503, message="EA Explorer Lite is not set up: its config file has no break-glass password.")
        return {"username": auth.lite_user(), "name": "You (EA Explorer Lite)", "token": token, "lite": True}
