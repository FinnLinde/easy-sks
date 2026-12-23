"""Guards for an unauthenticated API that listens on the user's own machine."""

from __future__ import annotations

from collections.abc import Iterable

from starlette.datastructures import Headers
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send

_SAFE_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})


class CrossOriginWriteGuard:
    """Rejects state-changing requests sent by foreign websites.

    CORS only hides responses; form posts still reach the API without a preflight.
    """

    def __init__(self, app: ASGIApp, allowed_origins: Iterable[str]) -> None:
        self._app = app
        self._allowed_origins = frozenset(allowed_origins)

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "http" and scope["method"] not in _SAFE_METHODS:
            headers = Headers(scope=scope)
            origin = headers.get("origin")
            own_origin = f"{scope['scheme']}://{headers.get('host', '')}"
            if origin and origin != own_origin and not self._is_allowed(origin):
                response = JSONResponse(
                    {"detail": "Cross-origin request rejected."}, status_code=403
                )
                await response(scope, receive, send)
                return
        await self._app(scope, receive, send)

    def _is_allowed(self, origin: str) -> bool:
        return "*" in self._allowed_origins or origin in self._allowed_origins
