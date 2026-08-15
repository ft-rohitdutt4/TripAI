from fastapi import APIRouter

from app.config import get_settings
from app.db.redis import check_redis_connection
from app.db.session import check_database_connection
from app.mcp.servers.hotel_destination_resolver import (
    resolve_hotelbeds_destination_code,
)


router = APIRouter()

settings = get_settings()


@router.get("/health")
async def health() -> dict:
    return {
        "status": "ok",
        "service": settings.app_name,
        "version": settings.app_version,
        "environment": settings.environment,
    }


@router.get("/ready")
async def readiness() -> dict:
    database_ok = await check_database_connection()
    redis_ok = await check_redis_connection()

    ready = database_ok and redis_ok

    return {
        "status": "ready" if ready else "not_ready",
        "dependencies": {
            "database": database_ok,
            "redis": redis_ok,
        },
    }


@router.get("/health/apis")
async def api_health() -> dict:
    hotel_sample_destinations = {
        city: resolve_hotelbeds_destination_code(
            city
        )
        for city in (
            "Mumbai",
            "Dubai",
            "Bengaluru",
            "Tokyo",
        )
    }

    dependencies = {
        "aviationstack": {
            "configured": bool(
                settings.aviationstack_api_key
            ),
            "mcp_url_configured": bool(
                settings.flight_mcp_url
            ),
        },
        "hotelbeds": {
            "configured": bool(
                settings.hotelbeds_api_key
                and settings.hotelbeds_secret
            ),
            "mcp_url_configured": bool(
                settings.hotel_mcp_url
            ),
            "sample_destination_codes": (
                hotel_sample_destinations
            ),
        },
        "itinerary_research": {
            "configured": bool(
                settings.tavily_api_key
                and settings.tavily_mcp_url
            ),
        },
    }

    ready = all(
        dependency["configured"]
        for dependency in dependencies.values()
    )

    return {
        "status": (
            "ready"
            if ready
            else "not_ready"
        ),
        "api_only": settings.tripai_api_only,
        "dependencies": dependencies,
    }
