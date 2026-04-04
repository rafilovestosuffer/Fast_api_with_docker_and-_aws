"""
Insurance Premium Prediction API — main application entry point.
"""

import time
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Depends, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from loguru import logger
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from prometheus_fastapi_instrumentator import Instrumentator

from core.config import get_settings
from core.logging import setup_logging
from core.security import verify_api_key
from schema.user_input import UserInput
from schema.prediction_response import PredictionResponse
from model.predict import predict_output, model, MODEL_VERSION

settings = get_settings()
limiter  = Limiter(key_func=get_remote_address, default_limits=[settings.RATE_LIMIT])


# ── Lifespan (startup / shutdown) ─────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    if model is None:
        logger.warning("Model not loaded — run `python -m model.train` first")
    else:
        logger.info(f"Model loaded — version {MODEL_VERSION}")
    yield
    logger.info("Shutting down application")


# ── App factory ───────────────────────────────────────────────────────────────
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Predict insurance premium category (Low / Medium / High) from user health & demographic data.",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# ── Prometheus metrics at /metrics ────────────────────────────────────────────
Instrumentator().instrument(app).expose(app)


# ── Middleware: request ID + latency logging ──────────────────────────────────
@app.middleware("http")
async def request_middleware(request: Request, call_next):
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id
    start = time.perf_counter()

    with logger.contextualize(request_id=request_id):
        logger.info(f"→ {request.method} {request.url.path}")
        response = await call_next(request)
        elapsed = (time.perf_counter() - start) * 1000
        logger.info(f"← {response.status_code} ({elapsed:.1f}ms)")

    response.headers["X-Request-ID"] = request_id
    response.headers["X-Response-Time"] = f"{elapsed:.1f}ms"
    return response


# ── Global exception handlers ─────────────────────────────────────────────────
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.warning(f"Validation error on {request.url.path}: {exc.errors()}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": exc.errors(), "body": str(exc.body)},
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    logger.exception(f"Unhandled error on {request.url.path}: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error. Check logs for details."},
    )


# ── Routes ────────────────────────────────────────────────────────────────────
@app.get("/", tags=["General"])
async def home():
    return {"message": settings.APP_NAME, "version": settings.APP_VERSION}


@app.get("/health", tags=["General"])
async def health_check():
    return {
        "status": "ok",
        "version": MODEL_VERSION,
        "model_loaded": model is not None,
    }


@app.post(
    "/predict",
    response_model=PredictionResponse,
    tags=["Prediction"],
    summary="Predict insurance premium category",
    dependencies=[Depends(verify_api_key)],
)
@limiter.limit(settings.RATE_LIMIT)
async def predict_premium(data: UserInput, request: Request):
    user_input = {
        "bmi":            data.bmi,
        "age_group":      data.age_group,
        "lifestyle_risk": data.lifestyle_risk,
        "city_tier":      data.city_tier,
        "income_lpa":     data.income_lpa,
        "occupation":     data.occupation,
    }

    logger.info(f"Predicting for input: {user_input}")

    if model is None:
        raise RuntimeError("Model is not loaded.")

    prediction = predict_output(user_input)
    logger.info(f"Prediction result: {prediction['predicted_category']} ({prediction['confidence']:.2%})")
    return prediction
