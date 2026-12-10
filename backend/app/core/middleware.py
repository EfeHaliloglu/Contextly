"""Pure ASGI middleware: CSRF protection and security headers."""

import base64
import hashlib
import hmac
import re
from collections.abc import Iterable
from http.cookies import SimpleCookie

from starlette.datastructures import Headers, MutableHeaders
from starlette.middleware.gzip import GZipMiddleware
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.core.cookies import CSRF_COOKIE, CSRF_HEADER
from app.core.errors import error_response

UNSAFE_METHODS = frozenset({"POST", "PUT", "PATCH", "DELETE"})
# No session (and no CSRF cookie) exists yet on these: only the Origin is checked.
CSRF_EXEMPT = frozenset({"/api/v1/auth/login", "/api/v1/auth/register", "/api/v1/demo/answer"})


class CSRFMiddleware:
    """Unsafe API requests must come from our origin and echo the CSRF cookie in a header.

    The CSRF cookie is SameSite=Strict and readable by our JavaScript only (same origin),
    so another site can neither read it nor make the browser send a matching header.
    """

    def __init__(self, app: ASGIApp, allowed_origins: Iterable[str]) -> None:
        self.app = app
        self.allowed_origins = frozenset(o.rstrip("/") for o in allowed_origins)

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if (
            scope["type"] != "http"
            or scope["method"] not in UNSAFE_METHODS
            or not scope["path"].startswith("/api/")
        ):
            await self.app(scope, receive, send)
            return

        headers = Headers(scope=scope)
        origin = (headers.get("origin") or "").rstrip("/")
        if origin not in self.allowed_origins:
            response = error_response(
                403, "origin_rejected", "This request did not come from Contextly."
            )
            await response(scope, receive, send)
            return

        if scope["path"] not in CSRF_EXEMPT:
            cookies = SimpleCookie(headers.get("cookie") or "")
            expected = cookies[CSRF_COOKIE].value if CSRF_COOKIE in cookies else ""
            sent = headers.get(CSRF_HEADER) or ""
            if not expected or not hmac.compare_digest(expected, sent):
                response = error_response(
                    403, "csrf_failed", "Your session check failed. Please reload the page."
                )
                await response(scope, receive, send)
                return

        await self.app(scope, receive, send)


_INLINE_SCRIPT = re.compile(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", re.S | re.I)


def inline_script_hashes(html: str) -> list[str]:
    """CSP hashes for the inline bootstrap script(s) of the SPA shell."""
    out = []
    for body in _INLINE_SCRIPT.findall(html):
        digest = base64.b64encode(hashlib.sha256(body.encode("utf-8")).digest()).decode()
        out.append(f"'sha256-{digest}'")
    return out


def build_csp(script_hashes: Iterable[str] = ()) -> str:
    """Everything from our own origin only; fonts and 3D code are bundled, no CDNs."""
    script_src = " ".join(["'self'", *script_hashes])
    return "; ".join(
        [
            "default-src 'self'",
            f"script-src {script_src}",
            # Svelte transitions set inline style attributes.
            "style-src 'self' 'unsafe-inline'",
            "img-src 'self' data: blob:",
            "font-src 'self'",
            "connect-src 'self'",
            "media-src 'self' blob:",
            "worker-src 'self' blob:",
            "object-src 'none'",
            "base-uri 'self'",
            "form-action 'self'",
            "frame-ancestors 'none'",
        ]
    )


class SecurityHeadersMiddleware:
    def __init__(self, app: ASGIApp, csp: str, hsts: bool) -> None:
        self.app = app
        self.headers = {
            "Content-Security-Policy": csp,
            "X-Content-Type-Options": "nosniff",
            "Referrer-Policy": "same-origin",
            "X-Frame-Options": "DENY",
            "Cross-Origin-Opener-Policy": "same-origin",
            "Permissions-Policy": "camera=(), microphone=(), geolocation=(), payment=()",
        }
        if hsts:
            self.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        async def send_with_headers(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = MutableHeaders(scope=message)
                for name, value in self.headers.items():
                    headers.setdefault(name, value)
                if scope["path"].startswith("/api/"):
                    headers.setdefault("Cache-Control", "no-store")
            await send(message)

        await self.app(scope, receive, send_with_headers)


class StaticGZipMiddleware:
    """Gzip for the built frontend (HTML, JS, CSS), never for /api.

    API bodies are left alone on purpose: compressing responses that mix secrets with
    reflected input is how BREACH-style attacks work, and the JSON is small anyway.
    """

    def __init__(self, app: ASGIApp, minimum_size: int = 1024) -> None:
        self.app = app
        self.gzip = GZipMiddleware(app, minimum_size=minimum_size)

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "http" and not scope["path"].startswith("/api/"):
            await self.gzip(scope, receive, send)
        else:
            await self.app(scope, receive, send)
