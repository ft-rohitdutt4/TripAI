from app.mcp.registry import create_mcp_manager


async def test_hotel_manager():

    manager = create_mcp_manager()

    servers = manager.list_servers()

    print("\nRegistered MCP servers:")

    for server in servers:
        print(f"  - {server}")

    assert "tavily" in servers
    assert "flight" in servers
    assert "hotel" in servers

    tools = await manager.discover_tools("hotel")

    print("\nHotel tools:")

    for tool in tools:
        print(f"  - {tool}")

    assert "search_hotels" in tools
    assert "get_hotel_details" in tools
    assert "compare_hotels" in tools

async def test_manager_calls_hotel_tool():

    manager = create_mcp_manager()

    result = await manager.call_tool(
        server="hotel",
        tool_name="search_hotels",
        arguments={
            "city": "Tokyo",
            "check_in": "2026-09-15",
            "check_out": "2026-09-18",
            "guests": 2,
        },
    )

    print("\nManager hotel result:")
    print(result)

    assert result