import logging
from uuid import uuid4
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.api.routes import router
from app.config import get_settings
from app.core.exceptions import PromptGuardError
from app.core.logging_config import configure_logging

configure_logging()
logger = logging.getLogger("promptguard")
settings = get_settings()

app = FastAPI(
    title="PromptGuard AI API",
    description="Safety-aware analysis of AI automation across e-commerce, medical and quantum-computing domains.",
    version="1.0.0",
    docs_url="/docs" if settings.app_env != "production" else None,
    redoc_url=None,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "X-Request-ID"],
)
app.include_router(router)


@app.middleware("http")
async def request_context(request: Request, call_next):
    # Reject unexpectedly large JSON requests before parsing; no request body is logged.
    content_length = request.headers.get("content-length")
    if content_length and content_length.isdigit() and int(content_length) > 65536:
        return JSONResponse(status_code=413, content={"detail": "Request body is too large."})
    # Deliberately avoid logging request bodies: they may contain sensitive data.
    request_id = str(uuid4())
    request.state.request_id = request_id
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


@app.exception_handler(Exception)
async def unexpected_error_handler(request: Request, exc: Exception):
    logger.exception("Unhandled application error on %s", request.url.path)
    return JSONResponse(status_code=500, content={"detail": "An unexpected server error occurred."})


@app.get("/api/v1/health", tags=["health"])
def health():
    return {"status": "ok", "service": "promptguard-ai", "version": "1.0.0"}
