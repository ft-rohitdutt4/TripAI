from __future__ import annotations

import asyncio
from typing import Any

import requests
from fastmcp import FastMCP

from app.config import get_settings


# ==================================================================
# MCP SERVER
# ==================================================================

mcp = FastMCP(
    name="Flight MCP Server"
)


# ==================================================================
# MOCK FLIGHT DATABASE
# ==================================================================

FLIGHTS = [

    # --------------------------------------------------------------
    # Delhi → Mumbai
    # --------------------------------------------------------------

    {
        "flight_id": "AI101",
        "airline": "Air India",
        "origin": "DEL",
        "destination": "BOM",
        "departure_time": "06:30",
        "arrival_time": "08:45",
        "duration_minutes": 135,
        "price": 6500,
        "currency": "INR",
        "stops": 0,
    },

    {
        "flight_id": "6E201",
        "airline": "IndiGo",
        "origin": "DEL",
        "destination": "BOM",
        "departure_time": "09:15",
        "arrival_time": "11:25",
        "duration_minutes": 130,
        "price": 5200,
        "currency": "INR",
        "stops": 0,
    },

    {
        "flight_id": "UK301",
        "airline": "Vistara",
        "origin": "DEL",
        "destination": "BOM",
        "departure_time": "14:00",
        "arrival_time": "16:15",
        "duration_minutes": 135,
        "price": 7200,
        "currency": "INR",
        "stops": 0,
    },

    # --------------------------------------------------------------
    # Delhi → Bangalore
    # --------------------------------------------------------------

    {
        "flight_id": "AI401",
        "airline": "Air India",
        "origin": "DEL",
        "destination": "BLR",
        "departure_time": "07:00",
        "arrival_time": "09:45",
        "duration_minutes": 165,
        "price": 7800,
        "currency": "INR",
        "stops": 0,
    },

    {
        "flight_id": "6E501",
        "airline": "IndiGo",
        "origin": "DEL",
        "destination": "BLR",
        "departure_time": "11:30",
        "arrival_time": "14:20",
        "duration_minutes": 170,
        "price": 6100,
        "currency": "INR",
        "stops": 0,
    },

    # --------------------------------------------------------------
    # Delhi → Tokyo
    # --------------------------------------------------------------

    {
        "flight_id": "AI358",
        "airline": "Air India",
        "origin": "DEL",
        "destination": "TYO",
        "departure_time": "18:20",
        "arrival_time": "05:55+1",
        "duration_minutes": 515,
        "price": 65000,
        "currency": "INR",
        "stops": 0,
    },

    {
        "flight_id": "NH838",
        "airline": "ANA",
        "origin": "DEL",
        "destination": "TYO",
        "departure_time": "18:00",
        "arrival_time": "05:55+1",
        "duration_minutes": 505,
        "price": 72000,
        "currency": "INR",
        "stops": 0,
    },

    {
        "flight_id": "JL030",
        "airline": "Japan Airlines",
        "origin": "DEL",
        "destination": "TYO",
        "departure_time": "19:05",
        "arrival_time": "06:45+1",
        "duration_minutes": 510,
        "price": 70000,
        "currency": "INR",
        "stops": 0,
    },

    # --------------------------------------------------------------
    # Tokyo → Delhi
    #
    # Mock return-flight data for the future-trip flow.
    # --------------------------------------------------------------

    {
        "flight_id": "AI357",
        "airline": "Air India",
        "origin": "TYO",
        "destination": "DEL",
        "departure_time": "10:00",
        "arrival_time": "16:00",
        "duration_minutes": 540,
        "price": 67000,
        "currency": "INR",
        "stops": 0,
    },

    {
        "flight_id": "NH837",
        "airline": "ANA",
        "origin": "TYO",
        "destination": "DEL",
        "departure_time": "10:30",
        "arrival_time": "16:45",
        "duration_minutes": 555,
        "price": 74000,
        "currency": "INR",
        "stops": 0,
    },

    {
        "flight_id": "JL029",
        "airline": "Japan Airlines",
        "origin": "TYO",
        "destination": "DEL",
        "departure_time": "11:15",
        "arrival_time": "17:30",
        "duration_minutes": 555,
        "price": 71000,
        "currency": "INR",
        "stops": 0,
    },
]


# ==================================================================
# TOOL 1: FUTURE FLIGHTS
# ==================================================================


@mcp.tool
async def search_flights(
    origin: str,
    destination: str,
    departure_date: str,
) -> list[dict[str, Any]]:
    """
    Search the project's future-trip flight dataset.

    This remains mock-backed for future travel planning.
    """

    origin = origin.upper()

    destination = destination.upper()

    results = [
        flight
        for flight in FLIGHTS
        if (
            flight["origin"] == origin
            and flight["destination"]
            == destination
        )
    ]

    return [
        {
            **flight,
            "departure_date": departure_date,
        }
        for flight in results
    ]


# ==================================================================
# TOOL 2: FLIGHT DETAILS
# ==================================================================


@mcp.tool
async def get_flight_details(
    flight_id: str,
) -> dict[str, Any] | None:
    """
    Get detailed information about a mock flight.
    """

    for flight in FLIGHTS:

        if (
            flight["flight_id"].upper()
            == flight_id.upper()
        ):
            return flight

    return None


# ==================================================================
# TOOL 3: COMPARE FLIGHTS
# ==================================================================


@mcp.tool
async def compare_flights(
    flight_ids: list[str],
) -> list[dict[str, Any]]:
    """
    Compare mock flights by price and duration.
    """

    selected = []

    for flight_id in flight_ids:

        for flight in FLIGHTS:

            if (
                flight["flight_id"].upper()
                == flight_id.upper()
            ):
                selected.append(
                    flight
                )

    return sorted(
        selected,
        key=lambda flight: (
            flight["price"],
            flight["duration_minutes"],
        ),
    )


# ==================================================================
# AVIATIONSTACK
# ==================================================================


def _call_aviationstack(
    params: dict[str, Any],
) -> dict[str, Any]:
    """
    Perform a synchronous Aviationstack request.
    """

    settings = get_settings()

    if not settings.aviationstack_api_key:
        raise RuntimeError(
            "AVIATIONSTACK_API_KEY is not configured."
        )

    request_params = {
        "access_key": settings.aviationstack_api_key,
        **params,
    }

    response = requests.get(
        "http://api.aviationstack.com/v1/flights",
        params=request_params,
        timeout=20,
    )

    response.raise_for_status()

    payload = response.json()

    if "error" in payload:

        error = payload["error"]

        raise RuntimeError(
            "Aviationstack API error: "
            f"{error.get('code', 'unknown')} - "
            f"{error.get('message', 'unknown error')}"
        )

    return payload


def _normalize_realtime_flight(
    flight: dict[str, Any],
) -> dict[str, Any]:
    """
    Normalize an Aviationstack result.
    """

    departure = flight.get(
        "departure",
        {},
    )

    arrival = flight.get(
        "arrival",
        {},
    )

    airline = flight.get(
        "airline",
        {},
    )

    flight_info = flight.get(
        "flight",
        {},
    )

    return {
        "flight_id": (
            flight_info.get("iata")
            or flight_info.get("icao")
            or flight_info.get("number")
        ),

        "flight_number": (
            flight_info.get("number")
        ),

        "airline": (
            airline.get("name")
        ),

        "airline_iata": (
            airline.get("iata")
        ),

        "origin": (
            departure.get("iata")
        ),

        "origin_airport": (
            departure.get("airport")
        ),

        "destination": (
            arrival.get("iata")
        ),

        "destination_airport": (
            arrival.get("airport")
        ),

        "flight_date": (
            flight.get("flight_date")
        ),

        "flight_status": (
            flight.get("flight_status")
        ),

        "departure_time": (
            departure.get("scheduled")
        ),

        "arrival_time": (
            arrival.get("scheduled")
        ),

        "departure_terminal": (
            departure.get("terminal")
        ),

        "departure_gate": (
            departure.get("gate")
        ),

        "arrival_terminal": (
            arrival.get("terminal")
        ),

        "arrival_gate": (
            arrival.get("gate")
        ),

        "price": None,

        "currency": None,

        "stops": None,

        "source": "aviationstack",
    }


# ==================================================================
# TOOL 4: REAL-TIME FLIGHTS
# ==================================================================


@mcp.tool
async def get_realtime_flights(
    departure_airport: str | None = None,
    arrival_airport: str | None = None,
    flight_number: str | None = None,
    flight_status: str | None = None,
    flight_date: str | None = None,
    limit: int = 10,
) -> list[dict[str, Any]]:
    """
    Retrieve real-time/current Aviationstack flight data.
    """

    limit = max(
        1,
        min(limit, 100),
    )

    params: dict[str, Any] = {
        "limit": limit,
    }

    if departure_airport:
        params["dep_iata"] = (
            departure_airport.upper()
        )

    if arrival_airport:
        params["arr_iata"] = (
            arrival_airport.upper()
        )

    if flight_number:
        params["flight_iata"] = (
            flight_number.upper()
        )

    if flight_status:
        params["flight_status"] = (
            flight_status
        )

    if flight_date:
        params["flight_date"] = (
            flight_date
        )

    payload = await asyncio.to_thread(
        _call_aviationstack,
        params,
    )

    flights = payload.get(
        "data",
        [],
    )

    return [
        _normalize_realtime_flight(
            flight
        )
        for flight in flights
    ]


# ==================================================================
# RUN SERVER
# ==================================================================


if __name__ == "__main__":

    mcp.run(
        transport="http",
        host="0.0.0.0",
        port=8001,
    )