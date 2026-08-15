from fastmcp import Client


HOTEL_MCP_URL = (
    "http://127.0.0.1:8002/mcp"
)


async def test_hotel_tools():

    client = Client(
        HOTEL_MCP_URL
    )

    async with client:

        tools = await client.list_tools()

        tool_names = [
            tool.name
            for tool in tools
        ]

        print(
            "\nHotel MCP tools:"
        )

        for name in tool_names:
            print(
                f"  - {name}"
            )

        assert (
            "search_hotels"
            in tool_names
        )

        assert (
            "get_hotel_details"
            in tool_names
        )

        assert (
            "compare_hotels"
            in tool_names
        )


async def test_search_hotels():

    client = Client(
        HOTEL_MCP_URL
    )

    async with client:

        result = await client.call_tool(
            "search_hotels",
            {
                "city": "Tokyo",
                "check_in": "2026-09-15",
                "check_out": "2026-09-20",
            },
        )

        print(
            "\nHotel search result:"
        )

        print(result)

        assert result