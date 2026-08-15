from __future__ import annotations

import asyncio
from typing import Any

from fastmcp import FastMCP

from app.mcp.servers.hotel_provider import (
    search_hotels_hotelbeds,
)


# ==================================================================
# MCP SERVER
# ==================================================================

mcp = FastMCP(
    name="Hotel MCP Server"
)


# ==================================================================
# MOCK HOTEL DATABASE
#
# Kept intentionally for:
# - existing tests
# - fallback/development
# - future-date planning while the live integration is validated
# ==================================================================

HOTELS = [
    {
        "hotel_id": "H001",
        "name": "Tokyo Grand Hotel",
        "city": "Tokyo",
        "country": "Japan",
        "area": "Shinjuku",
        "rating": 5,
        "price_per_night": 18000,
        "currency": "JPY",
        "amenities": [
            "WiFi",
            "Pool",
            "Gym",
            "Restaurant",
        ],
        "check_in": "2026-09-15",
        "check_out": "2026-09-20",
    },
    {
        "hotel_id": "H002",
        "name": "Shinjuku Business Hotel",
        "city": "Tokyo",
        "country": "Japan",
        "area": "Shinjuku",
        "rating": 4,
        "price_per_night": 12000,
        "currency": "JPY",
        "amenities": [
            "WiFi",
            "Restaurant",
        ],
        "check_in": "2026-09-15",
        "check_out": "2026-09-20",
    },
    {
        "hotel_id": "H003",
        "name": "Tokyo Budget Inn",
        "city": "Tokyo",
        "country": "Japan",
        "area": "Asakusa",
        "rating": 3,
        "price_per_night": 7500,
        "currency": "JPY",
        "amenities": [
            "WiFi",
        ],
        "check_in": "2026-09-15",
        "check_out": "2026-09-20",
    },
]


# ==================================================================
# TOOL 1: SEARCH MOCK HOTELS
# ==================================================================


@mcp.tool
async def search_hotels(
    city: str,
    check_in: str,
    check_out: str,
) -> list[dict[str, Any]]:
    """
    Search the existing mock hotel database.

    This tool is kept for development and fallback.
    """

    city_normalized = city.strip().lower()

    results = [
        hotel
        for hotel in HOTELS
        if hotel["city"].lower()
        == city_normalized
    ]

    return [
        {
            **hotel,
            "check_in": check_in,
            "check_out": check_out,
        }
        for hotel in results
    ]


# ==================================================================
# TOOL 2: SEARCH LIVE HOTELS
# ==================================================================


@mcp.tool
async def search_hotels_live(
    city: str,
    check_in: str,
    check_out: str,
    adults: int = 1,
    rooms: int = 1,
) -> list[dict[str, Any]]:
    """
    Search live hotel availability through Hotelbeds.

    Destination codes are resolved by the Hotelbeds destination
    resolver before the provider availability request is made.

    The Hotelbeds provider performs the actual API request
    and normalizes the response into TripAI hotel records.
    """

    return await asyncio.to_thread(
        search_hotels_hotelbeds,
        city,
        check_in,
        check_out,
        adults,
        rooms,
    )


# ==================================================================
# TOOL 3: GET HOTEL DETAILS
# ==================================================================


@mcp.tool
async def get_hotel_details(
    hotel_id: str,
) -> dict[str, Any] | None:
    """
    Get detailed information about a mock hotel.
    """

    for hotel in HOTELS:
        if (
            hotel["hotel_id"].upper()
            == hotel_id.upper()
        ):
            return hotel

    return None


# ==================================================================
# TOOL 4: COMPARE HOTELS
# ==================================================================


@mcp.tool
async def compare_hotels(
    hotel_ids: list[str],
) -> list[dict[str, Any]]:
    """
    Compare mock hotels by price and rating.
    """

    selected = []

    for hotel_id in hotel_ids:

        for hotel in HOTELS:

            if (
                hotel["hotel_id"].upper()
                == hotel_id.upper()
            ):
                selected.append(hotel)

    return sorted(
        selected,
        key=lambda hotel: (
            hotel["price_per_night"],
            -hotel["rating"],
        ),
    )


# ==================================================================
# RUN SERVER
# ==================================================================


if __name__ == "__main__":
    mcp.run(
        transport="http",
        host="0.0.0.0",
        port=8002,
    )
