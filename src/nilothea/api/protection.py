"""Limits, headers, error shape and the privacy-safe trace that surround every request."""

import json
import logging
import time
import uuid
from collections import OrderedDict

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

MAX_BODY = 4096
QUESTIONS_PER_MINUTE = 30
HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Content-Security-Policy": "default-src 'none'; frame-ancestors 'none'",
}
# The interactive API page loads its own scripts, so it cannot use the strict policy above.
DOCS = {"/docs", "/redoc"}
CODES = {404: "not_found", 405: "not_allowed", 413: "too_large", 422: "invalid_request", 429: "too_many_requests"}

trace_log = logging.getLogger("nilothea.trace")


class RateLimit:
    """Questions per address per minute, in memory only. Addresses are never written down.

    One process is enough for the pilot; several processes would need a shared counter.
    """

    def __init__(self, limit: int = QUESTIONS_PER_MINUTE, window: float = 60, remember: int = 10_000):
        self._limit, self._window, self._remember = limit, window, remember
        self._seen: OrderedDict[str, tuple[float, int]] = OrderedDict()

    def allow(self, address: str, now: float | None = None) -> bool:
        now = time.monotonic() if now is None else now
        started, count = self._seen.pop(address, (now, 0))
        if now - started >= self._window:
            started, count = now, 0
        self._seen[address] = (started, count + 1)
        while len(self._seen) > self._remember:
            self._seen.popitem(last=False)
        return count < self._limit


def _error(request: Request, status: int, message: str) -> JSONResponse:
    code = CODES.get(status, "unavailable" if status >= 500 else "refused")
    trace_id = getattr(request.state, "trace_id", "")
    return JSONResponse({"error": {"code": code, "message": message, "trace_id": trace_id}}, status)


def protect(app: FastAPI) -> None:
    app.state.rate_limit = RateLimit()

    @app.middleware("http")
    async def guard(request: Request, call_next):
        request.state.trace_id = uuid.uuid4().hex
        request.state.started = time.perf_counter()
        if request.method == "POST":
            length = request.headers.get("content-length", "")
            address = request.client.host if request.client else "unknown"
            if not length.isdigit() or int(length) > MAX_BODY:  # also refuses bodies of unknown length
                response = _error(request, 413, f"The request may hold at most {MAX_BODY} bytes.")
            elif not app.state.rate_limit.allow(address):
                response = _error(request, 429, "Too many questions. Please wait a minute.")
            else:
                response = await _run(request, call_next)
        else:
            response = await _run(request, call_next)
        for name, value in HEADERS.items():
            if not (name == "Content-Security-Policy" and request.url.path in DOCS):
                response.headers[name] = value
        response.headers["X-Trace-Id"] = request.state.trace_id
        return response

    async def _run(request: Request, call_next):
        try:
            return await call_next(request)
        except Exception:  # details go to our log, never to the visitor
            logging.getLogger("nilothea.error").exception("trace %s", request.state.trace_id)
            return _error(request, 500, "Something went wrong on our side.")

    @app.exception_handler(HTTPException)
    async def http_error(request: Request, exc: HTTPException):
        return _error(request, exc.status_code, str(exc.detail))

    @app.exception_handler(RequestValidationError)
    async def invalid(request: Request, exc: RequestValidationError):
        fields = sorted({".".join(str(p) for p in e["loc"]) for e in exc.errors()})
        return _error(request, 422, f"Please check: {', '.join(fields)}")


def trace(request: Request, **facts) -> None:
    """One line per question. The question itself and the words in it are never recorded."""
    took = round((time.perf_counter() - request.state.started) * 1000, 1)
    trace_log.info(json.dumps({"trace_id": request.state.trace_id, "ms": took, **facts}, ensure_ascii=False))
