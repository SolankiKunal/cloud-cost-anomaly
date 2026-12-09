import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.logging_config import setup_logging
from app.routes import (
    health,
    costs,
    forecast,
    anomalies,
    dashboard,
    prediction,
    detection,
    root_cause,
    performance,
)



setup_logging()

logger = logging.getLogger(__name__)


app = FastAPI(
    title="Cloud Cost Anomaly Prediction API",
    description=(
        "Production-style API for cloud cost "
        "forecasting and anomaly detection."
    ),
    version="1.0.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(
    request: Request,
    exc: Exception,
):
    logger.exception(
        "Unhandled exception: %s",
        exc,
    )

    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error"
        },
    )


app.include_router(health.router)
app.include_router(costs.router)
app.include_router(forecast.router)
app.include_router(anomalies.router)
app.include_router(dashboard.router)
app.include_router(prediction.router)
app.include_router(detection.router)
app.include_router(root_cause.router)
app.include_router(performance.router)



@app.get("/")
def root():
    return {
        "message": "Cloud Cost Anomaly Prediction API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
    }
