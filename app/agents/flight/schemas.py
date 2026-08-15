from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


# ================================================================
# TOOL NAMES
# ================================================================

FlightToolName = Literal[
    "search_flights",
    "get_realtime_flights",
    "get_flight_details",
    "compare_flights",
]


# ================================================================
# BASE MODEL
# ================================================================


class StrictBaseModel(BaseModel):
    """
    Base model configured for strict JSON schema generation.
    """

    model_config = ConfigDict(
        extra="forbid"
    )


# ================================================================
# SEARCH FLIGHTS
# ================================================================


class SearchFlightsArguments(
    StrictBaseModel
):

    origin: str = Field(
        description=(
            "Origin airport/city code."
        )
    )

    destination: str = Field(
        description=(
            "Destination airport/city code."
        )
    )

    departure_date: str = Field(
        description=(
            "Departure date in YYYY-MM-DD format."
        )
    )


# ================================================================
# REALTIME FLIGHTS
# ================================================================


class GetRealtimeFlightsArguments(
    StrictBaseModel
):
    """
    Arguments for the live Aviationstack search.
    """

    departure_airport: str | None = Field(
        default=None,
        description=(
            "Departure airport IATA code, "
            "for example DEL."
        )
    )

    arrival_airport: str | None = Field(
        default=None,
        description=(
            "Arrival airport IATA code, "
            "for example BOM."
        )
    )

    flight_number: str | None = Field(
        default=None,
        description=(
            "Specific flight number."
        )
    )

    flight_status: str | None = Field(
        default=None,
        description=(
            "Optional flight status."
        )
    )

    flight_date: str | None = Field(
        default=None,
        description=(
            "Flight date in YYYY-MM-DD format."
        )
    )

    limit: int = Field(
        default=10,
        ge=1,
        le=100,
        description=(
            "Maximum number of realtime results."
        )
    )


# ================================================================
# FLIGHT DETAILS
# ================================================================


class GetFlightDetailsArguments(
    StrictBaseModel
):

    flight_id: str = Field(
        description=(
            "Unique flight identifier."
        )
    )


# ================================================================
# COMPARE FLIGHTS
# ================================================================


class CompareFlightsArguments(
    StrictBaseModel
):

    flight_ids: list[str] = Field(
        min_length=2,
        description=(
            "List of at least two flight IDs."
        )
    )


# ================================================================
# FLIGHT TOOL DECISION
# ================================================================


class FlightToolDecision(
    StrictBaseModel
):

    leg_id: str | None = Field(
        default=None,
        description=(
            "Flight leg identifier. "
            "Use outbound/return for future searches "
            "and realtime for live searches."
        )
    )

    direction: (
        Literal[
            "outbound",
            "return",
            "realtime",
        ]
        | None
    ) = Field(
        default=None,
        description=(
            "Flight operation direction."
        )
    )

    tool_name: FlightToolName = Field(
        description=(
            "The Flight MCP tool that should be used."
        )
    )

    reasoning_summary: str = Field(
        description=(
            "Concise explanation of why this tool "
            "is appropriate."
        )
    )

    arguments: (
        SearchFlightsArguments
        | GetRealtimeFlightsArguments
        | GetFlightDetailsArguments
        | CompareFlightsArguments
    ) = Field(
        description=(
            "Arguments required by the selected flight tool."
        )
    )