import pytest

from app.graph.graph import graph


@pytest.mark.asyncio
async def test_flight_end_to_end():

    initial_state = {
        "user_query": (
            "Find flights from Delhi to Mumbai "
            "on 2026-09-15."
        ),

        "tool_calls": [],

        "flight_results": [],

        "errors": [],

        "iteration": 0,

        "max_iterations": 3,
    }

    result = await graph.ainvoke(
        initial_state
    )

    print("\n==============================")
    print("FINAL GRAPH STATE")
    print("==============================")

    print("\nRequired agents:")
    print(
        result.get("required_agents")
    )

    print("\nFlight tool decision:")
    print(
        result.get(
            "flight_tool_decision"
        )
    )

    print("\nFlight results:")
    print(
        result.get(
            "flight_results"
        )
    )

    assert result.get(
        "required_agents"
    )

    assert result.get(
        "flight_tool_decision"
    )

    assert result.get(
        "flight_results"
    )