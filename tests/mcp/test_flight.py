from fastmcp import Client


FLIGHT_MCP_URL = "http://127.0.0.1:8001/mcp"


async def test_flight_tools():

    client = Client(FLIGHT_MCP_URL)

    async with client:

        tools = await client.list_tools()

        tool_names = [
            tool.name
            for tool in tools
        ]

        print("\nFlight MCP tools:")

        for name in tool_names:
            print(f"  - {name}")

        assert "search_flights" in tool_names
        assert "get_flight_details" in tool_names
        assert "compare_flights" in tool_names

async def test_search_flights():

    client = Client(FLIGHT_MCP_URL)

    async with client:

        result = await client.call_tool(
            "search_flights",
            {
                "origin": "DEL",
                "destination": "BOM",
                "departure_date": "2026-09-15",
            },
        )

        print("\nFlight search result:")
        print(result)

        assert result