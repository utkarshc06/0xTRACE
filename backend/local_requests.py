"""Single-process local or explicitly hosted request policy, applied before parsing JSON."""
import asyncio
from collections import deque
import re
import time

from starlette.datastructures import Headers, MutableHeaders
from starlette.responses import JSONResponse


class LocalRequests:
    def __init__(self, app, hosted_host=None):
        self.hosted_host = hosted_host
        self.app = app
        self.requests = deque()

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)

        started = False

        async def protected(message):
            nonlocal started
            if message["type"] == "http.response.start":
                started = True
                headers = MutableHeaders(scope=message)
                headers["Cache-Control"] = "no-store"
                headers["X-Content-Type-Options"] = "nosniff"
                headers["Cross-Origin-Resource-Policy"] = "same-origin"
                headers["Referrer-Policy"] = "no-referrer"
                headers["X-Frame-Options"] = "DENY"
            await send(message)

        async def reject(status):
            await JSONResponse({"detail": "Request rejected"}, status)(scope, receive, protected)

        h = Headers(scope=scope)
        host = h.get("host", "")
        if self.hosted_host:
            # Never derive the trusted authority or scheme from proxy headers.
            if h.getlist("host") != [self.hosted_host]:
                return await reject(400)
            origins = h.getlist("origin")
            if (origins != ["https://" + self.hosted_host] and
                    (origins or scope["method"] != "GET")):
                return await reject(403)
            if scope["method"] == "POST":
                if not re.fullmatch(r"/copilot|/incidents/[1-9][0-9]{0,18}/analysis", scope["path"]):
                    return await reject(404)
            elif scope["method"] != "GET" or not re.fullmatch(
                    r"/(?:healthz|health|dashboard|rules|ai/status|assets/[A-Za-z0-9_.-]+|"
                    r"incidents/[1-9][0-9]{0,18}/(?:detail|timeline|report))?", scope["path"]):
                return await reject(404)
        else:
            if (len(h.getlist("host")) != 1 or
                    not re.fullmatch(r"(?:localhost|127\.0\.0\.1)(?::[0-9]{1,5})?", host)):
                return await reject(400)
            if (scope.get("client") and scope["client"][0] not in ("127.0.0.1", "::1")):
                return await reject(403)
            if h.getlist("origin") not in ([], ["http://" + host]):
                return await reject(403)
        # Portfolio links may open the landing document from another site.
        landing = (self.hosted_host and scope["method"] == "GET" and scope["path"] == "/"
                   and h.getlist("sec-fetch-mode") == ["navigate"]
                   and h.getlist("sec-fetch-dest") == ["document"])
        if not landing and h.getlist("sec-fetch-site") not in ([], ["none"], ["same-origin"]):
            return await reject(403)
        health = self.hosted_host and scope["path"] == "/healthz"
        if not health:
            now = time.monotonic()
            while self.requests and now - self.requests[0] >= 60:
                self.requests.popleft()
            if len(self.requests) >= 600:
                return await reject(429)
            self.requests.append(now)
        accepts_json = scope["path"] == "/copilot" or re.fullmatch(
            r"/incidents/[0-9]{1,19}/review", scope["path"])
        limit = 8192 if accepts_json and scope["method"] == "POST" else 0
        length = h.get("content-length", "0")
        if len(h.getlist("content-length")) > 1 or not re.fullmatch("[0-9]{1,12}", length):
            return await reject(400)
        if int(length) > limit:
            return await reject(413)
        if limit and h.get("content-type", "").split(";")[0].strip().lower() != "application/json":
            return await reject(415)
        body = bytearray()
        try:
            async with asyncio.timeout(5):
                while True:
                    part = await receive()
                    if part["type"] == "http.disconnect":
                        return
                    if len(body) + len(part["body"]) > limit:
                        return await reject(413)
                    body.extend(part["body"])
                    if not part.get("more_body"):
                        break
        except TimeoutError:
            return await reject(408)

        if health:
            return await JSONResponse({"status": "ok"})(scope, receive, protected)

        async def replay():
            nonlocal body
            if body is None:
                return await receive()
            data, body = bytes(body), None
            return {"type": "http.request", "body": data}

        try:
            await self.app(scope, replay, protected)
        except Exception:
            if started:
                raise
            await reject(500)
