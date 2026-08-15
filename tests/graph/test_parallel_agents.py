import pytest

from app.graph.graph import build_graph


graph = build_graph()


@pytest.mark.asyncio
async def test_parallel_agent_execution():

    initial_state = {
    "user_query": (
        "I want to travel from Delhi to Tokyo "
        "from 2026-09-15 to 2026-09-20. "
        "Find flights, hotels and create an itinerary."
    ),

    "tool_calls": [],

    "flight_results": [],

    "hotel_results": [],

    "itinerary_results": [],

    "errors": [],

    "max_iterations": 3,

    "flight_iteration": 0,

    "hotel_iteration": 0,

    "itinerary_iteration": 0,
}

    result = await graph.ainvoke(
        initial_state
    )

    # ==============================================================
    # PRINT FINAL STATE
    # ==============================================================

    print(
        "\n========================================"
    )

    print(
        "\nRequired agents:"
    )

    print(
        result.get(
            "required_agents"
        )
    )

    print(
        "\nFlight results:"
    )

    print(
        result.get(
            "flight_results"
        )
    )

    print(
        "\nHotel results:"
    )

    print(
        result.get(
            "hotel_results"
        )
    )

    print(
        "\nItinerary results:"
    )

    print(
        result.get(
            "itinerary_results"
        )
    )

    print(
        "\nFlight verification:"
    )

    print(
        result.get(
            "flight_verification_passed"
        )
    )

    print(
        "\nHotel verification:"
    )

    print(
        result.get(
            "hotel_verification_passed"
        )
    )

    print(
        "\nItinerary verification:"
    )

    print(
        result.get(
            "itinerary_verification_passed"
        )
    )

    print(
        "\nAggregated tool calls:"
    )

    print(
        result.get(
            "tool_calls"
        )
    )

    print(
        "\n========================================"
    )

    # ==============================================================
    # SUPERVISOR
    # ==============================================================

    assert result.get(
        "required_agents"
    )

    assert (
        "flight"
        in result["required_agents"]
    )

    assert (
        "hotel"
        in result["required_agents"]
    )

    assert (
        "itinerary"
        in result["required_agents"]
    )

    # ==============================================================
    # BRANCH RESULTS
    # ==============================================================

    assert result.get(
        "flight_results"
    )

    assert result.get(
        "hotel_results"
    )

    assert result.get(
        "itinerary_results"
    )

    # ==============================================================
    # VERIFICATION
    # ==============================================================

    assert (
        result.get(
            "flight_verification_passed"
        )
        is True
    )

    assert (
        result.get(
            "hotel_verification_passed"
        )
        is True
    )

    assert (
        result.get(
            "itinerary_verification_passed"
        )
        is True
    )

    # ==============================================================
    # AGGREGATION
    # ==============================================================

    assert result.get(
        "tool_calls"
    )