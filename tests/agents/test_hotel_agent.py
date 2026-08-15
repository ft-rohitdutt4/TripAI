from __future__ import annotations

import pytest

from app.agents.hotel.agent import (
    hotel_agent_node,
)


@pytest.mark.asyncio
async def test_hotel_agent_selects_search():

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

    result = await hotel_agent_node(
        state
    )

    print(
        "\nHotel Agent Decision:"
    )

    print(
        result["tool_calls"][-1]
    )

    decision = result[
        "tool_calls"
    ][-1]

    # ----------------------------------------------------------
    # Agent
    # ----------------------------------------------------------

    assert (
        decision["agent"]
        == "hotel"
    )

    # ----------------------------------------------------------
    # Tool
    # ----------------------------------------------------------

    assert (
        decision["tool"]
        == "search_hotels_live"
    )

    # ----------------------------------------------------------
    # Arguments
    # ----------------------------------------------------------

    assert (
        decision["arguments"]["city"]
        == "Tokyo"
    )

    assert (
        decision["arguments"]["check_in"]
        == "2026-09-15"
    )

    assert (
        decision["arguments"]["check_out"]
        == "2026-09-20"
    )

    assert (
        decision["arguments"]["adults"]
        == 1
    )

    assert (
        decision["arguments"]["rooms"]
        == 1
    )

    # ----------------------------------------------------------
    # Reasoning summary
    # ----------------------------------------------------------

    assert decision[
        "reasoning_summary"
    ]

    # ----------------------------------------------------------
    # State decision
    # ----------------------------------------------------------

    assert (
        result[
            "hotel_tool_decision"
        ]["tool_name"]
        == "search_hotels_live"
    )

    assert (
        result[
            "hotel_tool_decision"
        ]["arguments"]["city"]
        == "Tokyo"
    )

    assert (
        result[
            "next_step"
        ]
        == "hotel_tool"
    )