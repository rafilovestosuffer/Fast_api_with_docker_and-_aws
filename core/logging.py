"""
Loguru logging setup — structured JSON in production, human-readable in dev.
"""

import sys
from loguru import logger
from core.config import get_settings


def setup_logging():
    settings = get_settings()
    logger.remove()

    fmt = (
        '{"time":"{time:YYYY-MM-DD HH:mm:ss}", "level":"{level}", '
        '"request_id":"{extra[request_id]}", "message":"{message}"}'
        if settings.LOG_JSON
        else "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
             "<level>{level: <8}</level> | "
             "<cyan>{extra[request_id]}</cyan> | "
             "{message}"
    )

    logger.configure(extra={"request_id": "-"})
    logger.add(
        sys.stdout,
        format=fmt,
        level=settings.LOG_LEVEL,
        colorize=not settings.LOG_JSON,
        enqueue=True,
    )
    logger.add(
        "logs/app.log",
        format=fmt,
        level=settings.LOG_LEVEL,
        rotation="10 MB",
        retention="30 days",
        compression="zip",
        enqueue=True,
    )
