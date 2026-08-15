from app.agents.flight.agent import (
    flight_agent_node,
)
from app.agents.flight.executor import (
    flight_tool_executor_node,
)


async def test_flight_tool_execution():

    state = {
        "user_query": (
            "Find flights from Delhi to Mumbai "
            "on 2026-09-15."
        ),
        "tool_calls": [],
        "flight_results": [],
    }

    # ---------------------------------------------------------
    # 1. Flight Agent chooses the tool
    # ---------------------------------------------------------

    state = await flight_agent_node(state)

    print("\nTool decision:")
    print(state["flight_tool_decision"])

    assert (
        state["flight_tool_decision"]["tool_name"]
        == "search_flights"
    )

    # ---------------------------------------------------------
    # 2. Execute through MCP
    # ---------------------------------------------------------

    state = await flight_tool_executor_node(state)

    print("\nFlight MCP result:")
    print(state["flight_results"])

    assert state["flight_results"]