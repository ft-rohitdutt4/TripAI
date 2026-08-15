import pytest

from app.agents.hotel.agent import (
    hotel_agent_node,
)

from app.agents.hotel.executor import (
    hotel_tool_executor_node,
)


@pytest.mark.asyncio
async def test_hotel_agent_to_mcp():

    state = {
        "user_query": (
            "Find hotels in Tokyo "
            "from 2026-09-15 to 2026-09-20."
        ),

        "tool_calls": [],

        "hotel_results": [],

        "errors": [],

        "iteration": 0,

        "max_iterations": 3,
    }

    # --------------------------------------------------------------
    # Agent
    # --------------------------------------------------------------

    state = await hotel_agent_node(
        state
    )

    # --------------------------------------------------------------
    # MCP executor
    # --------------------------------------------------------------

    state = await hotel_tool_executor_node(
        state
    )

    print(
        "\nHotel MCP Result:"
    )

    print(
        state["hotel_results"]
    )

    assert state[
        "hotel_results"
    ]