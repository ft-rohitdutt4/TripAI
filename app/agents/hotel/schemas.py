from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict


# ==============================================================
# HOTEL TOOL ARGUMENTS
# ==============================================================


class HotelToolArguments(BaseModel):
    """
    Arguments for Hotel MCP tools.
    """

    model_config = ConfigDict(
        extra="forbid"
    )

    city: str

    check_in: str

    check_out: str

    adults: int = 1

    rooms: int = 1


# ==============================================================
# HOTEL TOOL DECISION
# ==============================================================


class HotelToolDecision(BaseModel):
    """
    Structured tool-selection decision produced
    by the Hotel Agent.
    """

    model_config = ConfigDict(
        extra="forbid"
    )

    tool_name: Literal[
        "search_hotels_live",
        "search_hotels",
        "get_hotel_details",
        "compare_hotels",
    ]

    arguments: HotelToolArguments

    reasoning_summary: str


# ==============================================================
# HOTEL VERIFICATION
# ==============================================================


class HotelVerificationResult(BaseModel):
    """
    Structured result produced by the Hotel Verifier.
    """

    model_config = ConfigDict(
        extra="forbid"
    )

    verification_passed: bool

    verification_reason: str