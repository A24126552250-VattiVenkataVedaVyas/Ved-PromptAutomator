"""FastAPI application: middleware, error handlers and health endpoint."""
import logging
import math
import time
from uuid import uuid4

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse, Response
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.routes import router, warm_up
from app.config import get_settings
from app.core.logging_config import configure_logging
from app.core.rate_limit import SlidingWindowRateLimiter

configure_logging()
logger = logging.getLogger("promptguard")
settings = get_settings()
API_VERSION = "1.0.0"
_DOC_PATHS = {"/docs", "/openapi.json"}

@asynccontextmanager
async def lifespan(_app: FastAPI):
    warm_up()
    yield
app = FastAPI(
    lifespan=lifespan,
    title="PromptAutomator API",
    description="Safety-aware analysis of AI automation across e-commerce, medical and quantum-computing domains.",
    version=API_VERSION,
    docs_url=None if settings.is_production else "/docs",
    openapi_url=None if settings.is_production else "/openapi.json",
    redoc_url=None,
)
app.state.rate_limiter = SlidingWindowRateLimiter(settings.rate_limit_per_minute)


def _request_id(request: Request) -> str | None:
    return getattr(request.state, "request_id", None)


def _error(request: Request, status_code: int, detail: str, **extra: object) -> JSONResponse:
    return JSONResponse(status_code=status_code, content={"detail": detail, "request_id": _request_id(request), **extra})


def _apply_security_headers(response: Response, request: Request, request_id: str) -> None:
    response.headers["X-Request-ID"] = request_id
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Cache-Control"] = "no-store"
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
    if request.url.path not in _DOC_PATHS:  # Swagger UI needs external assets in development
        response.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
    if settings.is_production:
        response.headers["Strict-Transport-Security"] = "max-age=63072000; includeSubDomains"


@app.middleware("http")
async def request_context(request: Request, call_next):
    request_id = str(uuid4())
    request.state.request_id = request_id
    started = time.perf_counter()
    # Request bodies are deliberately never logged: they may contain sensitive data.
    response: Response | None = None

    length = request.headers.get("content-length")
    if length is not None and (not length.isdigit() or int(length) > settings.max_request_bytes):
        response = _error(request, 413, "Request body is too large.")

    if response is None and request.url.path.startswith("/api/v1/analyze"):
        client = request.client.host if request.client else "unknown"
        retry_after = request.app.state.rate_limiter.check(client)
        if retry_after > 0:
            response = _error(request, 429, "Too many requests. Please wait a moment and try again.")
            response.headers["Retry-After"] = str(math.ceil(retry_after))

    if response is None:
        try:
            response = await call_next(request)
        except Exception:
            logger.exception("Unhandled error on %s %s", request.method, request.url.path)
            response = _error(request, 500, "An unexpected server error occurred.")

    _apply_security_headers(response, request, request_id)
    logger.info(
        "%s %s -> %d (%.0f ms) request_id=%s",
        request.method,
        request.url.path,
        response.status_code,
        (time.perf_counter() - started) * 1000,
        request_id,
    )
    return response


# Added last so CORS is the outermost layer and also covers 413/429 responses.
app.add_middleware(GZipMiddleware, minimum_size=1024)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "X-Request-ID"],
    expose_headers=["X-Request-ID", "Retry-After"],
)
app.include_router(router)


@app.exception_handler(StarletteHTTPException)
async def http_error_handler(request: Request, exc: StarletteHTTPException):
    detail = exc.detail if isinstance(exc.detail, str) else "The request could not be processed."
    return _error(request, exc.status_code, detail)


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    # Only location and message are returned; the submitted input is never echoed back.
    errors = [{"field": ".".join(str(part) for part in err["loc"][1:]), "message": err["msg"]} for err in exc.errors()]
    return _error(request, 422, "The request was invalid. Please check your question and try again.", errors=errors)


@app.exception_handler(Exception)
async def unexpected_error_handler(request: Request, exc: Exception):
    logger.exception("Unhandled application error on %s", request.url.path)
    return _error(request, 500, "An unexpected server error occurred.")


@app.get("/api/v1/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok", "service": "promptautomator-api", "version": API_VERSION}
