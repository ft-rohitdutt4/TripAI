import pytest

from app.agents.itinerary.agent import (
    itinerary_agent_node,
)


@pytest.mark.asyncio
async def test_itinerary_agent_builds_focused_multi_search_plan():
    result = await itinerary_agent_node(
        {
            "user_query": (
                "Create a 5-day itinerary for Mumbai "
                "focused on food and culture."
            ),
            "tool_calls": [],
            "itinerary_tool_calls": [],
        }
    )

    decisions = result[
        "itinerary_tool_decisions"
    ]

    assert len(decisions) == 5
    assert all(
        decision["tool_name"] == "tavily_search"
        for decision in decisions
    )

    combined_queries = "\n".join(
        decision["arguments"]["query"]
        for decision in decisions
    )

    assert "Mumbai" in combined_queries
    assert "Do not include flights" in combined_queries
    assert "hotel availability" in combined_queries


@pytest.mark.asyncio
async def test_two_day_itinerary_uses_three_focused_searches():
    result = await itinerary_agent_node(
        {
            "user_query": (
                "Show live realtime flights from Delhi to Mumbai "
                "today, find live hotels in Mumbai for the next "
                "2 nights for 2 adults, and create a 2-day Mumbai "
                "itinerary focused on food and culture."
            ),
            "tool_calls": [],
            "itinerary_tool_calls": [],
        }
    )

    assert len(
        result["itinerary_tool_decisions"]
    ) == 3
    assert result["trip_requirements"][
        "itinerary_days"
    ] == 2
    assert result["trip_requirements"][
        "nights"
    ] == 2

    categories = [
        decision["category"]
        for decision in result[
            "itinerary_tool_decisions"
        ]
    ]

    assert categories == [
        "major_attractions",
        "food_neighborhoods",
        "culture_history",
    ]
