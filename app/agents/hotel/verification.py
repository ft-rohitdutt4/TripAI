from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class HotelVerificationResult(BaseModel):
    """
    Structured result produced by the Hotel Verifier.
    """

    model_config = ConfigDict(
        extra="forbid"
    )

    passed: bool = Field(
        description=(
            "Whether the hotel search result satisfies "
            "the user's hotel requirements."
        )
    )

    errors: list[str] = Field(
        default_factory=list,
        description=(
            "Problems found in the hotel results."
        )
    )

    reason: str = Field(
        description=(
            "Concise explanation of the verification decision."
        )
    )