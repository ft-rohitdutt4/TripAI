from typing import Literal

from pydantic import BaseModel, Field


AgentName = Literal[
    "flight",
    "hotel",
    "itinerary",
]


class RoutingDecision(BaseModel):
    """
    Structured routing decision produced by the Supervisor.

    The Supervisor is only allowed to select agents that
    actually exist in our system.
    """

    required_agents: list[AgentName] = Field(
        description=(
            "List of specialized agents required to answer "
            "the user's travel request. Use only: "
            "flight, hotel, itinerary."
        )
    )

    reasoning_summary: str = Field(
        description=(
            "Concise explanation of why the selected "
            "agents are required."
        )
    )

    missing_information: list[str] = Field(
        default_factory=list,
        description=(
            "Information that is genuinely required to "
            "complete the requested task but is missing."
        )
    )