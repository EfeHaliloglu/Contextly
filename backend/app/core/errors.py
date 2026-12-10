"""One error shape for the whole API: {"error": {"code": "...", "message": "..."}}.

Messages are plain English and safe to show to the learner as they are.
"""

from http import HTTPStatus
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


class AppError(Exception):
    def __init__(
        self,
        status: int,
        code: str,
        message: str,
        *,
        headers: dict[str, str] | None = None,
        clear_auth: bool = False,
    ) -> None:
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message
        self.headers = headers
        self.clear_auth = clear_auth  # also delete the auth cookies in the response


def error_body(code: str, message: str, **extra: Any) -> dict[str, Any]:
    return {"error": {"code": code, "message": message, **extra}}


def error_response(
    status: int, code: str, message: str, headers: dict[str, str] | None = None, **extra: Any
) -> JSONResponse:
    return JSONResponse(error_body(code, message, **extra), status_code=status, headers=headers)


_STATUS_CODES = {
    400: ("bad_request", "The request is not valid."),
    401: ("not_authenticated", "Please log in."),
    403: ("forbidden", "You can't do that."),
    404: ("not_found", "We couldn't find that."),
    405: ("method_not_allowed", "This action is not allowed here."),
    409: ("conflict", "This clashes with something that already exists."),
    429: ("too_many_requests", "Too many requests. Please wait a moment and try again."),
}


def _field_message(err: dict[str, Any]) -> str:
    field = str(err["loc"][-1]) if err.get("loc") else "value"
    msg = str(err.get("msg", "is not valid"))
    msg = msg.removeprefix("Value error, ")
    return f"{field}: {msg}"


def install_error_handlers(app: FastAPI) -> None:
    # Imported here to avoid a cycle (cookies -> config -> ...).
    from app.core.cookies import clear_auth_cookies

    @app.exception_handler(AppError)
    async def _app_error(request: Request, exc: AppError) -> JSONResponse:
        response = error_response(exc.status, exc.code, exc.message, exc.headers)
        if exc.clear_auth:
            clear_auth_cookies(request.app.state.settings, response)
        return response

    @app.exception_handler(StarletteHTTPException)
    async def _http_error(_: Request, exc: StarletteHTTPException) -> JSONResponse:
        default_code, default_message = _STATUS_CODES.get(
            exc.status_code,
            ("error", HTTPStatus(exc.status_code).phrase),
        )
        message = exc.detail if isinstance(exc.detail, str) and exc.status_code != 404 else None
        return error_response(
            exc.status_code,
            default_code,
            message or default_message,
            headers=getattr(exc, "headers", None),
        )

    @app.exception_handler(RequestValidationError)
    async def _validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
        errors = [dict(e) for e in exc.errors()]
        fields = [_field_message(e) for e in errors]
        message = fields[0] if len(fields) == 1 else "Some fields are not valid."
        return error_response(422, "validation_error", message, fields=fields)
