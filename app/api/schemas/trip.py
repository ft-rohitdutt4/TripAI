from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class TripRequest(BaseModel):
    """
    Request body for creating a TripAI travel plan.
    """

    model_config = ConfigDict(
        extra="forbid"
    )

    query: str = Field(
        min_length=1,
        description=(
            "Natural-language travel request."
        ),
        examples=[
            (
                "I want to travel from Delhi to Tokyo "
                "from 2026-09-15 to 2026-09-20. "
                "Find flights, hotels and create an itinerary."
            )
        ],
    )


class TripResponse(BaseModel):
    """
    API response returned after TripAI completes
    the planning workflow.
    """

    model_config = ConfigDict(
        extra="forbid"
    )

    final_response: str

    required_agents: list[str] = Field(
        default_factory=list
    )

    flight_verification_passed: bool = False

    hotel_verification_passed: bool = False

    itinerary_verification_passed: bool = False