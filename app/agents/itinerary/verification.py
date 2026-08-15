from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class ItineraryVerificationResult(BaseModel):
    """
    Structured result produced by the Itinerary Verifier.
    """

    model_config = ConfigDict(
        extra="forbid"
    )

    passed: bool = Field(
        description=(
            "Whether the itinerary research result "
            "is sufficient for the user's request."
        )
    )

    errors: list[str] = Field(
        default_factory=list,
        description=(
            "Problems found in the itinerary research."
        ),
    )

    reason: str = Field(
        description=(
            "Concise explanation of the verification decision."
        )
    )