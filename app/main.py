from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes.health import (
    router as health_router,
)

from app.api.routes.trips import (
    router as trips_router,
)

from app.config import get_settings

from app.db.redis import close_redis

from app.logging import configure_logging


settings = get_settings()


# ==================================================================
# LIFESPAN
# ==================================================================


@asynccontextmanager
async def lifespan(
    app: FastAPI,
):
    """
    Application startup/shutdown lifecycle.

    Startup:
        Configure application logging.

    Shutdown:
        Close Redis connections.
    """

    configure_logging()

    yield

    await close_redis()


# ==================================================================
# FASTAPI APPLICATION
# ==================================================================


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "Production-grade multi-agent "
        "travel planning system"
    ),
    lifespan=lifespan,
)


# ==================================================================
# ROUTES
# ==================================================================


app.include_router(
    health_router
)

app.include_router(
    trips_router
)