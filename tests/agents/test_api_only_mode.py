import pytest

from app.agents.flight.executor import (
    flight_tool_executor_node,
)
from app.agents.hotel.executor import (
    hotel_tool_executor_node,
)


@pytest.mark.asyncio
async def test_api_only_blocks_mock_backed_flight_tool():
    state = {
        "api_only": True,
        "flight_tool_decisions": [
            {
                "leg_id": "outbound",
                "direction": "outbound",
                "tool_name": "search_flights",
                "arguments": {
                    "origin": "DEL",
                    "destination": "BOM",
                    "departure_date": "2026-09-15",
                },
            }
        ],
    }

    result = await flight_tool_executor_node(
        state
    )

    assert result["flight_results"] == []
    assert result["flight_execution_error"][0][
        "code"
    ] == "API_ONLY_MOCK_TOOL_BLOCKED"


@pytest.mark.asyncio
async def test_api_only_blocks_mock_backed_hotel_tool():
    state = {
        "api_only": True,
        "hotel_tool_decision": {
            "tool_name": "search_hotels",
            "arguments": {
                "city": "Tokyo",
                "check_in": "2026-09-15",
                "check_out": "2026-09-20",
            },
        },
    }

    result = await hotel_tool_executor_node(
        state
    )

    assert result["hotel_results"] == []
    assert result["hotel_execution_error"][
        "code"
    ] == "API_ONLY_MOCK_TOOL_BLOCKED"
