"""Fail-closed passive background role boundary (not a distributed lease)."""
from starlette.responses import JSONResponse


class PassiveRoleBoundary:
    """A passive process exposes only a content-free role receipt.

    No application routes (even GET) or websocket handlers run in passive
    mode: some GET handlers perform provider work. Lifespan is still the
    application's native initialization, not a read-only storage guarantee.
    """
    def __init__(self, app, *, role: str):
        if role not in {"legacy", "passive"}:
            raise ValueError("Unsupported background role")
        self.app = app
        self.role = role

    async def __call__(self, scope, receive, send):
        if self.role == "passive":
            if scope["type"] == "http":
                if scope["path"] == "/_background-role" and scope["method"] == "GET":
                    response = JSONResponse({"role": "passive", "authority": False,
                                             "storage_read_only": False})
                else:
                    response = JSONResponse({"error": "passive_background_role"}, status_code=503)
                await response(scope, receive, send)
                return
            if scope["type"] == "websocket":
                await send({"type": "websocket.close", "code": 1013})
                return
        await self.app(scope, receive, send)
