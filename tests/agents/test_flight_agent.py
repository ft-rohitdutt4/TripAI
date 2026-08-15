from app.agents.flight.agent import (
    flight_agent_node,
)


async def test_flight_search_tool_selection():

    result = await flight_agent_node(
        {
            "user_query": (
                "Find flights from Delhi to Mumbai "
                "on 2026-09-15."
            ),
            "tool_calls": [],
        }
    )

    decision = result["flight_tool_decision"]

    print("\nFlight tool decision:")
    print(decision)

    assert (
        decision["tool_name"]
        == "search_flights"
    )

async def test_flight_details_selection():

    result = await flight_agent_node(
        {
            "user_query": (
                "Give me the details of flight AI101."
            ),
            "tool_calls": [],
        }
    )

    decision = result["flight_tool_decision"]

    print("\nFlight details decision:")
    print(decision)

    assert (
        decision["tool_name"]
        == "get_flight_details"
    )

async def test_flight_comparison_selection():

    result = await flight_agent_node(
        {
            "user_query": (
                "Compare flights AI101 and 6E201."
            ),
            "tool_calls": [],
        }
    )

    decision = result["flight_tool_decision"]

    print("\nFlight comparison decision:")
    print(decision)

    assert (
        decision["tool_name"]
        == "compare_flights"
    )