import pytest

from app.agents.itinerary.agent import (
    itinerary_agent_node,
)


@pytest.mark.asyncio
async def test_itinerary_agent_selects_tavily():

    state = {
        "user_query": (
            "Create a 5-day itinerary for Tokyo "
            "focused on food, culture and "
            "popular attractions."
        ),

        "tool_calls": [],

        "itinerary_results": [],

        "errors": [],

        "iteration": 0,

        "max_iterations": 3,
    }

    result = await itinerary_agent_node(
        state
    )

    print(
        "\nItinerary Agent Decision:"
    )

    print(
        result["tool_calls"][-1]
    )

    decision = result[
        "tool_calls"
    ][-1]

    assert (
        decision["agent"]
        == "itinerary"
    )

    assert decision[
        "tool"
    ] in {
        "tavily_search",
        "tavily_research",
    }