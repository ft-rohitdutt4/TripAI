import pytest

from app.agents.supervisor.agent import (
    create_supervisor_llm,
)
from app.agents.supervisor.prompts import (
    SUPERVISOR_SYSTEM_PROMPT,
)
from app.agents.supervisor.schemas import (
    RoutingDecision,
)


@pytest.mark.parametrize(
    "query,expected_agents",
    [
        (
            "Find a flight from Delhi to Mumbai.",
            ["flight"],
        ),
        (
            "Find a hotel in Tokyo.",
            ["hotel"],
        ),
        (
            "What are the best attractions in Tokyo?",
            ["itinerary"],
        ),
        (
            "Find a flight from Delhi to Tokyo and a hotel.",
            ["flight", "hotel"],
        ),
        (
            "Plan a Tokyo trip with flights, hotel and sightseeing.",
            ["flight", "hotel", "itinerary"],
        ),
    ],
)
async def test_supervisor_routing(
    query,
    expected_agents,
):

    llm = create_supervisor_llm()

    structured_llm = llm.with_structured_output(
        RoutingDecision
    )

    result: RoutingDecision = (
        await structured_llm.ainvoke(
            [
                (
                    "system",
                    SUPERVISOR_SYSTEM_PROMPT,
                ),
                (
                    "human",
                    query,
                ),
            ]
        )
    )

    print("\nQuery:")
    print(query)

    print("Selected agents:")
    print(result.required_agents)

    for agent in expected_agents:
        assert agent in result.required_agents