from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class FlightVerificationResult(BaseModel):
    """
    Structured result produced by the Flight verifier.
    """

    model_config = ConfigDict(
        extra="forbid"
    )

    passed: bool = Field(
        description=(
            "Whether the flight tool result satisfies "
            "the user's request."
        )
    )

    errors: list[str] = Field(
        default_factory=list,
        description=(
            "Problems found in the flight tool result."
        )
    )

    reason: str = Field(
        description=(
            "Concise explanation of the verification decision."
        )
    )