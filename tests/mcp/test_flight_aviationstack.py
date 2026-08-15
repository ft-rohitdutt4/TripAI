import pytest

from fastmcp import Client


FLIGHT_MCP_URL = (
    "http://127.0.0.1:8001/mcp"
)


@pytest.mark.asyncio
async def test_aviationstack_realtime_flights():

    client = Client(
        FLIGHT_MCP_URL
    )

    async with client:

        result = await client.call_tool(
            "get_realtime_flights",
            {
                "departure_airport": "DEL",
                "limit": 3,
            },
        )

        print(
            "\nAviationstack real-time flights:"
        )

        print(result)

        assert result is not None